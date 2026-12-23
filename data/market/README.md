# Reading the market model

On the 1934 ground-floor plan (*Pianoterra*, Tav. 1), the columns stand on a circle 18 m across. The inner circle measures 12 m. Start with those two diameters when comparing a courtyard photograph with the [market model](../../blender/Market.blend).

![Palm crowns seen through the circular opening in the reconstruction](../../docs/sky.jpg)

## Evidence and interpretation

The [dimensions table](dimensions.csv) transcribes 21 labels from the [published drawing, p. 259](https://www.byterfly.eu/islandora/object/librib%3A405510/datastream/PDF/content/librib_405510.pdf#page=285). Pixel positions start at the top left of a 1664 × 1358 copy. One faint inscription has a question mark and a blank numeric field. If you can read it, keep the original transcription alongside yours.

The [bibliography](sources.csv) links to 46 references and plates in external collections, including historic photographs, municipal records and town plans. Cite the page or plate for the feature you discuss.

The market combines details from several periods. We had to interpret the alignment of the wings, mouldings, interior finishes, planting and concealed surfaces. A ruler in Blender measures this version of the market. A claim about the building itself needs independent evidence.

## Geometry and coordinates

- [geometry.json](geometry.json) lists the 454 visible market objects and 59 materials exported for the film. Each object has a local bounding box (`lo`, `hi`), triangle and corner counts, and zero-based material indices. The export contains 2,996,668 triangles. Coordinates are in local metres, with Z up.
- [setting.json](setting.json) lists the surroundings used in the film. To convert a town point to market coordinates, multiply the 4 × 4 `matrix` by the column vector `[x, y, z, 1]`. This alignment is provisional and visual. Keep the two coordinate systems distinct when comparing the building with an island layer.
- Both inventories retain the `source_sha256` of the earlier production input. For checksums of the release copies, see the [published model checks](checks/).

## Animation

[path.json](path.json) samples the camera at 30 fps. Entry 0 corresponds to Blender frame 1. Each entry gives the local camera position in metres (`eye`), camera-to-world rotation in WXYZ order (`quat`), focal length in millimetres (`lens`) and positive linear exposure multiplier (`gain`). See the [editing guide](../../pipeline/) for sensor dimensions, exposure conversion and commands.

## Verification

The [roof report](checks/circle_check.json) measures nine radial profiles and checks continuity around the opening. The [canopy report](checks/join_check.json) checks tangency at the post and the join between the underside and the outer slab. The [animation report](checks/native_check.json) checks all nine channels, ten chapter markers and the packed score.

These reports cover the released files. Include a fresh report with proposed changes so reviewers can compare the results.
