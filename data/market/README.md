# Reading the market model

The 1934 ground-floor plan (*Pianoterra*, Tav. 1) gives the column circle a diameter of 18 m. The inner circle is marked 12 m. Those are two useful checks when comparing a photograph of the courtyard with the [market model](../../blender/Market.blend).

![Palm crowns seen through the circular opening in the reconstruction](../../docs/sky.jpg)

## Evidence and interpretation

[Dimensions](dimensions.csv) transcribes 21 labels from the [published drawing, p. 259](https://www.byterfly.eu/islandora/object/librib%3A405510/datastream/PDF/content/librib_405510.pdf#page=285). The pixel positions refer to a 1664 × 1358 copy of the plan, measured from the top left. A blank numeric value indicates that a faint inscription is too uncertain to use. Preserve the original reading if you propose another interpretation.

[Sources](sources.csv) links to 46 references and plates, including historical photographs, municipal records and plans for the wider town. The links point to external collections. Cite the page or plate when discussing a feature.

The reconstruction combines details from different dates. The wing alignment, mouldings, interior finishes, planting and concealed surfaces involve interpretation. A dimension measured in Blender describes this version of the model. A claim about the original building needs independent evidence.

## Geometry and coordinates

- [geometry.json](geometry.json) records the film export of 454 visible market objects and 59 materials. Each object has a local bounding box (`lo`, `hi`), triangle and corner counts, and zero-based material indices. The export contains 2,996,668 triangles. Distances use local metres with Z up.
- [setting.json](setting.json) records the surrounding geometry selected for the film. The 4 × 4 `matrix` maps a town point to the market frame. Multiply the matrix by the column vector `[x, y, z, 1]`. This is a provisional visual alignment. Keep the two coordinate systems distinct when comparing an island layer with the building.
- Both inventories preserve the `source_sha256` of the earlier production input. Use the [published model checks](checks/) for the checksums of the release copies.

## Animation

[path.json](path.json) samples the camera at 30 fps. Array entry 0 corresponds to Blender frame 1. Each record stores the local camera position in metres (`eye`), its camera-to-world rotation in WXYZ order (`quat`), the focal length in millimetres (`lens`) and a positive linear exposure multiplier (`gain`). See [the editing guide](../../pipeline/) for the sensor, exposure conversion and commands.

## Verification

The [roof report](checks/circle_check.json) measures nine radial profiles and checks continuity around the opening. The [canopy report](checks/join_check.json) checks tangency at the post and the junction of the underside with the outer slab. The [animation report](checks/native_check.json) checks all nine channels, ten chapter markers and the packed score. These reports describe the released files. Keep a new report alongside a proposed change so reviewers can compare them.
