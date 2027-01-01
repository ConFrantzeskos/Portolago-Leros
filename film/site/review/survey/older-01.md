# Six house sites and the two ranges south of Regina

1 January 2027 · Mac reading for the builder · **Checked by the measurer. Independent judgement due.**

**Two ranges have measurable outlines. Five proposals stay outside the town. The sixth site falls inside a building we already have.** The [place entries](../../../../pipeline/vision/canon/places.toml) keep the dates apart. The age assigned to a plot cannot settle the date of the fabric inside it.

## The six sites

The first four columns below describe apparent tops in the 2024 image. A turn measures the long axis anticlockwise from east, modulo 180°. Widths include trim and sometimes part of an adjoining roof. The last column gives a separate judgement on April 1938. Numbers of storeys are what I read on O0754 A2 for the property in 2015. No measured elevation survives in those figures.

| Site | Centre E, N, m | Rough envelope, m and turn | Centre and turn allowance | Storeys | Decision for April 1938 |
|---|---|---|---|---|---|
| 1 · plot 118 | 2621.4, −3698.2 | 16.5 × 7.4 at 9° | 3 m, 10° | 2 | Probable earlier house. W03 falls near the smaller southern part at 2618, −3706. The large top to its north is a poor match. Hold both extents. |
| 2 · plot 145 | 2557.8, −3690.4 | 9.8 × 8.4 at −76° | 3 m, 14° | 2 | Probable. W01 falls within 2 m of the apparent top in one fit, 8 m away in another. The corner of the register is too far outside the controls. |
| 3 · near 40A | 2878.1, −3873.0 | 10.1 × 9.3 at −12° | 3 m, 12° | 1 | Leave the verge open. E18 lies about 20 m east. The corner appears open on two early views. The modern pale return could include a canopy. |
| 4 · north | 2735.0, −3658.1 | 12.2 × 11.5 at 15° | 3 m, 12° | 2 | Unknown. The field survey includes houses up to 1943. At the corresponding position in O0638 trees break the sightline. |
| 5 · west | 2448.3, −3799.1 and 2462.8, −3799.2 | 10.8 × 9.3 at −66° and 14.4 × 9.2 at 14° | 4 m, 15° | 2 on the parcel | Unknown. A cleft separates the two roofs. Neither the plot colour nor the distant print identifies the original walls. |
| 6 · behind the ice works | 2409.3, −3930.0 | about 14.6 × 14.5 at 67° | 3 m, 10° for this check | 2 | **Already mapped.** The point 2408, −3936 lies inside mattantou-29. Its outline covers 88.3% of the picked top, which covers 86.4% of its footprint. The earlier date rests on a proposed camera station for the 1935 parade. Keep that inference separate. |

The given position of the commander’s house in the town is over 300 m from site 6. At Mattantou the 155.61° turn is the front, perpendicular to the 65.61° axis. Its [8 m wall top](../../../../pipeline/vision/gonia.py) is inferred. The apparent square in this comparison does not replace the stepped plan. For 1–5 the metric heights remain unknown. On the KAAF south-west image a 4–5 m trial places the third return across the pale canopy and an 8–10 m trial reaches the fourth site's white roof and rooftop structures. These are searches for the right edge. They cannot give the height of a 1938 wall.

### What the earlier photographs actually cover

I used the [shared camera library](../../../../pipeline/engine/photogrammetry.py) and the town cameras. Taking the six supplied points at local ground plus 5 m, the working camera called air-1940 gives (1602,−95), (1512,−183), (1012,877), (2231,88), (869,−257) and (257,−268) on a 1610 × 1064 print. **Only the third site is in frame.** The archive lists competing dates of 1938 and 1940. The projected apparent roof corners at local grade and 4 m above span x918–1032, y821–929. The kerb, vegetation and open ground run through that area. O0638 shows the verge again around x676–793, y491–548 after the war. Check the uncut KAAF south-west original around (3210,1390) and (960,1180) for the modern comparisons. The camera's cut must be inverted before looking in that file.

On [O0746](registry-codex-31.md) keep the first marks unchanged. I cannot certify all the digits in the F numbers. I added the centres of N01, N02, W04 and N05 from the [first reading](registry-codex-31.csv) against the polygon centroids of villas 1–4. With the [twelve old controls](registry-controls-31.csv) and these four, the atlas projective fit puts W03 at 2617.7, −3705.7, W01 at 2556.9, −3691.9 and E18 at 2897.9, −3871.3. Each villa left out in turn misses by 3.2, 1.2, 1.9 and 2.4 m. The four villas alone under a similarity give W03 at 2617.5, −3708.7 and W01 at 2556.6, −3698.0. The two readings of this sheet share one source. A legible original with local lot corners would decide the first two sites.

## The barracks

Kostopoulos O0755 PDF p. 273 directs us to **drawing 25, O0698**. Drawing 22 concerns the customs house and Balilla. The unbuilt proposals in X0183 pp. 242–244 and O0698 cannot supply the dimensions of these two ranges. The 1936 date for the whole barracks in dossier 02 does not independently date the two additions.

| Range | Roof projected to ground, centre and turn | Envelope and margin | Reading of the hill photograph |
|---|---|---|---|
| Low corner | 2582.12, −3655.39 at 20° | 27.9 × 9.6 m, allow 2.5 m in placement and 5° | One row of windows. About 6 m above grade, allow 2.5 m. |
| Long south | 2523.69, −3672.89 at 19.5° | 65.6 × 18.0 m including rear projections, allow 2.5 m in placement and 3° | Two rows. About 11.5 m above grade, allow 2.5 m. |

