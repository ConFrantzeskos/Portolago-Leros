# What still points to the old place · 28 December

**Recheck the south gate approach and the north junction first.** The palm bed extends into the road. The parked Balilla straddles the kerb. At the shops, seven yard walls finish in the air and two flag sockets land in glazed openings. This is the street in `8f62383`, canon `6ded4ff4-0of6`. Check the shops again when the new street arrives.

All distances are in metres. **D** is the signed shortest horizontal distance to the boundary from `canon.outlines()`, positive outside, negative inside. The Mercato polygon includes the court but omits the projecting steps. The cinema includes its porch. The last column tests what should actually touch. Rounding to millimetres distinguishes computed positions. No such precision is claimed for the survey.

## Physical conflicts, largest first

|Code|Placed point on grid or drawing, as marked|D|Target and result|
|---|---|---:|---|
|town.py 1123, 1284–91, 1297–1307|Market street palm (2735.960, −3859.790), local (0.859, −17.034)|+2.007 Market|The centre is **0.219 inside** the current lower step edge and 0.212 inside town.MARKET_PLAN. The r=0.82 ring reaches about **0.601 onto the road**. The centre is 0.174 outside the upper walk, directly before the south gate at local x −2.17 to +1.95. Footprint overlap in plan is clear. The actual stone and soil heights need checking. See fronts.py 382–86, 401, 407, 419–23 and town.py 2157–58.|
|dress.py 175, 179, 181–83|Flag 28 (2807.628, −3863.573, 7.000)|−0.154 Querini|**0.497 within the nearest window jamb** along the terrace wall. The brief in the code says plain wall. Station 10.308 from the x=2817.9 end, window centre 10.311, width 1.00, local z 4.72–6.42, pole z 5.60. Socket falls at centre joinery. querini.py 984–97, j=3 of 5.|
|town.py 1118, 1181–83, 1100–09|Black Balilla (2845, −3852.8), 183.5°|+2.972 Querini|Only 0.156 on road side of north_block. With life.py 1086 axle and track, two wheels **0.434 and 0.424 inside** the kerb, other two 0.736 and 0.746 outside. Partial pavement parking possible. Plan test before slope adjustment.|
|querini.py 1106–19|North yards, x 2799.4, 2805.4, 2815.8, 2811.1, 2821.1, 2826.3, 2794.4, 2837.1|+0.421, +0.389, +0.382, +0.338, +0.350, +0.315, +0.266, +0.025 Querini|Allowing the full 0.22 thickness, **seven of eight partitions** still stop 0.406 to 0.257 before the back wall. Each reaches the common fence. Individual starts below.|
|dress.py 175, 178, 181–83|Flag 26 (2856.322, −3864.286, 7.000)|−0.135 Querini|**0.304 within a French door jamb** on east curve. Station c0 +8.391, door c0 +8.220, width 0.95, local z 3.85–6.40, pole z 5.60. Socket at the glazing. querini.py 831–32, 868–69, 428–30. Both flags use the specified 0.15 setback. The aperture tests use querini.py 379–89, 403–05, 486–89, kit.py 913–35 and life.py 1456–57.|
|querini.py 1126–27|North court gate (2836.8, −3890.40) to (2839.1, −3890.72)|+0.143, 0 Querini|Shop end still **0.143 short** after allowing its 0.26 thickness. Check for a deliberate break.|
|town.py 2015–23, 2210–12, 2220–27|Market palm and cycle support at their two grid marks|+2.007, +4.016 Market|Their ground cast omits market walk and steps. At the cycle, canon.pavement = 1.480 versus about 1.700 on the walk, before any ground lowering. At the palm, 1.398 versus about 1.35 on the lower step. fronts.py 61–68, 127–32, 419–23. Suspect buried cycle. Final height unknown without evaluated paving. The later dress.floor cast only adds hotel and shops.|
|town.py 1120, 1184–85, 1100–09|Cycle 1 (2744.874, −3857.263), local (10.084, −16.181), turn 14°, steer 40°|+4.016 Market|On the market walk 1.596 in from the lower step, only 0.273 before the actual south wall. **Likely wheel through column.** At zero grade a front tyre tube centre sample reaches (10.850, −15.884), height 0.467 above support, **0.049 inside** column centre (10.793, −15.717), r0.225. Tyre radius adds 0.0185. Even at longitudinal grades ±10%, tube centres enter 0.033–0.058. life.py 1117–22, 1183–1205, asbuilt.py 36–38, fronts.py 52–53, 110–12, 198–99, 622. This cycle follows MARKET_MOVE, unlike the palm.|
|arredi.py 1110, desk.py 267–78|Hotel rack (28.62, −3.75, 1.56) sheet, grid (2718.948, −3889.958, 2.747)|−3.536 Hotel|Face x matches. Loose hook array keeps full pitch while fitted rack shrinks. Centres on three upper rows are 0.004, 0.018 and **0.032 above the lower edge inside the openings**, 0.019–0.024 across from their left edges. Bottom row still 0.010 below its opening. Upper hooks miss the wood. hotel.py 1221–28.|
|arredi.py 1407–08|Cinema bills (−11.18, 29.765, 2.32) and (−4.70, 29.765, 2.55) sheet|−4.537, −5.102 Cinema|Backs **0.0156 in front** of foyer partition at y=29.75 after survey. Small apparent stand-off, no clips tested. arredi.py 700–03, cinema.py 85, 887–91.|

