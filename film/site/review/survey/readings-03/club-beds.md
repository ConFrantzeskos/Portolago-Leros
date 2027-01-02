# The club garden at the landing · 2 January 2027

**The road clears the house. The beds now have soil and the footpath ends under their stone edging.** I compared two bare builds of the club area. The geometry passes this local test. The size and planting of the historical garden remain inferred. [Background and measured route](../readings-02/landing.md) · [Eleven beds](club-beds.csv) · [First comparison](comparison.md#earlier-warning-at-the-club).

## What the street check missed

The previous [section tool](../sections_33.py) mistook the letters “tree” in “Street” for vegetation. It hid all seven street meshes, several porch canopies, door leaves and parts of the market tower. [The repair](https://github.com/ConFrantzeskos/Portolago-Leros/commit/3fe07d27) recognises vegetation by name in the [shared mesh library](../../../../../pipeline/engine/mesh_audit.py). The stone ring and earth under a palm stay visible too. [Regression tests](../../../../../tests/test_ground_survey.py) use names from the scene.

I replayed both saved files without changing either mesh. Each has 36 sections, 12,996 stations at 0.25 m spacing. No holes appeared. In each file 18 sections changed. The old cut had zero street hits in both.

| Partial town | Street hits after repair | Largest height change, m | Adjacent steps over 0.45 m before → after |
|---|---:|---:|---:|
| Earlier west slope, school, barracks and Gonià | 1,587 | 0.673 | 51 → 49 |
| Club, barracks, Gonià, cinema and hotel | 1,585 | 0.668 | 48 → 46 |

**Two steps had been invisible despite the larger total count.** On N −3550 heading east, the ground rises from 7.101 to 7.738 m between E2569.75 and E2570.00, then falls from 7.771 to 7.272 m between E2579.50 and E2579.75. The cut follows the northern boundary of the town. Both transitions are between the surrounding terrain and the mortar beneath the kerb. The [west slope](../readings-02/west.md) still rises 0.330 m at E2170 N−4105 and 0.022 m at E2170 N−4021.25. These results coincide in both partial builds. Check the joined town before judging the transitions.

## What changed at the club

In the old club file the corrected check finds footpath at 93 of 141 points inside the first bed. Its top at E2489.94 N−4044.86 is 1.123 m. Elsewhere the bare earth under the second bed drops to 0.980 m. The existing planting routine sets the bed surface at 1.230 m and sinks the stems 15 mm into it. It never added the fill. A ground-contact check of the combined garden mesh found no gap, which could not tell us what was showing inside the beds.

- [Town](../../../../../pipeline/vision/town.py) trims the footpath under the middle of the stone. The planting limit is inset 120 mm and the cut grows back out by 80 mm. The road and kerb keep their lines.
- [Club](../../../../../pipeline/vision/unbuilt.py) carries the edging 300 mm below the garden datum and fills each opening to 30 mm above it. The stone top stands 60 mm above the soil. The fill extends 4 mm into the rim behind the bevel. This follows the [villa beds](../../../../../pipeline/vision/villas.py) and the existing planting height. The buried depths and soil colour are working choices.

**Repeat the test.** Build with the shared graphics queue and the project Blender Python. Give `town.py` a fresh output file and the arguments `bare unbuilt barracks gonia cinema hotel`. The first file was built with the trimmed garden at d54e64fa, before the bed repair. Both files contain 2,528 objects. Use the corrected sections for both.

1. For each of the eleven `unbuilt.BEDS`, start at each lower bounding coordinate plus 0.10 m and advance in 0.20 m steps. Retain points inside the bed inset 0.16 m. Put them on the town grid with `canon.on_grid` and use `sections_33.top`. All **3,897** now hit the garden at 1.230 m to the printed millimetre, including all 141 inside bed one. No public paving is visible inside a bed.
2. Project the triangles of each street mesh horizontally and unite their areas near the garden. The exposed bed interiors are the bed polygons inset 0.10 m. The footpath covered 4.0918 m² there and now covers zero. The earlier 4.73 and 0.06 m² checks included the rims and used an isolated street layout. Within 1.5 m of the garden, the changed footpath area including the trim beneath the stone is 4.5024 m², of which 0.00016 m² or less lies outside the rims and beds. The carriageway and roadside kerb polygons agree in both files. The changed area does not touch the kerb or the first centimetre beside it.
3. Follow local y = −4, −2 and 0 at 0.20 m intervals from x = −40 to below −15 at the landing and x = 24 to below 64 at the court. Only eight of the 375 landing samples changed by over 1 mm. All eight are inside the first bed. At y = 0, x = −21.8 a small strip of earth on the garden side remains as before. All 600 court samples agree within 1 mm. The 36 standard section tables before and after the bed repair match byte for byte.
4. Run `mesh_audit.audit_blend` on the garden and tennis court with the default 20 mm tolerance. It indexed ten ground meshes, tested one combined garden mesh and found no gap, topology fault or thin sheet. The same twelve scene-wide material warnings remain in both files, all lights or glass. This check gives no lighting approval.

The former plot-area warning alone could not tell whether a building covered a road. In the first file at 0.20 m spacing, 2,088 samples inside the Balilla plot, 404 at Mattantou 29 and 4,110 at the hotel hit the exposed carriageway. Those points are road inside a plot reservation. The test for actual obstructions is the builder's whole-town inspection from above.
