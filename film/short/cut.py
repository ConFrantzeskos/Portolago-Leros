"""Join the finished clips into the film and the building walks.

python cut.py check CLIPS
python cut.py film CLIPS OUT [--sound film.wav] [--draft] [--poster SECONDS]
python cut.py walk KEY CLIPS OUT --shots name,name,... [--sound walk.wav]
                   [--title "School" --subtitle "Rodolfo Petracco, 1934"]

The film takes film-01.mp4 to film-38.mp4 and the titles of titles.json. It writes film/portolago-film.mp4,
portolago-film-720.mp4 and portolago-film.jpg. A walk writes walks/KEY.mp4 and KEY.jpg. These are the names
the page in film/site looks for, so OUT can be its media folder.

Each clip is read one frame at a time and passed to the encoder untouched, except under a title, a fade or a
dissolve. Needs numpy, Pillow and any ffmpeg with x264.

The typeface in fonts/ is the page's Baskervville, saved as a plain TTF, with its licence and its letter spacing table.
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
FPS, RATE = 24, 48000

# Seconds and subject of each shot, from script.md. The last is black.
SHOTS = [
    (12, "The bay before sunrise"), (9, "Eucalyptus"), (9, "The town from the water"), (10, "Lepida, the slipway"),
    (12, "Kerb and stony field"), (10, "The town from above"), (9, "Customs house corner"), (5, "Officers’ villa"),
    (6, "Twin outside stairs"), (8, "Roofs among trees"), (7, "Caserma Regina"), (13, "Shops, Via Querini Stampalia"),
    (7, "Market clock tower"), (10, "Inside the market ring"), (14, "Albergo Roma, the loggia"), (8, "Cinema auditorium"),
    (9, "School, the ring court"), (8, "Flat, the passage"), (12, "Flat, the bare wall"), (9, "The bay, empty"),
    (8, "Market clock, west dial"), (12, "Town hall and its wing"), (8, "Workers’ house"), (7, "San Francesco"),
    (11, "The belfry"), (11, "Sailors’ barracks, the front"), (9, "Barracks, upper room"), (10, "Gonia, the west wall"),
    (11, "Hospital corridor"), (8, "The ginnasio"), (5, "Airmen’s buildings, Lepida"), (8, "Officers’ club"),
    (11, "School at dusk"), (8, "Albergo Roma, lamps on"), (9, "Market arch"), (5, "Cinema front"),
    (9, "The bay at night"), (14, "The town at night"), (3, "Black"),
]
FRAMES = [s * FPS for s, _ in SHOTS]
STARTS = [sum(FRAMES[:i]) for i in range(len(SHOTS))]
TOTAL = sum(FRAMES)
assert TOTAL == 8496
FADE_UP, FADE_OUT = 72, 24  # first three seconds of shot 1, last second of shot 38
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

LOUD, PEAK = -16.0, -1.5  # LUFS and dBTP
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
    for _ in range(n - i):
        yield x


# Titles.

@cache
def face(px):
    return ImageFont.truetype(str(FONT), px, layout_engine=ImageFont.Layout.BASIC)


@cache
def kerning():
    """Spacing of letter pairs, in thousandths of an em, copied from the font. Pillow alone does not apply it everywhere."""
    return json.loads((FONT.parent / "kerning.json").read_text(encoding="utf-8"))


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
    out, x = [], 0.0
    for i, ch in enumerate(line):
        if i:
            x += kerning().get(line[i - 1] + ch, 0) / 1000 + TRACKING
        out.append((ch, x))
        x += face(1000).getlength(ch) / 1000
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
            places.append((set_line(text), scale, y))
        left, foot = LEFT * size.h, size.h * (1 - BASE)
        wide = max(p[-1][1] * s for p, s, _ in places) * em + em
        top = foot - y - em  # of the first line
        self.y0 = y0 = max(0, int(top - 0.36 * size.h) // 2 * 2)  # all that changes lies below this row
        big = Image.new("L", (size.w * over, (size.h - y0) * over))
        draw = ImageDraw.Draw(big)
        for letters, scale, line in places:
            font = face(round(em * scale * over))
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


def film_titles(size):
    out = []
    for t in json.loads((HERE / "titles.json").read_text(encoding="utf-8"))["titles"]:
        a, b, s = round(t["start"] * FPS), round(t["end"] * FPS), t["shot"] - 1
        if not STARTS[s] <= a < b <= STARTS[s] + FRAMES[s]:
            sys.exit(f"{t['id']} is timed outside shot {t['shot']}")
        out.append(Title([(typeset(line), 1.0) for line in t["en"].split("\n")], a, b, size))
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
    for i, n in enumerate(FRAMES):
        if i < start:
            continue
        if i == len(FRAMES) - 1:
            source, name = iter([size.black]), "black"
        elif found[i]:
            name = f"film-{i + 1:02d}.mp4"
            source = frames(clips / name, size)
        else:
            source, name = iter([card(i, size)]), "card"
        print(f"{time.strftime('%H:%M:%S')} shot {i + 1:02d} at {STARTS[i] // FPS // 60}:{STARTS[i] // FPS % 60:02d} {name}", flush=True)
        yield from exactly(source, n, name)


def card(i, size):
    """Stands in for a missing shot."""
    im = Image.new("RGB", (size.w, size.h), (52, 54, 53))
    draw = ImageDraw.Draw(im)
    draw.text((size.w / 2, size.h * 0.47), str(i + 1), fill=(150, 150, 144), font=face(round(size.h * 0.13)), anchor="ms")
    draw.text((size.w / 2, size.h * 0.55), f"{SHOTS[i][1]}, {SHOTS[i][0]} s", fill=(120, 121, 116), font=face(round(size.h * 0.034)), anchor="ms")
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


def encode(source, total, size, titles, up, out_at, outputs, wav, poster, args):
    """Add titles and fades, write the poster and the films. out_at is the frame by which the picture is black."""
    outputs[0][0].parent.mkdir(parents=True, exist_ok=True)
    tags = "setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709,setsar=1"
    graph = f"[0:v]{tags}" + (",split=2[v0][s];[s]scale=" + f"{outputs[1][1]}:{outputs[1][2]}:flags=lanczos[v1]" if len(outputs) > 1 else "[v0]")
    command = [FFMPEG, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "yuv420p", "-s", f"{size.w}x{size.h}", "-framerate", str(FPS), "-i", "-"]
    command += ["-i", str(wav)] if wav else []
    command += ["-filter_complex_threads", "2", "-filter_complex", graph]
    small = max(1, args.threads // 3)
    temps = [p.with_name(f".{p.stem}.part.mp4") for p, *_ in outputs]
    for i, (_, _, _, crf) in enumerate(outputs):
        threads = args.threads if len(outputs) == 1 else small if i else max(1, args.threads - small)
        command += ["-map", f"[v{i}]"] + (["-map", "1:a", "-c:a", "aac", "-b:a", "256k", "-ar", str(RATE)] if wav else [])
        command += ["-c:v", "libx264", "-profile:v", "high", "-level:v", "4.1", "-refs", "4", "-preset", args.preset, "-crf", str(crf), "-pix_fmt", "yuv420p", "-g", "48", "-threads", str(threads),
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
            k = min(ease((f + 1) / up), ease((out_at[1] - 1 - f) / (out_at[1] - out_at[0]))) if f < out_at[1] else 0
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
    """What is wrong with the film's clips: shot number, frames found and a few words."""
    found, wrong = [], []
    for i, n in enumerate(FRAMES[:-1]):
        path = clips / f"film-{i + 1:02d}.mp4"
        got = probe(path) if path.exists() else None
        found.append(got)
        if not got:
            wrong.append((i, 0, "cannot be read" if path.exists() else "missing"))
            continue
        words = []
        if got[0] != n:
            words.append(f"{got[0]} frames, needs {n} ({abs(got[0] - n)} {'over' if got[0] > n else 'short'})")
        if got[1:3] != (1920, 1080):
            words.append(f"{got[1]} x {got[2]}")
        if abs(got[3] - FPS) > 0.01:
            words.append(f"{got[3]:g} frames a second")
        if words:
            wrong.append((i, got[0], ", ".join(words)))
    return found, wrong


