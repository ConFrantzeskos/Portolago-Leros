"""Join the finished clips into the film and the building walks.

python cut.py check CLIPS
python cut.py film CLIPS OUT [--sound film.wav] [--draft] [--poster SECONDS]
python cut.py walk KEY CLIPS OUT --shots name,name,... [--sound walk.wav]
                   [--title "School" --subtitle "Rodolfo Petracco, 1934"]

The film takes one clip for each shot of pipeline/vision/lago.py, with the joins and the words given there. It writes
film/portolago-film.mp4, portolago-film-720.mp4 and portolago-film.jpg, and with --size 3840 portolago-film-4k.mp4 too. A walk writes walks/KEY.mp4 and KEY.jpg. These are the names
the page in film/site looks for, so OUT can be its media folder.

Each clip is read one frame at a time and passed to the encoder untouched, except under a title, a fade or a
dissolve. Needs numpy, Pillow and any ffmpeg with x264.

The typefaces in fonts/ are the page's Baskervville and, for Greek, GFS Didot, saved as plain TTF with their licences and letter spacing tables.
"""

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import time
from functools import cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
FFMPEG = shutil.which("ffmpeg") or "/opt/homebrew/bin/ffmpeg"
FONT = HERE / "fonts" / "Baskervville-Regular.ttf"
GREEK = HERE / "fonts" / "LagoGreek-Regular.ttf"  # Baskervville has no Greek. This is GFS Didot, joined into one file and renamed as its licence asks
GREEK_SIZE = 1.03  # brings its capitals to the height of the other's
FPS, RATE = 24, 48000

# The film's shots, their joins and their words come from lago.py, where the cameras are.
sys.path.insert(0, str(HERE.parents[1] / "pipeline/vision"))
import lago  # noqa: E402

CREDITS = 10.0  # seconds of black at the end, with the last words


class Cut:
    """One shot in its place: frames, how many of them overlap the shot before, and where it starts."""

    def __init__(self, spec, start):
        self.name, self.spec = spec["shot"], spec
        self.n = round(spec["seconds"] * FPS)
        join = spec.get("join", 0)
        self.dip = join == "dip"
        self.mix = 0 if self.dip else round(join * FPS)
        self.start = start - self.mix


CUTS = []
for _spec in lago.FILM:
    if not _spec.get("under"):
        CUTS.append(Cut(_spec, CUTS[-1].start + CUTS[-1].n if CUTS else 0))
BLACK = CUTS[-1].start + CUTS[-1].n
TOTAL = BLACK + round(CREDITS * FPS)
ENDS = [(BLACK + 8, BLACK + 116), (BLACK + 124, BLACK + 232)]  # the last words, then the credit: first and last frame of each card. vtt.py uses them too
FADE_UP, FADE_OUT = 72, 48  # the first three seconds, and the last two before the credits
HOLD = 12  # a clip may be this many frames short, and its last frame is held

KEYS = "market cinema hotel school townhall church customs barracks hospital regina gonia villas palazzine workers querini balilla club ginnasio airmen".split()
DISSOLVE, WALK_UP, WALK_OUT = 18, 24, 36

# Titles. Sizes are shares of the picture's height.
CREAM = (243, 235, 221)
INK = (38, 33, 28)
CAP, LEADING, TRACKING = 0.0285, 1.50, 0.008  # height of a capital, line spacing and letter spacing in ems
LEFT, BASE = 0.124, 0.110  # left margin, and the last baseline above the bottom edge
TITLE_FADE = 14
OPACITY = 0.94

LOUD, PEAK = -20.0, -1.5  # LUFS and dBTP
SPARE = 0.8  # AAC can raise a peak by about this many dB


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


# Pictures. A frame is one flat array of bytes, yuv420p in the video range: all of Y, then U, then V.