The 0.10 along-wall and 0.20 height limits apply to a measured attachment. A tyre through a pier, an opening instead of plaster or a missing closure warrants inspection in its own right. Check the evaluated bicycle and road level before moving anything. Only the car can be tied securely to one particular kerb revision. It stood 1.247 on the road side at `a80d737`, 1.246 at `ad6b1e9` and 0.156 at `2a1485f`. The code gives no instruction to put two wheels up. The market palm is fixed to the map, the cycle moves with the market and the shop roots snap to a wall before their recess is applied.

### Yard wall starts and other returns

`querini.py` 1118–19 in descending order of actual gap. Use the side of the wall given by `kit.py` 47–57, 670–80. D uses the mapped row and the last column uses the full wall against the builder's row polygon.

| Start on grid | D | Gap after thickness |
|---|---:|---:|
|2799.4, −3885.0|+0.421|0.406|
|2805.4, −3884.0|+0.389|0.386|
|2815.8, −3883.2|+0.382|0.372|
|2821.1, −3883.2|+0.350|0.326|
|2811.1, −3883.5|+0.338|0.326|
|2826.3, −3883.5|+0.315|0.270|
|2794.4, −3886.2|+0.266|0.257|
|2837.1, −3885.7|+0.025|0|

The low front run from (2786.35, −3904.0) to (2797, −3902.4) at line 1168 has D +0.079, +0.367 and gaps 0.051, 0.367. Its ends may be free. The south gate from (2836.25, −3901.49) to (2832.5, −3900.4) at 1137 has D +0.005, +0.050 and gaps 0.005, 0. The lamp root at (2832.45, −3900.73) at 1151–52 is 0.007 out.

## Changes of frame and deliberately free placements

Compare the same sheet points at `cd71560` and here. At (10.15, 4.94) the hotel moved 1.496 in plan, at (35.92, 6.40) only 0.311. The front of the cinema drum moved 1.167, the back at (−15.98, −4.89) moved 1.675. Both bases dropped 0.450. The market centre moved (−1.4265, −0.3631) relative to MARKET_WAS. At easting 2815 the north shop front moved 2.643 south and the south front 0.265 north. Relative to `ad6b1e9` those changes are 0.621 south and 2.283 north. A uniform correction would move some of the right points off their seats.

|Site|Before canon at cd71560, E N turn level|Now at 8f62383|Net changes E N turn level|
|---|---|---|---|
|Hotel|2748 −3896 191.80° 1.75|2748.51 −3897.29 189.94° 1.30|+.51 −1.29 −1.86° −.45|
|Cinema|2748 −3896 191.80° 1.90|2747.20 −3896.66 195.87° 1.45|−.80 −.66 +4.07° −.45|
|Market|2733.4265 −3842.8369 10.540009° 2.1163|2732 −3843.2 10.54° 1.93|−1.4265 −.3631 effectively 0° −.1863|
|Querini|2815 −3895 0° 1.80|2815 −3895 0° 1.40|0 0 0° −.40|


