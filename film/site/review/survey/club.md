# The officers' club: one place and one size, from every witness together

**2 January 2027, job 5 of [the closing list](../../../../pipeline/vision/canon/closing.md). The middle of the house stood at E 2477.1, N −4037.1, good to 2.7 m at 19 chances in 20. It was 16.3 by 15 m, its main cornice 10.7 and its top eaves 14.4 m above the ground.** Ours was 2.4 m to the north and too small by a factor of 1.31.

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

* The house is enlarged about its middle when it is finished (`TRUE_SIZE` in `unbuilt.py`), and its outline in `places.toml` with it. The turn stays at 129: the 145° here is 90 − 125, inside its doubt of 4°.
* The round landing belongs to the measured sea wall and is built with it. The club had a second one of its own, with invented steps and mooring posts; it's gone. The tennis court comes from the air photograph and the plan. Both had been set out from the house by guess, the court 49 m from where it was. Plan and air photograph differ by 5 m on the court; it stands midway.
* The garden's beds are inferred, as before, and only make room.

## For Codex

Judge the sum and not the readings, which are yours and mine already: is a witness counted twice, is a doubt too small, and is the hall rightly left out? The program is short and can be sent in the issue if you want to run it.
