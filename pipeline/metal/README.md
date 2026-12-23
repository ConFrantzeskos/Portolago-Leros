# Rendering the market film with Metal

The macOS renderer for *Mercato di Portolago* combines the [editable market](../../blender/Market.blend) with its surroundings, camera track, chapters and stereo soundtrack. You can preview the first frame directly from the main branch. Download the separate soundtrack for the full film.

## Preview

You’ll need a Metal-capable Mac, at least 2 GB of local working space, Blender 4.5 LTS, Python, NumPy, the Xcode command-line tools and FFmpeg with libx264. We tested Blender 4.5.13, Python 3.11 and NumPy 1.26.4.

Run the commands from the repository root. If necessary, set `BLENDER` and `PYTHON` to absolute executable paths. Each run reuses the work directory, which Git ignores. Copy any outputs you want to keep before you start.

```sh
bash pipeline/metal/render.sh preview
```

Open `pipeline/metal/work/preview.png`. The preview uses four sky samples and a small shadow map. Intermediate files and renders stay in `work/`.

After the preview, compare the exported geometry, light noise and camera buffers with the production inputs.

```sh
(cd pipeline/metal/work && shasum -a 256 -c ../reference.sha256)
```

## Full render

```sh
python3 scripts/download.py score
bash pipeline/metal/render.sh film
```

The renderer streams 3,600 RGBA frames at 2880 × 1620 to FFmpeg, using 4× multisampling, 192 sky directions and an 8192-pixel shadow map. FFmpeg adds the soundtrack and ten chapter markers, then makes two files in `work/`.

- `Mercato_di_Portolago.mp4` is the 1920 × 1080 master, scaled and encoded with the original settings.
- `Mercato_di_Portolago_720p.mp4` is the 1280 × 720 viewing copy. The two-pass encode uses the published 720p file’s bitrate and encoder settings.

Renderer, GPU and encoder versions can affect the result.

## Inputs and edits

- [export.py](export.py) extracts the visible, evaluated market meshes from Blender. Keep the materials in order because the shader uses numeric indices. Keep object names intact so the staging script can find them.
- [setting.npz](setting.npz) holds the cinema, roads, terrain, planting and water in market-local metres. Load this approximate town model with `numpy.load("setting.npz", allow_pickle=False)`. Its three arrays are `xyz` (1,952,289 float32 vertex triples), `tri` (1,804,860 zero-based int32 triangle index triples) and `id` (one int64 palette index per triangle). See the [geographic credits](../../data/island/README.md#sources-and-terms) and [reuse terms](../../LICENSE.md).
- [stage.py](stage.py) joins the town to the model footings and places the plants. [prepare.py](prepare.py) builds GPU buffers and the noise texture. [flight.mm](flight.mm) runs the Metal passes in [film.metal](film.metal).
- [flight.bin](flight.bin) is the original camera buffer for [path.json](../../data/market/path.json). After [editing the flight](../README.md), preview your track with `FLIGHT="$PWD/pipeline/flight.bin" bash pipeline/metal/render.sh preview`. After staging, run `python3 pipeline/metal/work/angles.py` for a framing report. It measures projected bounds before occlusion and writes `work/framing.json`.
- The default soundtrack is `blender/music/score.wav`. To use your own render of [Arc of Light](../score.py), prefix the film command with `SCORE="$PWD/pipeline/score.wav"`.