The market figures compare building levels. The older island file carries a separate 4.4163 level. See the earlier hotel and cinema line 80, moves.py 26–29 and querini.py 37, 64–90. Current placements are in canon/places.toml 31–42, 99–110, 306–17, 484–94 and survey.py 33–78.

|Code|Coordinates|D|Reading|
|---|---|---:|---|
|town.py 1387, 1441–46, moves.py 27–41|Market LIGHTS (−21.1, −9.6, 3.7), (−15, −11.8, 3.7), (−18, −5.1, 13.4) on camera sheet|−3.016, −1.655, −5.581 Market|Actual grids (2714.629, −3858.543, 5.314), (2721.106, −3858.852, 5.314), (2716.269, −3853.330, 15.014). PLACES.market at 17.1° instead of the 10.54° building frame changes positions by (+1.617, −2.045), (+1.695, −1.307), (+1.032, −1.824), all −0.316 vertically. Horizontal differences **2.607, 2.140, 2.096**. The source says building sheet, yet uses the older camera sheet. All inside the coarse footprint. The high light is 2.451 across and 4.483 along the actual tower from SW, a plausible position. No specified socket or evidence that all three should move.|
|town.py 1126–27, 1139–48, 1158–71, 1177–80|LAMP_1935 (2743.3, −3942.0) selects index 35, (2741.705, −3940.118, 0.800)|+22.704 Cinema|**2.467 from the hint** after selecting the nearest pier at 4.50 pitch. Intended quay offset 0.42, actual 0.41998. No façade fixing. Others use pier spacing, sightline avoidance or net.spots(). town.py 61, 802–16, 883–89, 1037, life.py 1353.|
|dress.py 283, 297–99|Hotel tubs sheet (11.9, 5.75), (28.9, 5.75), (36.9, 7.2), (43.5, 7.2)|+0.944, +0.944, +0.758, +0.758 Hotel|Described as at pier feet. Along and out from nearest end pier centres are (+1.606,+0.947) and (−1.545,+0.947). Along and out from tower corners are (+0.929,+0.758), (−0.872,+0.758). First two stand well between piers even allowing for half-width 0.47 on sheet. Last two stand by the broad tower sides. With 0.315 rim half-width they all clear the face. hotel.py 66–77, 756, 932–36, dress.py 64–71.|
|arredi.py 1112, 1115–17|Hotel dining pendants sheet x 25, 19.9, 14.9 each y −1.95, −5.20, z4.46|−5.312, −2.175 per pair Hotel|Each described as above the tables. Nearest table centre before the ±0.05 jog is 1.051, 1.122, 1.013 in the front row and 1.085, 1.154, 1.134 in the back. Between tables. Ceiling level follows correctly. hotel.py 1102, 1359, 1378–87.|
|town.py 1450–54|Cinema beam (−7.59, 29.25, 8.55) to (−7.94, 7.70, 4.02) sheet|−7.809, −7.600 Cinema|Beam starts 0.192 into the auditorium and 0.067 below the port centre with correct x. Aim lies on screen face but **0.115 above its corrected midpoint** due to the vertical remap. cinema.py 85–91, 887–91, 991–95, 1172–74.|
|dress.py 239–50|Café guide points (2842.79, −3927.06), (2844.15, −3924.96), (2845.27, −3922.73), (2846.12, −3920.38), (2847, −3918.09), (2849.88, −3904.97)|+0.023, +0.018, 0, 0, 0, 0 Querini|The connecting path reaches +0.299 near (2846.891, −3918.374), and −0.034 on the bend. It bridges the step between the sea end x2846.65 and corner x2847.0. Clear lanes from corner at 3.16, 9.95, 11.45 versus door leaf centres 3.16, 10.034, 11.365 give 0, −0.084, +0.085 along front, within 0.45 half-width. querini.py 64, 80–81, 321–23, 453–63, 743, 759–61.|

