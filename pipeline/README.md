# Editing the market film

Run `python3 scripts/download.py animation` from the repository root, then open `blender/Mercato_di_Portolago.blend` to see the complete 120-second camera move and packed soundtrack. For architecture work alone, use [the market model](../blender/Market.blend). The scripts here work with those existing scenes. The finished film uses the [Metal renderer](metal/) with separate shading, so Blender previews will look different.

Run these examples from the repository root with Blender 4.5 LTS on your PATH. The Blender scripts use its bundled Python. For the two standalone generators use Python 3.11 or later with NumPy 2.x, for example in a virtual environment with `python3 -m pip install 'numpy>=2,<3'`. Generated files go into `pipeline/` and may be replaced on each run. The camera updater requires a new destination.

## Check the existing animation

```sh
blender -b --factory-startup --disable-autoexec blender/Mercato_di_Portolago.blend --python-exit-code 1 --python pipeline/checknative.py
```

The check compares all nine animation channels to [the saved flight](../data/market/path.json), samples the resulting camera transform at 18 frames and verifies the timing, marker count and packed audio checksum. It prints JSON, exits on any failed assertion and leaves the file unchanged. The reference checksum is specific to the original score.

## Change the flight

1. Edit the timed control points in [flight.py](flight.py). Each row specifies seconds, eye position, target, focal length in millimetres, bank in degrees and exposure gain. The separate courtyard keys inside `retain_court()` blend in at 78 seconds and out by 113 seconds.
2. Generate a candidate track, then inspect the clearance report for close passes through the market.
3. Apply the new values to a copy of the animated scene and verify that copy against the candidate track.

```sh
python3 pipeline/flight.py
blender -b --factory-startup --disable-autoexec blender/Market.blend --python-exit-code 1 --python pipeline/clear.py -- pipeline/path.json
blender -b --factory-startup --disable-autoexec blender/Mercato_di_Portolago.blend --python-exit-code 1 --python pipeline/apply_flight.py -- pipeline/path.json pipeline/trial.blend
blender -b --factory-startup --disable-autoexec pipeline/trial.blend --python-exit-code 1 --python pipeline/checknative.py -- pipeline/path.json
```

Use `--dry-run` in place of `pipeline/trial.blend` in the update command to edit in memory only. The updater preserves the current 3,600-frame timing, chapter markers and music. The generated JSON can vary slightly between NumPy builds, so use the exact input file when verifying a scene.

The track contains 3,600 records at 30 fps. Record zero corresponds to Blender frame one. Each record contains `eye` in local metres with Z up, a camera-to-world unit quaternion `quat` in WXYZ order, `lens` on a 36 mm horizontal sensor and linear `gain`. Exposure in stops is `log2(gain) - 0.37`. The auxiliary `flight.bin` stores four native float32 vectors per frame, each four values long. They contain eye XYZ and lens, right XYZ and gain, up XYZ and zero, then forward XYZ and zero.

The `clearance.json` report lists potential crossings and nearby surfaces. A close-up may trigger a warning. The test uses straight segments and a 5 × 5 grid of rays against visible static geometry. It cannot guarantee clearance along all curved motion between samples.

## Inspect the geometry and lighting

```sh
blender -b --factory-startup --disable-autoexec blender/Market.blend --python-exit-code 1 --python pipeline/circle_test.py
blender -b --factory-startup --disable-autoexec blender/Market.blend --python-exit-code 1 --python pipeline/join_test.py
blender -b --factory-startup --disable-autoexec blender/Mercato_di_Portolago.blend --python-exit-code 1 --python pipeline/proof.py
```

The first two tests expect the market's existing object names. They check roof continuity and radii in `circle_check.json` and the canopy junction in `join_check.json`. These are measurements of the reconstruction. The last command renders seven 944 × 531 Cycles preview images named `Cycles_<frame>.png`.

## Edit the music and chapters

`python3 pipeline/score.py` synthesises **Arc of Light** from the notes and instrument definitions in the script. It writes a 120-second stereo 48 kHz, 24-bit PCM file at `pipeline/score.wav`. No samples or sound fonts are required. To audition edits, replace the sound strip in a working copy of the scene. [chapters.txt](chapters.txt) contains the ten chapter boundaries in FFmpeg metadata format, in milliseconds.
