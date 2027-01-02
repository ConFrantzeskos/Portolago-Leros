# The modern map against the photographs · 2 January 2027

**Keep the present grid. A roof is a poor substitute for a point on the road.** On the 2021 picture all six roofs fall north of the same features on the 2024 picture, by 4.33 m on average after the sea wall shift. In the street and on the courts the mean northward difference is 0.69 m. A further shift to align the roofs would spoil the ground.

[All 24 pairs in metres](grid-check.csv) · [First 21 image marks](grid-pixels.csv) · [Three further ground checks](grid-extra.csv) · [What the builder used](used.md)

| First source minus GeoEye-1 | Mean E | Mean N | Median distance | RMS distance | Largest | Over 1.5 m |
|---|---:|---:|---:|---:|---:|---:|
| J1–6 · OpenStreetMap junctions | −0.040 | +0.014 | 1.091 | 1.547 | 2.887 | 2 |
| M1–6 · Microsoft building centres | +0.273 | −0.270 | 0.492 | 0.718 | 1.400 | 0 |
| V1–6 · earlier apparent roofs | +0.761 | +4.330 | 4.277 | 4.561 | 6.594 | 6 |
| V7–12 · earlier ground | +0.160 | +0.694 | 0.717 | 0.832 | 1.371 | 0 |

All distances are horizontal, computed before rounding. Each row has six comparisons. The headings J, M and V distinguish selected marks. The [other three tests](frame-check.md) concern the historical views and plan. None of these comparisons measures absolute geolocation.

## What was known

I marked the 21 first points in image space before looking up the comparison nodes, polygons and current combined shifts. I knew the town, had previously used the sea wall shift, and had seen one of the Microsoft estimates. The [first file](grid-pixels.csv) has SHA-256 `e60f9e3e120a5ba6b41253e01e2e792ec89f00b95571ad88db44f8b5748c0dc6`. I retained every mark. The three additional ground points were read **after** seeing the roof mismatch. V9, V11 and V12 reuse the 2024 pixels of J2, J3 and J6. The first three ground pairs alone give 0.658 m RMS. V10 is the paved disk inland of the central jetty. Use the pixels to locate it.

The sea wall was the only registration feature for the earlier satellite view. All twelve V marks are off it. For OpenStreetMap the nine original controls are unnamed. The frame records two sets of 211 and 305 corners with no identifying list in the frame. Reuse cannot be excluded for either source. The vectors may themselves come from related photography. An additional reader is recorded. No second independent control or new fit is claimed.

## How to repeat

Use Esri World Imagery, GeoEye-1 of 10 August 2024, and [Wayback 12457](../codex-methods/frame.md), identified at the quay as WorldView-3 of 2 July 2021. The northern tiles are from the same release. A change of acquisition within the mosaic remains possible. At zoom 18 add the sheet coordinates in pixels to the top left **edge** of tile (150623, 101911), x right, y down. Integer indices refer to pixel boundaries. Use only the tiles covering the stated pixels.

With X = (150623 × 256 + u) / 2²⁶ and Y = (101911 × 256 + v) / 2²⁶, longitude is 360X − 180 degrees and latitude is atan(sinh(π(1 − 2Y))) converted to degrees. Use the [project ruler](../../../../../pipeline/vision/ruler.py) for E and N. Apply the [recorded shifts](../../../../../pipeline/vision/canon/frame.toml) to the **first** source only. The second is the 2024 image. The 900 m scale and turn checks describe the comparison. As in the [wall reduction](../wall-check.md), no second rotation about an assumed origin was applied. The 24 reference points return to their image marks to within 0.001 px.

### Road crossings

Take the apparent meeting of the road axes. Build an undirected graph from consecutive longitude and latitude pairs in [the road file](../../../../../data/island/osm/roads.geojson). Count distinct neighbours, ignoring self-links. Use vertices with at least three. Add (−0.90, 0) m to each and take the nearest junction. The file lists the raw longitude and latitude, the way numbers, degree and distance to the next candidate.

J1 at the western junction is 2.57 m west and 1.32 m north of the visual centre. J4 at the east of the market misses by 1.81 m. Trees and kerb returns make the visual centre uncertain, and a mapped route need not follow the centre of the pavement. J5 is near a planted island with more than one possible node. Its next candidate is 6.0 m away. J3's 0.04 m agreement is smaller than a tenth of a pixel. The near-zero mean across town conceals local differences.

### Building outlines

Each 2024 mark is the arithmetic mean of the four apparent corners written in the pixel file. All six means reproduce exactly. Select the nearest polygon centroid from [the Microsoft file](../../../../../data/island/microsoft/footprints.geojson) after converting its ring to the grid and adding (−0.20, +0.05) m. The output gives the original `source_line` and the common area as a percentage of each shape, roof first. The six span 468 m east to west and 407 m north to south.

All six overlaps cover over 91% of the picked roof. M4 covers only 75.5% of the automated footprint and gives the largest centre discrepancy. M2 is the ice works and M3 the main Regina range. With no measured height for every roof and no known view angle for the source of the outlines, compare apparent centres only. A close match cannot locate a foundation or identify its date.

### The two dates

Add (+0.36, +1.84) m to the Wayback grid point. For V1–6 compare the apparent corners as marked. Across the direction of [the earlier lean estimate](../roofs21.md) less the later one, (+0.051, +0.386) m per metre of height, the six discrepancies are −0.40, +0.49, +0.23, −0.02, −0.13 and +0.95 m. The positive transverse axis points east and slightly south. V6, the ice works, is the weakest. Subtracting the differential lean for trial heights of 6, 10 and 14 m across all roofs gives RMS distances of 2.40, 1.33 and 1.62 m. No height was solved from these differences. A wrong match or a local mosaic error can also move a corner.

V7–12 compare the parade disk, a tennis court corner, three road crossings and the small paved island. Reversing the Wayback shift worsens their RMS from 0.83 to 3.07 m, whereas reversing it on the roofs alone would deceptively improve their RMS from 4.56 to 1.38 m. The same sign check worsens junctions from 1.55 to 2.34 m and automated centres from 0.72 to 0.98 m.

**Doubt in the CSV** is a conditional judgement of a 19-in-20 allowance for repeating the comparison. Multiply the sum of the pixel allowances by 0.48 m and add a working allowance of twice the stated scatter for roads or Wayback. For the automated polygons use the 5.28 m worst earlier [omitted centre](../codex-methods/places.md) as a conservative proxy. Round up to a tenth. The allowances on V1–6 apply to apparent positions only. They exclude an unknown roof-to-foot correction. None covers misidentification, historical changes or absolute accuracy. Six related points cannot determine a confidence limit.