## Other placements and clearances

|Code|Point or series|D|Reading|
|---|---|---:|---|
|town.py 1120–21, 1184–85|Cycles 2–4 at (2795, −3892.3), (2819, −3889.3), (2720, −3900.1)|+1.942, +1.175 Querini, +2.047 Hotel|On walking side of kerb by 1.046, 1.788 and 0.953. Smallest of the two ground samples for each is 1.044, 1.761, 0.405 inside.|
|town.py 1123, 1273–91|Palms 1–3 (2702.4, −3908.1), (2879.8, −3841.3), (2791.5, −3905.65)|+6.744 Hotel, +28.504 and +5.205 Querini|Square ring, junction and south court, all away from these four footprints. Market court pair come from the old trunks. Frond test uses PLACES.market centre, 0.045 off the true court centre used at 1755–71. See 1202–18.|
|town.py 1117–18, 1181–83|Cars 1–8 in source order|+24.130, +7.070 Cinema, +9.225, +8.485, +8.670 Querini, +7.120 Hotel, +11.074 Querini, +6.357 Market|Smallest wheel clearance to these blocks' kerbs 2.979. Car 9 above.|
|town.py 1186–96|Hedge from (2768.2, −3824.4) via (2771.9, −3823.3), (2776.3, −3822.75) to (2789, −3820), bush (2766.8, −3824.9), tree (2766.1, −3847.4)|+25.741, +29.538, +33.743, +46.491, +24.269, +19.308 Market|Garden across street. Tree 19.712 from nearer end of east gate. Its local y −10.367 is 8.957 beyond that gate's y range −1.41 to 1.70. “Opposite” only broadly, no contact claim. fronts.py 110–13.|
|town.py 649–55, 727–47|Gate hinge stiles after correction, local. North (±2.058, 14.579), south (+1.888 / −2.058, −15.119), east (14.643, 1.529) and (15.183, −1.419), west (−14.643, 1.025 / −1.529)|North −0.326 / −0.471, south +0.187 / +0.069, east −0.328 / +0.200, west −8.257 both Market|Applied asbuilt.py 32, 60–61, 98, 108–14, 191–97, 249–58 then fronts.py 275–87, 601–02, 635. asbuilt.SOUTH is reassigned to 0.40 at line 98 so the west shift affects positive y. Actual iron to leaf seating needs the imported leaves. West gate is within the wing footprint.|
|dress.py 149–54|Market mast (−20.373, −3.439, 17.70) local, grid (2712.600, −3850.307, 19.630)|−2.527 Market|Matches asbuilt.MAST exactly, cloth top lowered 1.05 deliberately. asbuilt.py 52, 69–71, 366–78.|
|dress.py 114–29, 159|Hotel staff (42.95, 6.46, 5.75) sheet, grid (2706.935, −3901.953, 6.292)|+0.057 Hotel|Seated in balcony return kerb x42.885–43.045, z5.55–5.80 on sheet. hotel.py 933, 975–81.|
|dress.py 162–66|Cinema pair at ±0.37 radians and R8.04, z4.85, grid (2760.095, −3923.253), (2765.382, −3921.750), z6.172|−0.965 Cinema both|Correct drum radius and clear of the lower canopy. Footprint includes projecting porch. cinema.py 75, 154–55, 393–400.|
|dress.py 282–96|Hotel tables from x13.6 to 27.1 at 2.7 intervals, nominal grid (2734.345, −3897.429) to (2722.077, −3899.561)|+1.891, +1.764, +1.819, +1.978, +2.013, +1.874 Hotel|1.21–1.28 between adjacent nominals and their intervening parasol along the corrected frontage, approximately. Tables may shift up to 0.30 or be omitted per 213–34.|
|dress.py 37–56, 294–96|Parasols grid (2733.158, −3897.829), (2728.366, −3898.643), (2723.365, −3899.589)|+2.081, +2.055, +2.124 Hotel|Bases on walk by 0.919, 0.945, 0.876. r1.20 shades project about 0.28, 0.26, 0.32 over the inferred walk edge high up.|
|town.py 1384–85, 1441–46|Cinema then hotel room lights, coordinates and order in script output|Cinema −5.965, −4.699, −3.332, −2.075, −2.254. Hotel −3.788, −5.454, −3.301, −3.599, −1.660, −1.660, −2.945, −4.276|All interior in plan. No fixture attachment claimed.|
|arredi.py 1094–1102, 1106–09, 1111, 1118–24|Hotel desk lamp, register, bell, inkstand, blotter on z1.321, console pair at (40.62 / 41.42, −1.33, 6.381) sheet|Desk −4.211, −5.090, −4.670, −5.602, −4.619. Console −2.473, −1.763|Desk origins 0.173–0.286 inside slab, console centred in depth. Both groups within 0.002 of their support heights. Closest remaining loose piece to footprint boundary is the floor lamp at (42.05, 5.62, 5.55), D −0.739. hotel.py 725, 1213–18, 1270, 1348–50.|
|arredi.py 1401–14|Cinema runner (−7.94, 33.57), posters in cases (−4.341 / −11.539, 36.552) on sheet|−6.474 runner, −2.078 posters|Runner comes to 0.024 before mat. Posters 0.0005 on sheet forward of backing, sufficient space within trim. Closest remaining floor items are lights (−13.22 / −2.66, 31.88) with D −2.608 / −2.609. cinema.py 427–30, 480–86, 885, 1277.|
|dress.py 177–83|Shop staff IDs 21–25, 27, 29–30 in order|−0.053, +0.005, +0.032, 0, 0, 0, 0, 0 Querini|All seeds snapped by ≤0.006 to querini.OUTLINE, including 26 and 28 above. Seed 21 is 9.607 back from sea end in recessed relief, deliberate setback 0.08. querini.py 255–71, 603–06.|
|dress.py 250–64|Café table row starts 0.90 / 0.50 from guide start, offsets 2.45 / 1.20|First nominal centres +2.449 / +1.210 Querini|Even with full ±0.36 variation, sampled centres stay at least 2.056 / 0.806 outside shops, 0.522 / 1.745 inside kerb. Acceptance, chair reach and omissions depend on geometry.|
|dress.py 78–87, 181–85, 239–40, 268–79, town.py 2049, 2157|Shop roots, table guide, footprint masks|Current grid minus drawn_on = (0,0)|Fixed to drawing grid. A later shift or rotation would leave these behind. Morning stock follows object matrix. Actual awnings in querini.py 639, 853–54 use the building paths. No separate hand-set awning anchor in the three assigned files.|

