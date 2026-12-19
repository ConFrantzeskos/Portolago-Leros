# Rendering the market film with Metal

This is the macOS renderer used for *Mercato di Portolago*. It takes the [editable market](../../blender/Market.blend), the surrounding geometry, a camera track, the chapter list and the stereo soundtrack. You can preview the first frame directly from the main branch. You only need the separate soundtrack for the full film.

## Preview

Use a Metal-capable Mac, Blender 4.5 LTS, Python and NumPy, the Xcode command-line tools and FFmpeg with libx264. Allow at least 2 GB of local working space. Run the commands from the repository root. Set `BLENDER` and `PYTHON` to absolute executable paths if needed. The tested versions were Blender 4.5.13, Python 3.11 and NumPy 1.26.4.

```sh
bash pipeline/metal/render.sh preview
```

Open `pipeline/metal/work/preview.png`. The quick preview uses four sky samples and a small shadow map. All intermediates and renders stay in `work/`, which is ignored by Git and reused on subsequent runs. Copy any previous outputs you want to keep first.

To compare the exported geometry, light noise and camera buffers against the production inputs, run the following after the preview.

```sh
(cd pipeline/metal/work && shasum -a 256 -c ../reference.sha256)
```

## Full render

```sh
python3 scripts/download.py score
bash pipeline/metal/render.sh film
```

The renderer streams 3,600 RGBA frames at 2880 × 1620 to FFmpeg. The production settings use 4× multisampling, 192 sky directions and an 8192-pixel shadow map. FFmpeg scales to a 1920 × 1080 master, adds the sound and ten chapter markers, then creates a two-pass 1280 × 720 viewing copy. Look for `Mercato_di_Portolago.mp4` and `Mercato_di_Portolago_720p.mp4` in `work/`. The master uses the original encoding recipe. The 720p recipe follows the published file's bitrate and encoder settings. Renderer, GPU and encoder versions can change the result.

## Inputs and edits

- [export.py](export.py) extracts the evaluated, visible market meshes from Blender. Keep the material order and object names when making changes. The shader uses numeric material indices and the staging script looks up named elements.
- [setting.npz](setting.npz) holds the approximate town in market-local metres, including the cinema, roads, terrain, planting and water. Load it with `numpy.load("setting.npz", allow_pickle=False)`. The only arrays are `xyz` (1,952,289 float32 vertex triples), `tri` (1,804,860 int32 triangle index triples, zero-based) and `id` (one int64 palette index per triangle). The surroundings are illustrative. See the [geographic credits](../../data/island/README.md#sources-and-terms) and [reuse terms](../../LICENSE.md).
- [stage.py](stage.py) joins the town and model footings and places planting. [prepare.py](prepare.py) builds GPU buffers and the noise texture. [flight.mm](flight.mm) runs the Metal passes in [film.metal](film.metal).
- [flight.bin](flight.bin) is the original camera buffer corresponding to [path.json](../../data/market/path.json). After [editing the flight](../README.md), try `FLIGHT="$PWD/pipeline/flight.bin" bash pipeline/metal/render.sh preview`. For a framing report, run `python3 pipeline/metal/work/angles.py` after staging. It measures projected bounds before occlusion and writes `work/framing.json`.
- The default audio is `blender/music/score.wav`. To use your own render of [Arc of Light](../score.py), set `SCORE="$PWD/pipeline/score.wav"` before the film command.
