# Portolago · Leros

An open reconstruction of Lakki (Λακκί), the harbour town on Leros once called Portolago. The first detailed study follows the municipal market from the clock tower through the brick arcade and into the circular courtyard.

[![The clock tower and circular market roof seen from above in the reconstruction](docs/overhead.jpg)](https://raw.githubusercontent.com/ConFrantzeskos/Portolago-Leros/main/film/Mercato_di_Portolago_720p.mp4)

**[Watch the two-minute film](https://raw.githubusercontent.com/ConFrantzeskos/Portolago-Leros/main/film/Mercato_di_Portolago_720p.mp4)** · [All downloads](https://github.com/ConFrantzeskos/Portolago-Leros/releases/tag/v1.0.0) · [Island data](data/island/) · [Suggest a correction](https://github.com/ConFrantzeskos/Portolago-Leros/issues/new/choose)

## Choose a starting point

| Download | What you can do |
| --- | --- |
| [Market model · 16 MB](https://github.com/ConFrantzeskos/Portolago-Leros/releases/download/v1.0.0/Market.blend) | Edit the architecture or compare a detail from one of 14 study cameras. |
| [Animated market · 139 MB](https://github.com/ConFrantzeskos/Portolago-Leros/releases/download/v1.0.0/Mercato_di_Portolago.blend) | Play all 3,600 frames at 30 fps in Blender with the original music packed into the scene. |
| [Lakki town study · 97 MB](https://github.com/ConFrantzeskos/Portolago-Leros/releases/download/v1.0.0/Lakki_Town.blend) | Explore the harbour, school, church, cinema and streets on a nine-minute draft tour. [15 stops and coordinates](blender/). |
| [Finished film · 288 MB](https://github.com/ConFrantzeskos/Portolago-Leros/releases/download/v1.0.0/Mercato_di_Portolago.mp4) | View *Mercato di Portolago* at 1920 × 1080 with ten chapters. |
| [Arc of Light · 35 MB](https://github.com/ConFrantzeskos/Portolago-Leros/releases/download/v1.0.0/Arc_of_Light.wav) | Listen to the original 48 kHz, 24-bit stereo score. |

The scenes were checked in **Blender 4.5 LTS**. The town study has simplified materials and an earlier version of the market. Use the separate market model for architectural detail. The film uses a [custom Metal renderer](pipeline/metal/), so Blender previews have different lighting and shading.

## Explore the evidence

[Plan measurements and historical sources](data/market/) document the 1934 drawing and distinguish confident readings from uncertain ones. The market combines details from different periods. A useful first contribution is to identify which period a particular opening, clock face or finish belongs to.

[The Leros layers](data/island/) include the present-day shoreline, 1,013 road and path segments, 7,142 machine-detected building footprints and a Copernicus surface elevation grid. Open the three GeoJSON files and the GeoTIFF together in QGIS. The layers give the town its geographic context. Building outlines and heights need checking against local evidence.

## Work locally

```sh
git clone https://github.com/ConFrantzeskos/Portolago-Leros.git
cd Portolago-Leros
python3 scripts/check.py
```

The clone includes [Market.blend](blender/Market.blend), the [720p film](film/Mercato_di_Portolago_720p.mp4), data and source code. The following optional command downloads the two larger Blender files and checks their [SHA-256 digests](SHA256SUMS).

```sh
python3 scripts/download.py animation town
```

You can also request `film`, `score` or `all`. The downloader uses the Python standard library and preserves existing files. See [editing the animation and score](pipeline/) and [rendering on macOS](pipeline/metal/) for the next steps.

## Contribute

[Open an issue](https://github.com/ConFrantzeskos/Portolago-Leros/issues/new/choose) with a dated observation, a page reference or a correction. Greek, Italian and English sources are welcome. For model edits, data changes and code, follow the [contribution guide](CONTRIBUTING.md) and submit a pull request.

## Reuse and credits

[MIT for original code and CC BY-SA 4.0 for original creative work and research data](LICENSE.md). Geographic sources retain their [individual terms](data/island/README.md#sources-and-terms), including © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), Microsoft and Copernicus. See [credits and provenance](CREDITS.md) before redistributing the files.