## What the existing views will include

**Check the coffee machine.** The note at `querini.py` 127–28 names the machine and the door. The saved eye (2832.95, −3885.95) and aim (2831.46, −3886.65) are 1.207 and 2.242 inside the row. At the measured room depth of 3.83 the boiler axis is at (2832.555, −3887.319). Read through the existing 28 mm lens, its axis runs 46.27° to 50.89° left of centre over z 0.998–1.858. The door centre is 47.83° left. Half the field is 32.74°. Both centres therefore fall outside the stated view. Check the final instance and the override list before calling a frame lost. See `querini.py` 392–401, `shops.py` 946, 968–87, 1086–95 and `shoot.py` 96, 103–14.

All distances in metres on the town plan. “Inside” measures from the nearest outline edge. An aim can be behind the subject or in open air. A point inside an arcade or over a roof does not establish a collision. I found no low eye entering another of the four footprints. There are conflicts in the saved figure paths.

## Points to check, then close clearances

| Source | Eye or aim on grid | Reading |
|---|---|---|
| lago.py 133–136, alive/probes.py 30, 34, 37–39 | Cement “where the ring … will stand” at 2742, −3862 | Panorama 6.24 outside Mercato, 21.29 from centre. Listed eye 2745, −3870 is 14.74 outside, aim 2738, −3893 is 1.84 inside hotel. This is a separate pre-town insert with local close-up, farm.py 50 and alive/make.py 41–42, alive/close.py 29–30. The overhead that follows aims 8.53 to 8.47 from ring centre, 6.52 to 6.58 inside footprint |
| hotel.py 97–98,100–101 and moves.py 241–245 | 2691.80, −3869.16 (west), 2705.43, −3922.61 (tower), 2715.44, −3914.25 (balcony), 2718.24, −3908.18 (eye) | Old eyes used for tree clearance, replaced 26.26, 14.15, 12.38, 0.64 away in plan. New eyes stand 11.73, 20.47, 13.64, 8.82 outside hotel. Aims 2.09, 2.15, 0.96 inside and 0.10 outside. Deliberate replacements at 202–203, 255–261 occur after town.py 2128–2142, 2203–2212, 2230. No obstruction proved |
| moves.py 94, farm.py 51, film/site/pictures.py 78 | Clock at 4 s, aim 2714.46, −3852.84, z 17.41 | 3.89 inside market. Eye–aim segment reaches nominal west plaster 0.68 along and 0.85 below dial centre, within 1.335 radius. Tower coordinates at asbuilt.py 50–52, 59, 97, 716–724. A framing check only |
| moves.py 245, hotel.py 67,76,78,764 | Porthole aim 2719.14, −3898.27, z 8.20 | Nearest corrected centre 2718.57, −3898.27, z 7.60. Aim 0.57 away in plan, 0.82 in space. May be intentional |
| lago.py 202, hotel.py 111 | 2708.50, −3846 at z 17.50 and 2729.29, −3860.06 at z 11.56 | 0.72 and 1.03 outside market respectively |
| moves.py 108, lago.py 180 | Market view from 2709.18, −3871.10 | 1.16 outside hotel, looks away from it |
| querini.py 112, 134–135, lago.py 146,149, moves.py 85 | Canopy still, street and canopy walks, lago-10, lago-11, film-12 | Eyes clear shops by 3.81, 2.57, 1.46, 2.92, 1.46, 2.92. Lago-11 aim 2806, −3897 is 2.97 short of row. Lago-10 last two aims 0.83 and 0.59 inside north row |
| unbuilt.py 1428–1429,1445, townhall.py 73, cinema.py 117, moves.py 219 | Balilla arches, façade, walk, town hall post, cinema exits, market SE | 2.05, 3.64, 2.16 outside shops, 3.57 outside hotel, 4.21 and 4.93 outside shops respectively |
| moves.py 207,224, lago.py 254 | Market and Balilla air views, map-1 | Over shops by 0.37, 1.57, 1.44 in plan at z 30.61, 25.50, 330. Film-06 at moves.py 79 looks across hotel at z ≥19.15 |
| moves.py 45,76,111, lago.py 124,143 | Title toward 2735, −3900 and square toward 2735, −3893 | Title aim 4.54 outside hotel. Square aim 2.36 inside. Neither names a wall |
| raid.py 35–46,173–189,216–229,338–339, raidplan.py 20,41–96,118–128, lago.py 193 | Quay eye 2805.46, −3950.65, looking to bay | 16.33 outside shops. All seven moves clear. Ship centres at least 774 away, aircraft tracks at least 385 |

