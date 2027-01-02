# The officers' club: one place and one size, from every witness together

**2 January 2027, job 5 of [the closing list](../../../../pipeline/vision/canon/closing.md). The middle of the house stood at E 2477.1, N −4037.1, good to 3 m at 19 chances in 20. It was 16.3 by 15 m, its main cornice 10.7 and its top eaves 14.4 m above the ground.** Ours was 2.4 m to the north and too small by a factor of 1.31.

The house was bombed in 1943 and cleared away. Each of these knows something about it, and none knows it all.

| Witness | What it gives | Doubt taken |
|---|---|---|
| Plan of the naval base, after 1935 | three readings, mean E 2477.3, N −4037.0; sides 16.1 and 15.9 m; long axis at 145° | 1.6 m, 2 m, 4° |
| Town plan of 16 September 1933 | Antigravity: E 2480.4, N −4032.0 | 3.2 m |
| Air photograph, August 1943 | two readers: E 2476.7, N −4038.5 and E 2474.2, N −4037.4; 15 by 13 m | 2 m, 2.5 m |
| Colour slide, 1944 (O0410) | seaward end of the ruin at pixel 829; cornice 10.9 and top 14.7 m above the yard of the barracks | 6 px, 0.5 and 0.6 m |
| Cart photograph, 1944 (I0029) | the ruin runs past the edge of the print; cornice 11.3, top at least 14.1 m | 8 px, 0.8 m |
| Elevation at 1:100 (O0353) | proportions: body 875, cornice 573, top eaves 773 px of the page of 3000 | the scale is solved for |
| Usual sizes on that elevation | [Codex](readings-02/dates-scale.md): steps, tread, rail and door give 55 to 66 px to the metre | 3.5 px |

**Leave one out.** Without any one of them the middle moves by 0.9 m at most and the top eaves by 0.4 m.

| Left out | E | N | Long side | Short side | Top eaves |
|---|---:|---:|---:|---:|---:|
| nothing | 2477.1 | −4037.1 | 16.3 | 15.0 | 14.4 |
| end of the ruin on the slide | 2477.2 | −4037.1 | 16.3 | 14.9 | 14.4 |
| heights on the slide | 2477.2 | −4037.2 | 15.9 | 15.0 | 14.0 |
| edge on the cart photograph | 2477.2 | −4036.8 | 16.3 | 14.8 | 14.4 |
| heights on the cart photograph | 2477.1 | −4037.1 | 16.2 | 15.0 | 14.3 |
| usual sizes | 2477.1 | −4037.0 | 16.6 | 14.9 | 14.7 |
| plan of the base | 2476.8 | −4037.2 | 16.3 | 13.6 | 14.4 |
| plan of 1933 | 2476.5 | −4037.4 | 16.3 | 14.8 | 14.4 |
| air photograph | 2477.9 | −4036.6 | 16.4 | 16.3 | 14.5 |

The plan of 1933 has the house 6 m from here, twice its own doubt. That isn't enough to call it wrong, so `allowed` stays at 4 m.

**The size checks itself.** The scale comes out at 53.6 pixels to the metre. Steps are then 0.19 m high and 0.35 deep, the rail of the lower porch 1.02 m, the balcony door 2.40 m below its fanlight: a generous villa.

**Seen on the air photograph.** Drawn on the mosaic of 1943 (O0633) with its own camera, the outline covers the white block to within a pixel, some 2 m. The mosaic is one of the witnesses, so this is a check of the sum and not a new one. The axis of the house passes 2 m from the middle of the round landing. From the old place it passed 0.4 m away, so the landing doesn't decide between them.

**The hall was not built.** The elevation has a low hall with five arches behind the house. The plan of the base has garden there, and so has the plan of 1933. The air photograph of August 1943 shows dark garden at the very place, before any bomb had fallen on the house. The heap of rubble on the slide is then the house's own north end. It leaves the town; its code stays.

**The road was elsewhere.** Today's road (OSM way 619555362), which the town had taken over, runs straight through the house, the garden and the tennis court's corner. Plan and air photograph both have the road on the quay, between the garden's wall and the water, about 12 m wide and bending at the round landing. Codex read it blind, before opening this page: its middle line lies 1.3 m from ours on the plan and 1.8 m on the air photograph. Codex also saw what we hadn't: our garden lay across the road by 108 m². Its front now follows the back of the footpath, 4.2 m before the house, and the builder prints a warning when any plot lies in a road.

## What changes in the town

* The house is enlarged about its middle when it is finished (`TRUE_SIZE` in `unbuilt.py`), and its outline in `places.toml` with it. The turn stays at 129. The 145° here is a bearing from north, which makes 125 in the town's way of counting, inside its doubt of 4°.
* The round landing belongs to the measured sea wall and is built with it. The club had a second one of its own, with invented steps and mooring posts; it's gone. The tennis court comes from the air photograph and the plan. Both had been set out from the house by guess, the court 49 m from where it was. Plan and air photograph differ by 5 m on the court; it stands midway.
* The garden's beds are inferred, as before, and only make room.

## Codex's judgement, and the harder test

[Codex](readings-02/landing.md) lets house and court stay with the working margin of 4 m, agrees that the five arches stay out until a dated view shows them, and asked four things. Here are the answers.

**Leave out whole photographs, not single readings.** One exposure gives both an edge and a height, and both fail together. Done again, with the weight of the usual sizes cut to less than half (60 ± 8 pixels to the metre) and only the two readings of the base plan that are written down in `canon/` (mean E 2476.65, N −4036.15; the third reading of the first sum can no longer be traced and is out):

| Left out | E | N | Long side | Short side | Top eaves | 19 in 20 |
|---|---:|---:|---:|---:|---:|---:|
| nothing | 2476.9 | −4037.0 | 16.5 | 15.0 | 14.6 | 3.0 |
| the slide of 1944, whole | 2476.9 | −4037.0 | 16.5 | 15.0 | 14.5 | 3.2 |
| the cart photograph, whole | 2477.0 | −4036.7 | 16.4 | 14.8 | 14.5 | 3.2 |
| both views of 1944 | 2476.8 | −4036.2 | 15.3 | 14.8 | 13.5 | 3.2 |
| the sizes on the drawing | 2476.9 | −4036.9 | 16.6 | 15.0 | 14.7 | 3.0 |
| plan of the base | 2476.8 | −4037.2 | 16.5 | 13.6 | 14.6 | 4.2 |
| plan of 1933 | 2476.1 | −4037.4 | 16.5 | 14.9 | 14.6 | 3.3 |
| air photograph | 2477.8 | −4036.4 | 16.6 | 16.4 | 14.7 | 3.8 |

The middle never moves by more than 1.1 m, and the built house is 0.2 m from the new answer. It stays where it is. Its margin is 3 m, not 2.7. Without both views of 1944 the house comes out 1.1 m lower: the height hangs on them, and on the barracks that both are measured against.

**The direction.** 145° is a bearing, clockwise from north. Counted as the town counts, anticlockwise from east, that is 125°. The house stands at 129°, and Codex's four marks on the plan give about 129.8°.

**Built and solved.** The house is built 16.3 by 14.8 m and solved at 16.5 by 15.0. The difference is a tenth of the doubt.

**The landing.** House and round head leave 10.3 m between them. The road runs over the landward part of the head, as on both sources, and the garden ends at its footpath. How kerb, paving and levels meet there has to be seen in town 36.