These are provisional outlines for comparison. The same fabric in April 1938 remains unproved. **O0754 A3 marks both orange, 1943–90**, while the main Regina building is brown. A2 gives one and two storeys. The early view has buildings of those heights in those positions. Possible explanations include a later replacement, a change of use recorded as a new building or an error in dating. Seek the 1930s acceptance plans and post-war conversion drawings before choosing. Do not count the 48 slides in X0287 as independent evidence. Slides 27 and 28 repeat the two maps.

- **Hill photograph.** O0616 and X0016 are two prints of the same exposure. On O0616, 1500 × 844, the two-storey eave runs roughly from x355 to 635 around y104–107. The lower roof reads around y141–144 to about x770. I used [the hill camera](church-hill-30.json). Refit with the shared solver gives 2.01 px on the ties and 2.23 px on the withheld marks. Omitting one tie moves the camera up to 19.59 m. Regina itself supplies three ties. This comparison tests the neighbouring roof heights, never the entire placement independently. At the south-west and north-west ends the long range gives 11.3–11.9 and 10.9–11.5 m above ground, the low range 6.1–6.7 and 5.8–6.4. The eastern corners would give up to 13.3 and 7.4 m. The left silhouette also extends about 23 px beyond the trial. The eaves have not been fitted as precise corners.
- **Vertical photograph.** O0365, AIAL 2023 slide 97, 3000 × 1687. A local similarity on the two ends of Regina, sheet (−34,0) and (34,0), to pixels (1968,141) and (1959,108) puts the long centre near (1938,158) and the short one near (1967,148). A long pale strip and dark western edge are visible. The shorter patch is weak. One pixel is about 2 m and the two endpoints alone cannot establish absolute accuracy. No extrapolation across the island.
- **Map check.** The [Nikiforos survey](http://ir.lib.uth.gr/xmlui/handle/11615/46547) classifies properties. Read its own legend and p. 98. On the 2648 × 1838 embedded A3 image the six search centres lie around (987,366), (888,352), (1399,625), (1161,294), (735,526) and (665,736). The south ranges are around (929,297) and (841,324). Compare the 2667 × 1851 A2 image near (982,332) and (894,360). The survey's age interval includes 1943 in the text. Its boundary is ambiguous. The companion presentation is the same study.

## Repeat the modern comparison

I knew the six search points. I saved the [roof picks](older-roofs-01.csv) before opening the builder’s size and registry columns. The 2021 and 2024 readings were made by one person. The two dates share provider processing. The Microsoft source image is unnamed, so these comparisons do not warrant independent sign-off.

Use the shared [ruler](../../../../pipeline/vision/ruler.py) at zoom 18. Windows are 44 m wide, 484 px, north up, centred on the six points in the [brief](../briefs/codex.md). Convert the pixel edge x,y to metres by adding ((x−242)/11, (242−y)/11) to each centre. Compare the polygon with [Microsoft](../../../../data/island/microsoft/footprints.geojson) using the atlas grid and the source_line in each row. The enclosing rectangle gives the long axis, unstable for near squares. Microsoft lines 30046, 17324, 47535, 39017, 9471, 34833 and 45855 overlap 91, 92, 95, 88, 97, 93 and 91% of the respective 2024 patches. The separate small part of 1 is 40850. These are overlaps of roof patches, not percentages of historical accuracy.

For the ranges use 8 px per metre, origin at the upper left. Low origin (2556,−3631), 2024 corners (94,193), (303,115), (324,189), (120,262). Long origin (2480,−3627), 2024 corners (91,399), (117,389), (111,364), (260,309), (268,343), (398,299), (390,259), (546,204), (555,231), (583,222), (624,324), (133,510). Subtract (0.04,0.12) m per metre of estimated height from these tops. Microsoft 7266 and 22325 cover 96% and 94% of these reduced patches and give 17.8° and 18.5°. The 2021 main roofs, before reduction, read (97,185), (303,110), (321,189), (122,259) and (100,365), (590,191), (628,294), (142,474). Their axes give 19.4° and 20.3°. The allowances are working limits for comparison, not statistical confidence intervals. No model geometry or finished imagery follows from this reading alone.

## Five checks before signing the ground

These refer to the last [survey departures](plots-30.md#ground-against-the-survey) and [numbered groups](ground-departures-30.csv). The figures are differences from a surface model, not proof of a building error.

1. **School, group 7.** Over 0.5 m. Show the end of the yard and the bank in a section through 2966.25, −3943.75 against the old shore. The 5.70 m cut is 27 m from the school.
2. **Store, ice works and parade, 2 and 5.** Over 0.5 m. Test the end of the 85 m parade against the 1935 print and section the 2.67 m cut at 2290, −3966.25.
3. **Casa Rossa, 12 and 15.** Over 0.5 m. Show the return of the western terrace on a period view and section the 1.81 and 1.96 m cuts at its limits.
4. **Regina and the survey margin, 1, 3, 4, 6, 8, 10, 11, 14 and 19.** Over 0.5 m on the hillside, only 0.056 m at the repaired pavement. Trace the join through 2587.64, −3562 to the northern contour.
5. **Gonia and Temenia shore cuts, 13, 16, 17 and 20–28.** Over 0.5 m in the raw samples. Show the wet and dry masks against the historic quay and repeat the dry-only check before moving any land.

Groups 9 and 18 remain on the documented commander's terrace. Separately, withhold the square from four camera fits, demonstrate recovery of the planted 0.9 m displacement and bring the prints for a fresh judgement. No seal in this change.