## Figures held back from the film, deepest first

`lago.py` 232–244 retains these in CAST but removes people and drivers from the live list. `plates.py` 30, 56–75 takes one step each second at 1.30 m/s. Querini's north shop front is N_SHOP, distinct from the outer canopy edge N_EDGE (`querini.py` 67–68, 84, 796–807). A glazing recess of 0.26 m at openings makes small intrusions inconclusive. The outline cannot settle the intent of a stationary mark.

| Source and figure | Grid mark | Against outline |
|---|---|---|
| lago.py 147 worker | 2809, −3886.60 | 1.86 inside north row, held throughout |
| 147 wife_blue | 2799.40, −3888.20 to 2814.40, −3887.40 | 1.40 to 0.74 inside. Full 15.02 m inside |
| 151 girl | 2717.59, −3873.95 | 0.79 inside hotel at start. Market sheet −22.8, −25.2 |
| 147 officer_dark | 2800, −3889 | 0.52 inside north row. 7.29 m of route inside |
| 147 she | 2811.50, −3888 | End mark 0.28 inside north row. Plate reaches 0.21 inside at 13 s |
| 180 she | near 2712.37, −3861.99 | Cuts 0.54 m across SW market corner, deepest 0.17 inside. Both ends and whole seconds clear. Approximate foot, check plinth before calling this a wall |
| 147 sailor_navy | 2806.50, −3888.60 | 0.11 inside north row at start, out after 0.58 m |
| 151 wife_white | 2718.15, −3873.05 | 0.08 inside hotel at start. Market sheet −22, −24.5 |

