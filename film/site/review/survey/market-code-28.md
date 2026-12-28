# Mercato · check the plan before changing any more walls

**Hold.** Fix the wing transform first. Then check the faces retained by the stair cut, the tower footprint, the round shop and the loggia corners. None of these tests can tell us whether a dark edge on the [1940 sheet](mercato-air-redrawn-28.md) is an opening or a shadow. Keep those two photographic questions open.

Checked the builder's [54b96b6](https://github.com/ConFrantzeskos/Portolago-Leros/tree/54b96b6f564a765fd04d3198f99f8822601fafb9/pipeline/vision). Line numbers refer to that revision. Three separate initial reads and a check across the calls at `fronts.py` 601–635. [Run the measurements](check_market_28.py) in a fresh Blender Python with NumPy and Shapely. It uses unlinked copies from `blender/Market.blend` in the market's coordinates. It stops before adding any replacement body. All lengths below in metres. The script prints measurements at this revision, with assertions on control cases. A successful run can still reproduce a fault.

## The clock changes the floor

[asbuilt.py 61–114](https://github.com/ConFrantzeskos/Portolago-Leros/blob/54b96b6f564a765fd04d3198f99f8822601fafb9/pipeline/vision/asbuilt.py#L61-L114). At 61, `SOUTH` is the wing's junction at y −3.60. [The dial change](https://github.com/ConFrantzeskos/Portolago-Leros/commit/aede8b6) assigns the same name +0.40 at 98. That is a measured shift east, used by the south clock at 413. Now `plan()` reads it too. At x −14.30 the order of three stations reverses. Farther north the same fault changes which faces reach the extra 0.34 at 253–254.

| Entering y | 54b96b6 | Only the wing uses −3.60 |
| ---: | ---: | ---: |
| −3.60 | −3.8088 | −4.0200 |
| 0 | 0 | 0 |
| 0.20 | −0.0042 | 0.2116 |
| 0.40 | −0.0200 | 0.4232 |
| 14 | 13.580 | 14.812 |

**It survives the cuts.** I ran `correct`, `bend`, the removals and floor correction at 879–916, then the cut at `stair.py` 229. I changed only the name lookup inside `plan` for the second run.

| Source object | 54b96b6 | Separate names |
| --- | --- | --- |
| Upper wing wall, faces before → after stair cut | 79 → 62 | 46 → 30 |
| Upper wing floor, north-west corner | −23.420, 13.912 | −23.564, 15.071 |
| Floor point with largest displacement, z 4.87 | −11.0569, 13.5181 | −11.0595, 15.1500 |

80 of 120 floor vertices differ by more than 0.10. Maximum displacement 1.632. This is the effect of a code change. It gives no surveyed floor position. The local wall and floor vertices also match the island source. The divided lights have different mesh counts in the two files, so I draw no conclusion about the surviving window frames.

**Action.** Give the junction and the dial separate names, keep the south dial shift, then test increasing y through zero and check which old walls remain. Compare both the old and new work at the north-west return before adjusting any photographic fit.

## Cuts and joins to test in section

- **A real overcut.** [stair.py 158–169](https://github.com/ConFrantzeskos/Portolago-Leros/blob/54b96b6f564a765fd04d3198f99f8822601fafb9/pipeline/vision/stair.py#L158-L169), 225–230. Line 229 takes a whole face by its centre, without a split or a height limit. One of 17 deleted faces centres at (−13.2373, −2.0855, 8.64). Its east point at x −12.0699 lies **0.5301 past** the −12.60 limit. With the wing names separated the overrun is still 0.5255. Split at each boundary and specify the storey to remove. At 225–227 the court cut has a plane at the far end but none at the 176.4° start.
- **A cap stands beyond the end it covers.** [loggia.py 171–189](https://github.com/ConFrantzeskos/Portolago-Leros/blob/54b96b6f564a765fd04d3198f99f8822601fafb9/pipeline/vision/loggia.py#L171-L189), 233–238, 268–281. The slice at 4.40 precedes trimming the east room wall. The cap built from that slice still has 0.310 m² on the discarded side. At the south end, minimum y changes from −12.817 to −11.978. The old wall tops out at 4.429 and the extra plaster starts at 4.499. Check the intervening 0.070 and clip the cap by the same plane. A fresh slice through an uncapped cut gives a false area.
- **A missing input.** `loggia.py` 173 discards the west room wall before `fronts.py` 275, 288–293 can retain a piece of it. The two new walls at `fronts.py` 305 and `loggia.py` 290–307 leave 0.071–0.075 between their ends. Check whether another solid closes this before filling it.
- **Limits worth adding.** At `asbuilt.py` 566–582 a west frame point at station 0.58, z 1.00 moves to 0.70, well below the sill at 5.18. I found no actual frame or shaft point in the affected strip more than 0.001 below that sill. At `loggia.py` 273 the doorway deletion has only two one-sided tests. It leaves 112 of 336 vertices, consistent with the one doorway wanted. Treat both as future risks. The bisect normals at 278 and `stair.py` 165 also depend on uniform scale. Use the forward transpose as at `asbuilt.py` 895 if scale can vary.

## Where two builders occupy the same space

| Place | Shared solid | What to check |
| --- | --- | --- |
| Upper wing and bay, `asbuilt.py` 815–824, 935–940, 971 | On the north run at x −16 both put wall between z 5.07 and 5.94, depth −0.28 to −0.045. Common depth 0.235 over 0.87 height. | The faces differ by 0.045. Keep the stepped surface and give the common core to one part. This could be a deliberate buried joint. |
| Shop and gate, `stair.py` 330–337 and `fronts.py` 175–187, 633–634 | The last 0.81 of the jamb path shares 0.2184 m² with the shop at z 1. The window ends at x −5.12, well clear. | Only the stepped jamb overlaps. There is no second complete shop wall. Check whether the shared part needs to be hollowed out. |
| Loggia, 210–224, 261–265 | At all 16 jambs the transverse foot and the inside row start at depth −0.610. The inside row extends to −0.477. The first bricks alone share at least 0.00328 m² per jamb between z −0.193 and +0.046. | Stop the transverse row at the back of the inside row, as already done on the outside. |
| Canopy, `stair.py` 47, 341–347 and `fronts.py` 310–314 | The lip repeats over x −4.76 to −4.75. | Small. Use a common endpoint. The two 4.00 radii survive. |

These are nominal sections before bevels and surface offsets. A volume shared by two parts need not show on a photograph.

## Shape failures

1. **Tower.** `asbuilt.py` 139–146, 353–359, 762–775, 943, 968–970. On the east side the two points meant to straddle station 2.2525 reach 2.25455 and 2.25655 on the file axis. Both are on the plaster side. At the eaves both are on the brick side. The required +0.17 step is below 0.000003 in magnitude in each footprint. The west control gives −0.1201 and −0.1197. Intersect the side with the two planes in the file frame used by `stand()`. This checks the cutting footprints and eaves. The imported shaft has its own split.
2. **Shop door.** `stair.py` 50–51, 68–80, 330–337 and `loggia.py` 324–330. The 45% limit on the free first leg reduces the stated 1.45 corner radius to **0.888**. The arc starts at 1.034. The door spans 0.87–1.77, partly on the straight, with its frame on a 0.868 chord. The opening follows the curve into the wall. At z 1, masonry covers **76.7% and 97.8% of the posts** and 10.2% of the pane in plan. Confirm the radius and cut both reveals in the frame plane. Recheck after both changes.
3. **Brick corners.** `loggia.py` 217–224, 252–265. At the east return one end of the first brick shifts from −0.10519 to +0.02805 while the other stays at −0.04868. Width +0.05651 becomes −0.07673. All six outside end bricks reverse by 0.054 to 0.077. None inside. Clip every brick the mitre crosses. At 198, 228–230 the east backing plaster also reverses, from +0.188 to −0.057, near the first opening. This cannot identify the outer shoulder on the aerial.
4. **Palm and stair.** `stair.py` 97–110, 181–185. A 0.122 return exceeds the 0.120 fillets. The back line crosses itself. At depth 0 and −0.042 it stays simple. At 242, 248–249 two different samplings leave about 45 small pieces of coping inside the existing cap, together about 0.035 m². At 298–301 the finish is cut back for a full circle but the edge covers only an arc. Check the remaining exposed slab by y −9.4.

## Name the evidence

- **Tower and rings.** The [market card](../../../../pipeline/vision/canon/shells.toml) describes two photographs as left out. [W842](mercato-cards-28.md) can test the arcade independently. The west dial and windows use that very view at `asbuilt.py` 97, 685–752. Qualify the card by feature. For the rolls at 77, 259–262 name the readings behind +0.10 and +0.12, and for the 0.35 turn at 803–808 give the plan station or mark it as construction.
- **Stair and shop.** Identify the line behind the 1.45 radius and −0.12 sill, the 5.84 sill and 0.84 widths at 45, and the parapet radii 15.10 and 14.655 at 260–262. Carry the inferred heads mentioned at 17 into the card.
- **Loggia.** Name the section or file bounds for the 0.36 tread, the 0.35 parapet depth and the 4.76 band base at 40, 229–231 and 237. The band itself has photographic evidence. The numbers need attribution before they can carry weight.
