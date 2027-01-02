# Hotel and cinema · check the join before moving the doors

**Hold both.** The walls cross near the back, then separate at the square. The two walk heights agree to 2 mm. Moving one building by a fixed distance would worsen one end. Check the party wall and the end of the portico together, then the two stone frames and the circulation inside.

Checked against `15abfc9` with [the construction tests](codex-methods/join_28.py) in a fresh standalone Blender Python. [Module inventory](codex-methods/module_names_28.py) uses plain Python. No scenes saved, no images. Wall and slab tests are at construction, before bevels, finishing and trim. Sheet coordinates locate a part in its file. Distances below are metres after survey unless labelled sheet. These are internal contradictions. They cannot settle a historical position.

## The party wall

[Hotel](../../../../pipeline/vision/hotel.py#L668) 67, 671, 749–782 and [cinema](../../../../pipeline/vision/cinema.py#L1243) 74, 83–84, 663–692, 1243–1256 each construct a full end. Apply [the two corrections](../../../../pipeline/vision/survey.py#L47) once each, then the rotations and origins in [places](../../../../pipeline/vision/canon/places.toml#L99). Express both in corrected hotel axes. At upper room height the hotel face is x 1.500 from y −15.862 to −4.203. Cinema outer x 0.10 on the original sheet gives the following.

| Cinema sheet y | Hotel x | Hotel y | At the wall |
|---:|---:|---:|---|
| −4.89 | 1.569 | −13.575 | 0.069 inside |
| −0.40 | 1.696 | −8.522 | 0.196 inside |
| 0 | 1.663 | −8.195 | 0.163 inside |
| 4.80 | 1.259 | −4.298 | 0.241 clear |

- The cinema arcade at y 4.944 falls 0.022 to 0.436 beyond the hotel face. Across the actual last opening (hotel 759) the separation in plan goes from 0.061 through 0.224 to 0.387, before trim and the walk inset. Hotel walk and cinema tile come to 1.485 and 1.483. Check the wedge between them.
- [The 1994 control](../../../../pipeline/vision/canon/places.toml#L324) in the register comes back to (1.256, −9.631), 0.244 clear of the wall, 0.555 from the named end. It moved with the cinema. Revisit the original drawing before treating that point as independent.
- The hotel bedroom partition (1488) extends through the party face by another 0.434 at sheet y −2.60. The reading room cornice also starts outside at x 0.60 (1476).

## Hotel

1. **Both portal frames overlap themselves.** [Lines 877–915](../../../../pipeline/vision/hotel.py#L877) leave 5.83/2 − 3.80/2 − 0.79 − 0.002 = 0.223 of sheet width. The random split takes 0.30–0.56. It passes the inner edge every time a course splits. Intersecting the actual polygons within each course gives 26 overlapping pairs at the sea door and 27 at the west. Largest footprints 0.10675 and 0.10870 m², summed common volumes 0.511 and 0.552 m³ before survey. Make the division conditional on room for both stones and their joint. The opening between inner edges comes to 3.603 and 3.599 against 3.30 in the comment and 3.43 on the cited plan. No reconciliation for the 3.80 input. Compare like edges before choosing a width.
2. **Stairs and circular holes change shape.** [UP](../../../../pipeline/vision/survey.py#L35) changes the 28 equal lobby rises from 0.174 on the sheet (1147–1170) to 0.119 for 13–19 and 0.209 for 27–28, over [the project limit](../../../../pipeline/vision/standards/buildings.md#L42) of 0.19. The kitchen circle (1108–1114) becomes 0.884 wide and 0.686 high. The tower circle (939, 956) becomes 0.720 by 0.829. Set out equal rises and round apertures in the measured space, then take them back to the drawing.
3. **Doors through linings only.** The salone shutters at 1274–1284 face uncut tower walls at 931–941. Probe sheet (36.12, 0.62, 6.50) and (38.98, −1.79, 6.50). The billiards wall at 1430 runs inside the courtyard wall from 782. At (31, −14, 2) both are solid. At (31, −11, 2) the inner hole still meets the outer wall. The restaurant service shutter near x 25 (1371–1373) faces the omitted lower opening at 769–772. The upper rear window centred near x 29.10 meets the lobby lining at 1200, carried to 8.90 past its own 4.46 ceiling. Check room partitions at x 3, 14 and 25.2 too (1491–1492).
4. **Roof.** The entire 0.94 × 0.94 skylight opening at 1002–1004 sits over the uncut tower slab at 1139. The kitchen roof at 1092, 1116 stops 0.094 short of the wing at x 25 and 0.114 short of the north block at x 29 before trim. Check at y −7.55 and −17.95. The low kitchen is also outside the registered upper outline. Use the appropriate footprint for a ground test.

## Cinema

1. **Balcony access.** [Lines 887–891, 932, 984 and 1081–1085](../../../../pipeline/vision/cinema.py#L887) give the landing at 4.40 on the sheet, both openings and the last balcony row at 5.12. The uncovered rise after RISE is 0.614. The projection slab begins within the opening and leaves 1.703 above its sill. I found no intervening stair. The two lower doors under the stairs at 969–975 face the solid band from 939–954 at y 31.05, z 1.60, 5.62 either side of the axis. These internal levels are explicitly inferred.
2. **Five street exits.** [Lines 592–602](../../../../pipeline/vision/cinema.py#L592) use four ribs of 0.40 and five equal openings. Lines 1023–1031 divide by five again for the lining, with width 2.16. Absolute edge differences after correction, in order, are 0.170/0.138, 0.093/0.061, 0.016/0.016, 0.061/0.093, 0.138/0.170. The two extreme linings obstruct 0.138 each. The portico side also changes from 1.66 to 1.62 on the sheet. Use one opening list.
3. **Stage and balcony.** Lines 1248–1256 cut both circular lights through both skins. The solid night lining at 1169–1170 covers all 48 vertices of each opening behind the glass. Blackout might be intentional. Record it or cut through. The first balcony tread and curved front slab (1083–1085, 1092–1093) both have lino at 3.72 over the centre strip y 21.40–21.45. Test their final separation after the kit runs.

## Controls and limits

The hotel tower gives 8.06 × 8.05, crest 13.29 and sea setback 1.56. The cinema drum gives 15.20 across. The 14.61 back ruler agrees with the slanted length 14.612. Its portal head 9.50 and cap 9.71 are separate. The inverse depth helper is valid for the straight wall. At a requested 40.09 it gives 40.09 on the street side and 41.116 beside the hotel, where the back is slanted. Do not reuse it there without the transverse coordinate. I found no obsolete whole table. The local changes of scale above matter.

[Survey cut](../../../../pipeline/vision/survey.py#L87) splits crossed faces, retaining both sides. Cinema’s negative bottoms end at the wall domain (1244–1256 and [kit 670–680](../../../../pipeline/vision/kit.py#L670)). The pale field and wall core meet at depth −0.075. No unbounded removal demonstrated. The surveyed tables have grouped evidence but no individual point identifications for the 30.92–36.91 taper, 0.65 sideways correction or the individual height knots. Record those before using the figures as independent support.

## Repeated module names

Two passes, syntax tree and module bytecode, agree on 34 names in 15 of 148 Python files including nested directories. This counts module control flow, imports, assignments and loop targets. No local variables, comprehension targets, implicit docstrings or modifications to object attributes. Only the first row is an accidental collision in this revision. No repeats in the three requested files. Line numbers precede the later skins patch.

| Module | Names and lines | Why |
|---|---|---|
| asbuilt | SOUTH 61/98 | Accidental. Clock overwrites wing junction. Builder reports fix pending. |
| church, townhall | COURSES 56/57, OPEN 699/700 | Intentional list growth. |
| hospital, regina, regina34 | VIEWS 56/72, 46/61, 40/52 | Add site to existing entries. |
| town | PIER 830/831 | Extend the first line from the register. |
| develop | njit 12/14, sample 51/63 | Import fallback and mutually exclusive implementations. |
| maiolica | x 422/423 | Clip then convert colour. |
| palazzine | _ three times at 416 | Discarded tuple members. |
| skins | module 108/109 | Resolve module name to module. |
| proof | town and out 241/246, times 241/245 | Alternative argument paths, exit at 244. |
| adjust, alive/live | k 105/115 and r 107/111/118, f 108/158 | Successive loops. |
| stone/weave | N 13/56, i 25/67, j 26/68, ys and xs 27/69, pick 30/31/47, pool 49/54, t 50/52 | Round to stride, source and destination grids, filter and clean tiles, build palette and correct shade. |
| stone/weave | r 53/78/81, x and y 73/78/79, new 73/79, k 77/79, mask 81/84/86/88/90, c 84/86/88/90, soft twice at 91 | Rotation, match and ramp reuse a short name. Initial tile or winning candidate, four seams and softened mask. No live value lost. |