The retained bicycle walks at `lago.py` 137 and 78, 175 stay 8.71 from market and 14.94 from cinema. The driver at 82 stays 8.11 from shops. Active paths at 127, 131, 144, 169, 208 stay clear. Nearest is the car at 2752, −3931, 9.49 from cinema.

All 16 retained south-gate routes pass the opening but also cross the palm bed, approaching its centre to 0.073–0.673. The bare soil radius is 0.70. The closest are wife_blue and man_grey at 0.073 and 0.090. The gate itself is clear. These are stored routes only.

## Repeating the check

Run the linked scripts from the repository root at the revision above with `python3.12 -B`. Their reads of selected source lines and historical revisions are specific to this snapshot. [Props](codex-methods/props16.py), [old and new positions](codex-methods/shifts16.py) and [saved views](codex-methods/views16.py) print the intermediate values.

For hotel and cinema apply survey.true before canon.on_grid and add level, matching town.py 66–69, 2036–46, survey.py 47–73, 108–35, canon.py 138–55, 287–92. arredi.Room moves the origin and keeps object size. For market hardware apply the local corrections above. Compare with streets.measured() 53–68 for kerbs and with the builder for near features because footprints omit apertures and simplify walls. Distances rounded to millimetres to expose numerical differences only. Actual contact with terrain, furniture envelopes, or imported leaf geometry remains unverified.

The views check reads numerical lists without importing scene builders. It checks 305 VIEWS in 17 modules, 322 including supplemental stills, and 193 distinct moves including maps and raid. It compares key points and plan segments to `canon.outlines()` (canon.py 287–292). Longer eye paths also use 24 subdivisions per second of the existing position interpolant (reel.py 34–45). It does not test mesh visibility. No camera creation, fitting or rendering.

- Module views and SHOTS follow survey.py 47–79 and town.py 66–69, 2128–2130. Extra shots follow moves.py 271–289. Later duplicates at moves.py 119–122 replace cinema.py 132–135 and hotel.py 121–124 for playback. Farm.py 242–246, 316–317, 392 consumes the stored coordinates. Hotel portal aim is on the foot (hotel.py 99). Cinema portal and postcard aims are 1.09 and 0.14 inside the step outline (cinema.py 111,113). Indoor and portico shots can cross their own outline.
- Market cameras at moves.py 29–41 use a 17.1° sheet attached to the centre, with translation −0.0265, +0.0369, −0.3163 from the 10.54° building frame. The three converted stills at 217–219 round-trip within 0.001 m. The hero and stock share this sheet (town.py 2279, mercato.py 405–426,455). Lago.py 104, 156–159, 186–188, 204–206, 216–218, 236–239 carries the ring marks. All 16 complete path crossings of the south wall fall at x 0.07 to 1.11 within −2.17 to 1.95 (asbuilt.py 36–38, fronts.py 407). The market outline fills court and passage.
- Querini views subtract drawn_on before placement (querini.py 38, 106–138, canon/places.toml 480–494). Grid paths in lago.py and moves.py remain fixed. Querini hero at 2832.95, −3885.95 stands 1.21 inside the intended shop. bakeoff/stage.py 28–32 uses isolated test objects. film/site/review/films/board/day.py 9–39, 52–79 has its own isolated sheets. Neither supplies the town list.
