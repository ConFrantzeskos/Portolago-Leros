# Editing the market film

For the wider town, see [building and checking the architectural atlas](atlas/).

Run all commands from the repository root. For the 120-second camera move and packed soundtrack, run `python3 scripts/download.py animation` and open `blender/Mercato_di_Portolago.blend`. For architecture alone, open [the market model](../blender/Market.blend). The film’s [Metal renderer](metal/) shades the scene differently from Blender’s preview.

Put Blender 4.5 LTS on your PATH. It uses its bundled Python. The flight and score generators need Python 3.11 or later with NumPy 2.x. In a virtual environment, run `python3 -m pip install 'numpy>=2,<3'`.

Save any outputs you need from `pipeline/` before rerunning a generator. The camera updater requires a new filename.

## Check the existing animation

```sh
blender -b --factory-startup --disable-autoexec blender/Mercato_di_Portolago.blend --python-exit-code 1 --python pipeline/checknative.py
```

The script compares all nine animation channels with [the saved flight](../data/market/path.json) and samples the resulting camera transform at 18 frames. It checks timing, marker count and the original packed score’s checksum, then prints JSON. A failed assertion stops the script. The scene stays unchanged.

## Change the flight

1. Edit the timed control points in [flight.py](flight.py). Each row gives the time in seconds, eye position, target, focal length in millimetres, bank in degrees and exposure gain. The courtyard keys in `retain_court()` blend in at 78 seconds and out by 113 seconds.
2. Generate the track and check camera clearance with the first two commands. Review close passes before continuing.
3. The last two commands apply the track to a new scene copy and verify the copy against that track.

```sh
python3 pipeline/flight.py
blender -b --factory-startup --disable-autoexec blender/Market.blend --python-exit-code 1 --python pipeline/clear.py -- pipeline/path.json
blender -b --factory-startup --disable-autoexec blender/Mercato_di_Portolago.blend --python-exit-code 1 --python pipeline/apply_flight.py -- pipeline/path.json pipeline/trial.blend
blender -b --factory-startup --disable-autoexec pipeline/trial.blend --python-exit-code 1 --python pipeline/checknative.py -- pipeline/path.json
```

For a test in memory, substitute `--dry-run` for `pipeline/trial.blend` in the update command and skip the final check. The updater keeps the 3,600-frame timing, chapter markers and music. NumPy builds can produce slightly different JSON. Verify a saved scene with the exact input file used to create it.

The track has 3,600 records at 30 fps. Record zero is Blender frame one. Each record stores the eye position `eye` in local metres with Z up, the camera-to-world unit quaternion `quat` in WXYZ order, the focal length `lens` in millimetres for a 36 mm horizontal sensor and the linear exposure multiplier `gain`. Exposure in stops is `log2(gain) - 0.37`.

The auxiliary `flight.bin` stores four vectors per frame, each with four native float32 values. In order, they hold eye XYZ and lens, right XYZ and gain, up XYZ and zero, then forward XYZ and zero.

The `clearance.json` report flags possible crossings and nearby surfaces. A close-up can trigger a warning. The test uses straight segments and a 5 × 5 grid of rays against visible static geometry. A curved path between samples can still clip a surface.

## Inspect the geometry and lighting

```sh
blender -b --factory-startup --disable-autoexec blender/Market.blend --python-exit-code 1 --python pipeline/circle_test.py
blender -b --factory-startup --disable-autoexec blender/Market.blend --python-exit-code 1 --python pipeline/join_test.py
blender -b --factory-startup --disable-autoexec blender/Mercato_di_Portolago.blend --python-exit-code 1 --python pipeline/proof.py
```

The first two tests rely on the market’s existing object names. They record roof continuity and radii in `circle_check.json` and the canopy junction in `join_check.json`. Both measure the reconstruction. The final command renders seven 944 × 531 Cycles previews named `Cycles_<frame>.png`.

## Edit the music and chapters

Run `python3 pipeline/score.py` to synthesise **Arc of Light** from the script’s notes and instrument definitions. It writes 120 seconds of stereo audio to `pipeline/score.wav` at 48 kHz, 24-bit PCM. It needs no samples or sound fonts. To hear your edits, replace the sound strip in a working copy of the scene.

[chapters.txt](chapters.txt) lists the ten chapter boundaries in milliseconds, in FFmpeg metadata format.