def tell(wrong):
    for i, _, words in wrong:
        print(f"film-{i + 1:02d}  {STARTS[i] // FPS // 60}:{STARTS[i] // FPS % 60:02d}  {SHOTS[i][1]}: {words}")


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
        p.add_argument("--lufs", type=float, default=LOUD, help="loudness, -16 unless given")
        p.add_argument("--threads", type=int, default=6)
        p.add_argument("--size", type=int, default=1920, help="width, for quick tests")
        p.add_argument("--preset", default="slow", help="x264 preset, for quick tests")
        p.add_argument("--crf", type=float, default=17)
        if name == "film":
            p.add_argument("--draft", action="store_true", help="put a grey card in place of a missing shot")
        else:
            p.add_argument("--shots", required=True, help="clip names in order, with commas")
            p.add_argument("--title")
            p.add_argument("--subtitle")
    args = top.parse_args()
    if args.job == "check":
        found, wrong = survey(args.clips)
        tell(wrong)
        print(f"{38 - len(wrong)} of 38 shots are ready")
        sys.exit(1 if wrong else 0)

    size = Size(args.size)
    if args.sound and not args.sound.exists():
        sys.exit(f"{args.sound} is missing")
    if args.job == "film":
        found, wrong = survey(args.clips)
        tell(wrong)
        if not args.draft and any(n < FRAMES[i] - HOLD for i, n, _ in wrong):
            sys.exit("Some shots are missing or too short. Render them, or use --draft to see the film with grey cards.")
        folder, total = args.out / "film", TOTAL
        poster = round((STARTS[32] + FRAMES[32] / 2) if args.poster is None else args.poster * FPS), folder / "portolago-film.jpg"
        titles = film_titles(size)
        up, out_at = FADE_UP, (STARTS[38] - FADE_OUT, STARTS[38])
        outputs = [(folder / "portolago-film.mp4", size.w, size.h, args.crf), (folder / "portolago-film-720.mp4", size.w // 3 // 2 * 4, size.h // 3 // 2 * 4, args.crf + 3)]
        start = max(i for i, s in enumerate(STARTS) if s <= poster[0]) if args.poster_only else 0
        source, first = film_frames(args.clips, size, found, start), STARTS[start]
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
        outputs = [(folder / f"{args.key}.mp4", size.w, size.h, args.crf)]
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