class Size:
    def __init__(self, width):
        self.w, self.h = width // 2 * 2, round(width * 9 / 32) * 2
        self.y, self.c = self.w * self.h, self.w * self.h // 4
        self.bytes = self.y + 2 * self.c
        self.black = np.full(self.bytes, 128, np.uint8)
        self.black[: self.y] = 16

    def planes(self, frame):
        y, c = self.y, self.c
        return frame[:y].reshape(self.h, self.w), frame[y:y + c].reshape(self.h // 2, -1), frame[y + c:].reshape(self.h // 2, -1)


def to_yuv(rgb):
    """BT.709, video range."""
    r, g, b = np.moveaxis(np.asarray(rgb, "f") / 255, -1, 0)
    y = 0.2126 * r + 0.7152 * g + 0.0722 * b
    return 16 + 219 * y, 128 + 224 * (b - y) / 1.8556, 128 + 224 * (r - y) / 1.5748


def quarter(a):
    """Halve a plane in both directions."""
    return (a[::2, ::2] + a[1::2, ::2] + a[::2, 1::2] + a[1::2, 1::2]) / 4


def from_image(im, size):
    y, u, v = to_yuv(np.asarray(im.convert("RGB")))
    return np.concatenate([(p + 0.5).astype(np.uint8).ravel() for p in (y, quarter(u), quarter(v))])


def save_jpg(frame, size, path):
    y, u, v = size.planes(frame)
    u, v = (np.asarray(Image.fromarray(np.ascontiguousarray(p)).resize((size.w, size.h), Image.Resampling.BICUBIC), "f") - 128 for p in (u, v))
    y = (np.asarray(y, "f") - 16) * 255 / 219
    k = 255 / 224
    rgb = np.stack([y + 1.5748 * k * v, y - 0.1873 * k * u - 0.4681 * k * v, y + 1.8556 * k * u], -1)
    path.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(np.clip(rgb + 0.5, 0, 255).astype(np.uint8)).save(path, quality=92, subsampling=0, optimize=True, progressive=True)


def rounded(x, seed):
    """Back to bytes, with a trace of noise so that slow fades do not show steps."""
    return (x + np.random.default_rng(seed).random(x.shape, "f")).astype(np.uint8)


def mix(a, b, k, seed):
    """k of b over a."""
    if k <= 0:
        return a
    if k >= 1:
        return b
    return rounded(a * np.float32(1 - k) + b * np.float32(k), seed)


def probe(path):
    """Frames, width, height and rate of a clip, or None if it cannot be read."""
    run = subprocess.run([FFMPEG, "-hide_banner", "-nostdin", "-i", str(path), "-map", "0:v:0", "-c", "copy", "-f", "framecrc", "-"], capture_output=True, text=True, errors="replace")
    n = sum(1 for line in run.stdout.splitlines() if line and line[0] != "#")
    size = re.search(r"Video: .*?\b(\d{2,5})x(\d{2,5})\b", run.stderr)
    rate = re.search(r"([\d.]+) fps", run.stderr)
    if run.returncode or not n or not size:
        return None
    return n, int(size[1]), int(size[2]), float(rate[1]) if rate else 0.0


def frames(path, size):
    """Every frame of a clip, once each, whatever its time stamps say."""
    pipe = subprocess.Popen([FFMPEG, "-v", "error", "-nostdin", "-threads", "2", "-i", str(path), "-map", "0:v:0", "-vf", f"scale={size.w}:{size.h}:flags=lanczos,format=yuv420p",
                             "-fps_mode", "passthrough", "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
    try:
        while len(data := pipe.stdout.read(size.bytes)) == size.bytes:
            yield np.frombuffer(data, np.uint8)
    finally:
        pipe.kill()
        pipe.stdout.close()
        pipe.wait()


def exactly(source, n, name):
    """The first n frames. The last one is held if there are too few."""
    x, i = None, 0
    for x in source:
        yield x
        i += 1
        if i == n:
            return
    if x is None:
        sys.exit(f"{name} gave no pictures")
    if n - i > HOLD:
        print(f"{name} is {n - i} frames short, and its last picture is held", flush=True)
    for _ in range(n - i):
        yield x


# Titles.

@cache
def face(px, greek=False):
    return ImageFont.truetype(str(GREEK if greek else FONT), round(px * GREEK_SIZE) if greek else px, layout_engine=ImageFont.Layout.BASIC)


@cache
def kerning(greek=False):
    """Spacing of letter pairs, in thousandths of an em, copied from the font. Pillow alone does not apply it everywhere."""
    return json.loads((FONT.parent / ("kerning.el.json" if greek else "kerning.json")).read_text(encoding="utf-8"))


@cache
def letters_of(greek=False):
    """Every letter the typeface really has."""
    from fontTools.ttLib import TTFont

    return frozenset(map(chr, TTFont(str(GREEK if greek else FONT)).getBestCmap()))


def is_greek(line):
    return any("\u0370" <= ch <= "\u03ff" or "\u1f00" <= ch <= "\u1fff" for ch in line)


def typeset(text):
    """Curly quotes, proper dashes and joined f's."""
    text = re.sub(r"(^|[\s(\[])\"", r"\1“", text, flags=re.M).replace('"', "”")
    text = re.sub(r"(^|[\s(\[])'(?!\d)", r"\1‘", text, flags=re.M).replace("'", "’")
    text = text.replace(" - ", " – ").replace("...", "…")
    for plain, joined in (("ffi", "ﬃ"), ("ffl", "ﬄ"), ("ff", "ﬀ"), ("fi", "ﬁ"), ("fl", "ﬂ")):
        text = text.replace(plain, joined)
    return text


def set_line(line):
    """Letters with their places along the line, in ems."""
    out, x, greek = [], 0.0, is_greek(line)
    lost = sorted(set(line) - letters_of(greek))
    if lost:
        raise SystemExit(f"The typeface has no {' '.join(lost)} for: {line}")
    for i, ch in enumerate(line):
        if i:
            x += kerning(greek).get(line[i - 1] + ch, 0) / 1000 + TRACKING
        out.append((ch, x))
        x += face(1000, greek).getlength(ch) / 1000
    if line[:1] in "“‘«":  # an opening quote hangs outside the margin
        out = [(ch, p - out[1][1]) for ch, p in out]
    return out


class Title:
    """Letters at lower left, cream, or dark where the wall or sky behind is pale and even. lines holds (text, scale) pairs.

    Behind cream letters lies a faint shadow and, where the picture is bright, a slow darkening towards the corner,
    as when part of a print is burnt in.
    """

    def __init__(self, lines, first, last, size):
        self.first, self.last, self.size = first, last, size
        em = CAP * size.h / 0.710
        over = 4  # drawn large and reduced, so that letters sit between pixels
        places, y = [], 0.0
        for i, (text, scale) in enumerate(lines):
            if i:
                y += LEADING * em * scale + (0.32 * em if lines[i - 1][0].endswith(("”", "»")) else 0)
            places.append((set_line(text), scale, y, is_greek(text)))
        left, foot = LEFT * size.h, size.h * (1 - BASE)
        wide = max(p[-1][1] * s for p, s, *_ in places) * em + em
        top = foot - y - em  # of the first line
        self.y0 = y0 = max(0, int(top - 0.36 * size.h) // 2 * 2)  # all that changes lies below this row
        big = Image.new("L", (size.w * over, (size.h - y0) * over))
        draw = ImageDraw.Draw(big)
        for letters, scale, line, greek in places:
            font = face(round(em * scale * over), greek)
            for ch, x in letters:
                draw.text((round((left + x * em * scale) * over), round((foot - y + line - y0) * over)), ch, fill=255, font=font, anchor="ls")
        text = big.reduce(over)
        blur = lambda share: np.asarray(text.filter(ImageFilter.GaussianBlur(share * size.h)), "f") / 255
        self.text = np.asarray(text, "f") / 255 * OPACITY
        self.near = np.clip(0.6 * blur(0.002) + 0.9 * blur(0.009), 0, 1)
        smooth = lambda a: (lambda c: c * c * (3 - 2 * c))(np.clip(a, 0, 1).astype("f"))
        down = smooth(np.arange(size.h - y0) / (top + 0.5 * em - y0))
        across = smooth((size.w - np.arange(size.w)) / (size.w - 0.6 * (left + wide)))
        self.wide = down[:, None] * across
        self.under = slice(int(top - y0), int(foot + 0.3 * em - y0)), slice(int(left), int(left + wide))
        self.colour = [float(c) for c in to_yuv(CREAM)]
        self.shade = None

    def level(self, f):
        """How far the title has faded in at frame f."""
        return ease(min(f - self.first + 1, self.last - f) / TITLE_FADE)

    def draw(self, frame, f):
        k = self.level(f)
        if k <= 0:
            return frame
        frame = frame.copy()
        planes = self.size.planes(frame)
        if self.shade is None:
            dark, light = ((float(v) - 16) / 219 for v in np.percentile(planes[0][self.y0:][self.under], (3, 96)))
            deep = ease((light - 0.45) / 0.45)
            self.shade = 1 - (1 - (0.2 + 0.45 * deep) * self.near) * (1 - 0.24 * deep * self.wide)
            if dark > 0.42:  # an even, pale wall or sky: dark letters and nothing behind them
                self.colour, self.shade = [float(c) for c in to_yuv(INK)], 0 * self.shade
        text, shade = self.text * k, self.shade * k
        for i, plane in enumerate(planes):
            if i == 1:
                text, shade = quarter(text), quarter(shade)
            part = plane[self.y0 if i == 0 else self.y0 // 2:]
            x = part.astype("f")
            x += ((128 if i else 16) - x) * shade
            x += (self.colour[i] - x) * text
            part[:] = rounded(x, (f, i))
        return frame


def wrap(text, most=58):
    """Two lines of about the same length, broken at the end of a sentence where that is possible."""
    if len(text) <= most:
        return [text]
    words, best = text.split(" "), None
    for k in range(1, len(words)):
        one, two = " ".join(words[:k]), " ".join(words[k:])
        score = max(len(one), len(two)) - (14 if one[-1] in ".:" else 5 if one[-1] in ",;" else 0) + (400 if min(len(one), len(two)) < 12 else 0)
        if best is None or score < best[0]:
            best = score, one, two
    if max(len(best[1]), len(best[2])) <= most + 12:
        return [best[1], best[2]]
    # Three lines, each as short as the words allow.
    lines, limit = [], max(most * 0.8, len(text) / 3 + 5)
    for word in words:
        if lines and len(lines[-1]) + 1 + len(word) <= limit:
            lines[-1] += " " + word
        else:
            lines.append(word)
    return lines


def film_titles(size, tongue="en"):
    """The words of each shot in the language asked for. English stands in lago.py, the others in titles.json."""
    other = {} if tongue == "en" else {t["en"]: t[tongue] for t in json.loads((HERE / "titles.json").read_text(encoding="utf-8"))["titles"]}
    out = []
    for c in CUTS:
        for start, end, words, *kind in c.spec.get("text", []):
            a, b = c.start + round(start * FPS), c.start + round(end * FPS)
            if not c.start <= a < b <= c.start + c.n:
                sys.exit(f"{words!r} is timed outside {c.name}")
            words = other.get(words, words)
            scale = 2.1 if kind and kind[0] == "title" else 1.0
            out.append(Title([(typeset(line), scale) for line in ([words] if scale > 1 else wrap(words))], a, b, size))
    say = lambda words: other.get(words, words)
    cards = [(lago.LAST_WORDS, 1.0), *((x, 0.8) for x in lago.CREDITS)]
    for (words, scale), (a, b) in zip(cards, ENDS, strict=True):
        out.append(Title([(typeset(line), scale) for line in wrap(say(words))], a, b, size))
    return out


# Sound.

def measure(path, chain="anull"):
    """Loudness in LUFS and true peak in dBTP."""
    run = subprocess.run([FFMPEG, "-hide_banner", "-nostdin", "-nostats", "-i", str(path), "-map", "0:a:0", "-af", f"{chain},loudnorm=I={LOUD}:TP={PEAK}:print_format=json", "-f", "null", "-"], capture_output=True, text=True, errors="replace")
    found = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", run.stderr)
    if run.returncode or not found:
        sys.exit(f"cannot read the sound in {path}\n{run.stderr[-600:]}")
    note = json.loads(found[0])
    return float(note["input_i"]), float(note["input_tp"])


def sound(path, n, out, target, tail):
    """Set the level and make the length match n frames.

    The level is one plain gain, found by measuring first. loudnorm could apply it, but when peaks are in the
    way it quietly rides the level instead, which would lift the silences. Here only the peaks are held back.
    """
    samples = n * RATE // FPS
    head = subprocess.run([FFMPEG, "-v", "error", "-nostdin", "-i", str(path), "-map", "0:a:0", "-ac", "1", "-ar", str(RATE), "-f", "s16le", "-"], capture_output=True)
    if head.returncode or not head.stdout:
        sys.exit(f"cannot read the sound in {path}")
    have = len(head.stdout) // 2
    chain = f"aresample={RATE},aformat=channel_layouts=stereo,apad=whole_len={samples},atrim=end_sample={samples}"
    if abs(have - samples) > RATE // FPS:
        print(f"SOUND is {have / RATE:.2f} s and the picture {n / FPS:.2f} s, so it is {'cut' if have > samples else 'filled with silence'}", flush=True)
    if have > samples + RATE // FPS:
        chain += f",afade=t=out:st={n / FPS - tail}:d={tail}"
    loud, peak = measure(path, chain)
    if loud < -69:
        sys.exit(f"{path} is silent")
    gain, held = target - loud, 0.0
    for _ in range(4):
        held = max(0.0, peak + gain - PEAK + SPARE)
        full = f"{chain},volume={gain:.3f}dB"
        if held:
            ceiling = 10 ** ((PEAK - SPARE) / 20)
            full += f",aresample={4 * RATE},alimiter=limit={ceiling:.5f}:level=false:attack=5:release=200,aresample={RATE}"
        full += f",atrim=end_sample={samples}"
        got = measure(path, full)
        if not held or abs(got[0] - target) < 0.15:
            break
        gain += target - got[0]
    subprocess.run([FFMPEG, "-v", "error", "-nostdin", "-y", "-i", str(path), "-map", "0:a:0", "-af", full, "-ar", str(RATE), "-c:a", "pcm_f32le", str(out)], check=True)
    print(f"SOUND {loud:.1f} LUFS, peak {peak:.1f} dBTP, gain {gain:+.1f} dB, now {got[0]:.1f} LUFS, peak {got[1]:.1f} dBTP", flush=True)
    if held > 3:
        print(f"NOTE the loudest peaks are held back by about {held:.0f} dB. --lufs {target - held + 1.5:.0f} would leave them nearly whole", flush=True)


# Joining.

def film_frames(clips, size, found, start=0):
    tail = []
    for i, c in enumerate(CUTS):
        if i < start:
            continue
        soon = CUTS[i + 1] if i + 1 < len(CUTS) else None
        source, name = (frames(clips / f"{c.name}.mp4", size), f"{c.name}.mp4") if found[i] else (iter([card(i, size)]), "card")
        twin = c.spec.get("into")  # the same frame once more, with something gone or something new, and the seconds over which it turns
        other = exactly(frames(clips / f"{twin[0]}.mp4", size), c.n, twin[0]) if twin and (clips / f"{twin[0]}.mp4").exists() else None
        print(f"{time.strftime('%H:%M:%S')} shot {i + 1:02d} at {c.start // FPS // 60}:{c.start // FPS % 60:02d} {name}", flush=True)
        keep = []
        for j, x in enumerate(exactly(source, c.n, name)):
            if other:
                x = mix(x, next(other), ease((j / FPS - twin[1]) / (twin[2] - twin[1])), 7000000 + 1000 * i + j)
            if j < len(tail):
                x = mix(tail[j], x, ease((j + 1) / (len(tail) + 1)), 100000 * i + j)
            if c.dip and j < 14:
                x = mix(size.black, x, ease((j + 1) / 14), 100000 * i + j)
            if soon and soon.dip and j >= c.n - 14:
                x = mix(size.black, x, ease((c.n - 1 - j) / 14), 100000 * i + j)
            if soon and j >= c.n - soon.mix:
                keep.append(x)
            else:
                yield x
        tail = keep
    for _ in range(TOTAL - BLACK):
        yield size.black


def card(i, size):
    """Stands in for a missing shot."""
    im = Image.new("RGB", (size.w, size.h), (52, 54, 53))
    draw = ImageDraw.Draw(im)
    draw.text((size.w / 2, size.h * 0.47), str(i + 1), fill=(150, 150, 144), font=face(round(size.h * 0.13)), anchor="ms")
    draw.text((size.w / 2, size.h * 0.55), f"{CUTS[i].name}, {CUTS[i].spec['seconds']} s", fill=(120, 121, 116), font=face(round(size.h * 0.034)), anchor="ms")
    return from_image(im, size)


def walk_frames(paths, counts, size):
    tail = []
    for i, (path, n) in enumerate(zip(paths, counts)):
        print(f"{time.strftime('%H:%M:%S')} {path.name} {n} frames", flush=True)
        kept, last = [], i == len(paths) - 1
        for j, x in enumerate(exactly(frames(path, size), n, path.name)):
            if j < len(tail):
                x = mix(tail[j], x, ease((j + 1) / (DISSOLVE + 1)), 100000 * i + j)
            if last or j < n - DISSOLVE:
                yield x
            else:
                kept.append(x)
        tail = kept


def sizes(path, size, crf):
    """The film at the width asked for. A wider one is a master, and the page's own size is made from it."""
    whole = [(path, min(size.w, 1920), min(size.h, 1080), crf)]
    return [(path.with_stem(path.stem + "-4k"), size.w, size.h, crf - 1), *whole] if size.w > 1920 else whole


def encode(source, total, size, titles, up, out_at, outputs, wav, poster, args):
    """Add titles and fades, write the poster and the films. out_at is the frame by which the picture is black."""
    outputs[0][0].parent.mkdir(parents=True, exist_ok=True)
    tags = "setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709,setsar=1"
    n = len(outputs)
    graph = f"[0:v]{tags}" + (f",split={n}[v0]" + "".join(f"[s{i}]" for i in range(1, n)) if n > 1 else "[v0]")
    graph += "".join(f";[s{i}]scale={outputs[i][1]}:{outputs[i][2]}:flags=lanczos[v{i}]" for i in range(1, n))
    command = [FFMPEG, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "yuv420p", "-s", f"{size.w}x{size.h}", "-framerate", str(FPS), "-i", "-"]
    command += ["-i", str(wav)] if wav else []
    command += ["-filter_complex_threads", "2", "-filter_complex", graph]
    small = max(1, args.threads // 3)
    temps = [p.with_name(f".{p.stem}.part.mp4") for p, *_ in outputs]
    for i, (_, wide, _, crf) in enumerate(outputs):
        threads = args.threads if len(outputs) == 1 else small if i else max(1, args.threads - small)
        command += ["-map", f"[v{i}]"] + (["-map", "1:a", "-c:a", "aac", "-b:a", "256k", "-ar", str(RATE)] if wav else [])
        command += ["-c:v", "libx264", "-profile:v", "high", "-level:v", "5.1" if wide > 1920 else "4.1", "-refs", "4", "-preset", args.preset, "-crf", str(crf), "-pix_fmt", "yuv420p", "-g", "48", "-threads", str(threads),
                    "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-map_metadata", "-1", "-movflags", "+faststart", "-f", "mp4", str(temps[i])]
    pipe = subprocess.Popen(command, stdin=subprocess.PIPE)
    n = 0
    try:
        for f, x in enumerate(source):
            if f == poster[0]:
                save_jpg(x, size, poster[1])
            for t in titles:
                if t.first <= f < t.last:
                    x = t.draw(x, f)
            k = min(ease((f + 1) / up), ease((out_at[1] - 1 - f) / (out_at[1] - out_at[0]))) if f < out_at[1] else 1 if out_at[1] < total else 0
            pipe.stdin.write(mix(size.black, x, k, f).data)
            n += 1
        pipe.stdin.close()
    except BrokenPipeError:
        pass
    except BaseException:
        pipe.kill()
        pipe.wait()
        for t in temps:
            t.unlink(missing_ok=True)
        raise
    if pipe.wait() or n != total:
        for t in temps:
            t.unlink(missing_ok=True)
        sys.exit(f"encoding stopped at frame {n} of {total}")
    for (path, *_), temp in zip(outputs, temps):
        got = probe(temp)
        if not got or got[0] != total:
            sys.exit(f"{temp} holds {got and got[0]} frames instead of {total}")
        os.replace(temp, path)
        words = f"{path} {total} frames, {total / FPS:.2f} s, {path.stat().st_size / 1e6:.0f} MB"
        if wav:
            loud, peak = measure(path)
            words += f", {loud:.1f} LUFS, peak {peak:.1f} dBTP"
        print("DONE", words, flush=True)


def survey(clips):
    """What is wrong with the film's clips: shot number, whether it stops the film, and a few words."""
    found, wrong = [], []
    for i, c in enumerate(CUTS):
        # A shot that turns into another needs both.
        for name in [c.name] + ([c.spec["into"][0]] if c.spec.get("into") else []):
            path = clips / f"{name}.mp4"
            got = probe(path) if path.exists() else None
            if name == c.name:
                found.append(got)
            if not got:
                wrong.append((i, True, f"{name} {'cannot be read' if path.exists() else 'is missing'}"))
                continue
            words = []
            if got[0] != c.n:
                words.append(f"{got[0]} frames, needs {c.n} ({abs(got[0] - c.n)} {'over' if got[0] > c.n else 'short'})")
            if got[1] < 1920 or got[1] * 9 != got[2] * 16:
                words.append(f"{got[1]} x {got[2]}")
            if abs(got[3] - FPS) > 0.01:
                words.append(f"{got[3]:g} frames a second")
            if words:
                wrong.append((i, got[0] < c.n - HOLD or abs(got[3] - FPS) > 0.01, f"{name}: {', '.join(words)}"))
    return found, wrong


def tell(wrong):
    for i, _, words in wrong:
        print(f"{CUTS[i].name}  {CUTS[i].start // FPS // 60}:{CUTS[i].start // FPS % 60:02d}  {words}")


def main():
    top = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = top.add_subparsers(dest="job", required=True)
    for name in ("check", "film", "walk"):
        p = sub.add_parser(name)
        if name == "walk":
            p.add_argument("key", choices=KEYS, metavar="KEY")
        p.add_argument("clips", type=Path)
        if name == "check":
            continue
        p.add_argument("out", type=Path)
        p.add_argument("--sound", type=Path)
        p.add_argument("--poster", type=float, metavar="SECONDS", help="time of the poster picture")
        p.add_argument("--poster-only", action="store_true", help="write the poster and nothing else")
        p.add_argument("--lufs", type=float, default=LOUD, help="loudness, -20 unless given")
        p.add_argument("--threads", type=int, default=6)
        p.add_argument("--size", type=int, default=1920, help="width: 3840 for a master in 4K beside the usual sizes, less for quick tests")
        p.add_argument("--preset", default="slow", help="x264 preset, for quick tests")
        p.add_argument("--crf", type=float, default=17)
        if name == "film":
            p.add_argument("--draft", action="store_true", help="put a grey card in place of a missing shot")
            p.add_argument("--tongue", choices=("en", "it", "el"), default="en")
        else:
            p.add_argument("--shots", required=True, help="clip names in order, with commas")
            p.add_argument("--title")
            p.add_argument("--subtitle")
    args = top.parse_args()
    if args.job == "check":
        found, wrong = survey(args.clips)
        tell(wrong)
        print(f"{len(CUTS) - len({i for i, *_ in wrong})} of {len(CUTS)} shots are ready, {TOTAL / FPS:.1f} s in all")
        sys.exit(1 if wrong else 0)

    size = Size(args.size)
    if args.sound and not args.sound.exists():
        sys.exit(f"{args.sound} is missing")
    if args.job == "film":
        found, wrong = survey(args.clips)
        tell(wrong)
        if not args.draft and any(stop for _, stop, _ in wrong):
            sys.exit("Some shots are missing, too short or at the wrong speed. Render them, or use --draft to see the film with grey cards.")
        folder, total = args.out / "film", TOTAL
        poster = round(next(c.start + c.n * 0.6 for c in CUTS if c.name == lago.POSTER) if args.poster is None else args.poster * FPS), folder / "portolago-film.jpg"
        titles = film_titles(size, args.tongue)
        up, out_at = FADE_UP, (BLACK - FADE_OUT, BLACK)
        outputs = sizes(folder / "portolago-film.mp4", size, args.crf)
        outputs.append((folder / "portolago-film-720.mp4", min(size.w, 1920) // 3 // 2 * 4, min(size.h, 1080) // 3 // 2 * 4, args.crf + 3))
        # One shot early, so that a poster taken inside a dissolve is the same as the film's own picture there.
        start = max(0, max(i for i, c in enumerate(CUTS) if c.start <= poster[0]) - 1) if args.poster_only else 0
        source, first = film_frames(args.clips, size, found, start), CUTS[start].start
    else:
        paths = [args.clips / f"{name.strip().removesuffix('.mp4')}.mp4" for name in args.shots.split(",") if name.strip()]
        found = [probe(p) if p.exists() else None for p in paths]
        bad = [f"{p} " + ("cannot be read" if p.exists() else "is missing") for p, g in zip(paths, found) if not g]
        bad += [f"{p} has only {g[0]} frames" for p, g in zip(paths, found) if g and g[0] < 2 * DISSOLVE]
        if bad or not paths:
            sys.exit("\n".join(bad) or "no shots named")
        counts = [g[0] for g in found]
        folder, total = args.out / "walks", sum(counts) - DISSOLVE * (len(counts) - 1)
        poster = round(counts[0] / 2 if args.poster is None else args.poster * FPS), folder / f"{args.key}.jpg"
        lines = [(typeset(t), s) for t, s in ((args.title, 1.0), (args.subtitle, 0.78)) if t]
        titles = [Title(lines, 12, 4 * FPS, size)] if lines else []
        up, out_at = WALK_UP, (total - WALK_OUT, total)
        outputs = sizes(folder / f"{args.key}.mp4", size, args.crf)
        source, first = walk_frames(paths, counts, size), 0
    if not 0 <= poster[0] < total:
        sys.exit(f"the poster time must lie between 0 and {(total - 1) / FPS:.1f} s")
    if args.poster_only:
        for f, x in enumerate(source, first):
            if f == poster[0]:
                save_jpg(x, size, poster[1])
                print("DONE", poster[1])
                return
    wav = None
    if args.sound:
        folder.mkdir(parents=True, exist_ok=True)
        wav = folder / f".{poster[1].stem}.part.wav"
        sound(args.sound, total, wav, args.lufs, 1.5)
    else:
        print("no --sound given, so the film will be silent", flush=True)
    try:
        encode(source, total, size, titles, up, out_at, outputs, wav, poster, args)
    finally:
        if wav:
            wav.unlink(missing_ok=True)


if __name__ == "__main__":
    main()
