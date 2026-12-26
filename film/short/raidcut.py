"""Join the seven shots of the raid of 26 September 1943 into one film.

python raidcut.py CLIPS SOUNDS OUT [--draft] [--size 1920] [--preset slow]

CLIPS holds raid-01.mp4 to raid-07.mp4 from pipeline/vision/raid.py, SOUNDS the wav files of raidsound.py. The shots, their order
and their words stand in pipeline/vision/raidplan.py. The cuts are hard and the sound of each shot stays with it. OUT/raid.mp4 is
the name the page in film/site looks for, so OUT can be its media folder. --draft puts a grey card in place of a missing shot.
"""

import argparse
import subprocess
import sys
from pathlib import Path

import numpy as np

import cut
import raidplan
import sound

LAST = ["About seventy of the crew of the Greek destroyer Vasilissa Olga were killed. The British destroyer Intrepid was hit again that afternoon and capsized during the night."]      # facts F111 and F122
NOTE = ["This film was made on a computer, from charts, photographs and the accounts of people who were there."]
END, GAP = 11.0, 1.5                       # seconds of black after the last shot, and how much of it passes before the first words


def main():
    top = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    top.add_argument("clips", type=Path)
    top.add_argument("sounds", type=Path)
    top.add_argument("out", type=Path)
    top.add_argument("--draft", action="store_true")
    top.add_argument("--size", type=int, default=1920)
    top.add_argument("--preset", default="slow")
    top.add_argument("--crf", type=float, default=17)
    top.add_argument("--threads", type=int, default=6)
    top.add_argument("--lufs", type=float, default=-23.0, help="quieter than the other films, so that the few loud seconds can be loud")
    args = top.parse_args()
    size, shots = cut.Size(args.size), raidplan.SHOTS
    lost = [f"{q['shot']}{end}" for q in shots for folder, end in ((args.clips, ".mp4"), (args.sounds, ".wav")) if not (folder / f"{q['shot']}{end}").exists()]
    if lost and not args.draft:
        sys.exit("Missing: " + ", ".join(lost))
    counts = [round(q["seconds"] * cut.FPS) for q in shots]
    begins = [sum(counts[:i]) for i in range(len(counts))]
    body = sum(counts)
    total = body + round(END * cut.FPS)

    titles = [cut.Title([(cut.typeset(line), 1.0) for line in cut.wrap(words)], b + round(a * cut.FPS), b + round(z * cut.FPS), size)
              for q, b in zip(shots, begins) for a, z, words, *_ in q.get("text", [])]
    half = body + round((GAP + (END - GAP) * 0.52) * cut.FPS)
    for lines, a, z, k in ((LAST, body + round(GAP * cut.FPS), half - 6, 1.0), (NOTE, half + 6, total - 8, 0.8)):
        titles.append(cut.Title([(cut.typeset(line), k) for words in lines for line in cut.wrap(words)], a, z, size))

    def pictures():
        for q, n in zip(shots, counts):
            clip = args.clips / f"{q['shot']}.mp4"
            grey = cut.from_image(cut.Image.new("RGB", (size.w, size.h), (52, 54, 53)), size)
            print(q["shot"], "from", clip if clip.exists() else "a grey card", flush=True)
            yield from cut.exactly(cut.frames(clip, size) if clip.exists() else iter([grey]), n, clip.name)
        for _ in range(total - body):
            yield size.black

    args.out.mkdir(parents=True, exist_ok=True)
    whole, ready = args.out / ".raid.whole.wav", args.out / ".raid.part.wav"
    track = np.zeros((2, round(total / cut.FPS * cut.RATE)), np.float32)
    for q, b, n in zip(shots, begins, counts):
        path = args.sounds / f"{q['shot']}.wav"
        if path.exists():
            got = subprocess.run([cut.FFMPEG, "-v", "error", "-i", str(path), "-ac", "2", "-ar", str(cut.RATE), "-f", "f32le", "-"], capture_output=True, check=True).stdout
            x = np.frombuffer(got, "<f4").reshape(-1, 2).T[:, :round(n / cut.FPS * cut.RATE)]
            at = round(b / cut.FPS * cut.RATE)
            track[:, at:at + x.shape[1]] += x[:, :track.shape[1] - at]
    try:
        sound.save(whole, track)
        cut.sound(whole, total, ready, args.lufs, 1.5)
        cut.encode(pictures(), total, size, titles, 36, (body - 18, body), [(args.out / "raid.mp4", size.w, size.h, args.crf)], ready, (begins[3] + round(7.0 * cut.FPS), args.out / "raid.jpg"), args)
    finally:
        whole.unlink(missing_ok=True)
        ready.unlink(missing_ok=True)


if __name__ == "__main__":
    main()
