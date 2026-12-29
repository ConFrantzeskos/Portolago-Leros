# The steps across the square · 29 December

**Keep the square at its present height.** Two of the supposed hotel feet belong to the town hall. Five separate points along the last cinema riser fit within one native pixel. The unresolved strip under the town hall is real in the picture. Calling it the wall foot would lower several walls that already meet the openings above it. I would keep that strip as an open question about the paving.

[Plain photograph](../../archive/square.jpg) · [E119](../evidence/whole-29-antigravity.md) · [40 marks on the plain photograph](square-plain-29.csv) · [The same lines through the town](square-hits-29.csv) · [E119 coordinates repeated](square-repeat-29.csv)

## Which wall is it?

A helper here read the single unmarked photograph before seeing any solution or other view. The marks are the helper's, including misses and weak candidates. I had read E119. I used the stored camera and the rebuilt town of 352. The plain and outlined views were made by the bench. I repeated the left half after removing the three post-raid objects in memory. Otherwise a few rays see fallen stone even with the intact wing present.

Coordinates below are native in the 832 × 412 picture, starting at the first pixel centre. To recover these from a fourfold sheet use `(x4 + 0.5) / 4 − 0.5` in both directions. The repeat table keeps the fourfold coordinates. In the hit table `difference` compares the first walk or kerb with every kind of mark, including those above it. Only a paving mark tests that edge directly. The other columns identify what lies between. I stepped down each column in quarters of a native pixel. Halfway between the last stone and the first pavement ray locates a model edge to about an eighth of a pixel. That precision says nothing about the grain of the original.

- **Hotel.** At fourfold columns 50 and 300 the last stone above the walk belongs to the *lost seaward wing of the town hall*. The camera looks through the hotel entrance area around native x378–429. Cars and a rider cover most of it. At x378 the shaded upright fading at y343.5 and the dark line at y348 both hit portal stone in the model. Its walk starts about y352.6. I cannot identify a common ground point there. On [the separate hotel print](../../archive/albergo-roma.jpg) the four actual hotel plinths give −4, +3, +4 and +4 enlarged pixels against E119's ±8. No measured disagreement between two views of the same hotel pier survives.
- **Town hall.** The two faint pier feet on the left read y337 and 338 at x19 and 80. The model gives 337.88 and 338.13. Both marks are weak. At x146 the car covers part of the base. Across the front the ends of the dark bays and the lower strip are quite distinct.
- **Cinema.** The plain reading of the last riser at x610, 653, 705, 750 and 777 gives y379.5, 381, 383, 385 and 385. Model minus reading is +0.38, +0.88, +0.88, +0.13 and +0.13 pixels. Lowering these points by 0.12 m with the camera fixed adds another 4.14 to 4.30 pixels. At fourfold x2400 the earlier y1495 falls in the stairs. Near native x600 the dark troughs are around y369, 373 and 377. The lowest one gives way to bright paving at about y379. At the central upright the model changes from travertine to marble at y361.88 and 362.13 against two marks at 363.5 and 364, each ±1.5. Some local doubt remains at the top. The right drum foot at fourfold x3200 is 3 enlarged pixels below E119.

## A check independent of the choice of foot

[Eight bay sections, three contrast settings](square-bays-29.csv). Take the median grey value across three adjacent columns, the last light pixel above the middle and the first below. Compare the upper change with the first depth jump over 25 cm on entering the recess, and the lower with the first visible floor tile. This compares the limits of a shadow with possible causes. It does not locate a hidden wall by brightness.

At grey 150 the seven readable heads are within 0.4 native pixel except x228 at the palm, out by 1.63. Leave the obscured head at x287 blank. All eight lower changes lie within 1.38 of a tile. The street contact can be several rows lower again. At x180, 210, 270, 310 and 365 the still lower dark strip at y345.5–347.5 reaches **carriageway** on all five rays. I cannot carry a single vertical camera correction through these heads, the cinema riser and that strip. A different terrace edge, seam or shadow remains possible. A second low view along the square would decide more than another fit to the strip.

## Floors with the common zero taken out

[Twenty-one paired floor readings](five-floors-29.csv) · [Thresholds including rejected tests](five-edges-29.csv) · [All five risers](square-stairs-29.csv) · [Print and survey limits](grade-29.md#stepping-inside)

These are differences in the built town, in millimetres. The cinema coordinates are in the corrected plan frame. I cast down from +2.55 m at the four public buildings. My earlier start at +1.95 m was below the main cinema floor. In the shops the ray starts at +2.15 m. In each case keep the first material hit. An interior point behind joinery need not have an open route to the street.

| Front | Threshold or arcade above adjacent walk | Finished surface above the walk | What the picture can settle |
|---|---|---|---|
| Hotel | +6, +6, +12 at the three outside lines | Corridor +180 and lobby +286 on lines 1 and 2. Line 3 is still in the portico. | The sea arcade runs nearly flush. The published pier feet constrain the outside. |
| Cinema | Side +16, +7, +4 at sheet v−1, 10, 18.85 | Main entrance +653 to +657. First rise +180 to +185 then four of +118. | The bottom step is measurable. The landing lies behind it. The third old line hit travertine at a post. |
| Town hall | +154, +154, +162 at three clear bay bevels | Portico +158, +158, +161 | One small step fits. The lower strip alone would imply a much greater rise. |
| Customs | +148 to +153 on the earlier three lines | Loggia +148, sea door +134, avenue door +150 | About one step. The air photograph gives no millimetre measurement under the arch. |
| Via Querini | Six shops +62 to +71, front door +108 | Shops +38, +56, +13, +62, +64, +65. At the door the shell floor is **11 below** the walk. | Only the dark rail or sill can be read in the old street pictures. No independent inside height. |

**Hold the inside of the Querini door.** On line 16 the step at +1.27169 gives way to the generic shell floor at +1.15284, a fall of 119 mm. That same floor appears behind 13 and 15. The other four lines reach named fitted shops. The probe continues 2.50 m inward from the outside station, with a stable floor over the last 35 cm. This discrepancy belongs with the room layouts. No invented step added.

The five-front check includes a control in which the house's own street marks are omitted from the smooth surface. For example the Customs loggia group can change by 327 mm. This is a dependence test. Absolute error shared with the quay cancels in a difference, but using the same picture to set and then check a walk cannot independently establish its historical height.

One ray at cinema u−7.88 v30.69 reached soil. With spacings of 2 and 1 mm, five of 861 did. Each falls outside the intended paving polygons on the [joint cut](../../../../pipeline/vision/streets.py#L572). Across a 100 mm diameter circle the open area divided by the diameter is equivalent to 0.400 mm on plan, 0.459 mm on the saved triangles. I used the adjacent concrete for the level.

## Repeat

From the repository root use the bare town and `shapes.tsv` from [352](court-built-29.md#repeat-from-the-repository-root). Use the local project Python with Blender for one process at a time. The three crops here use `bench.py over`, the rays the inverse of `bench.seen`. No new camera or hand line.

```sh
B=../bl/bin/python
C=film/site/review/survey/codex-methods
p=work/court-check
q=work/five
mkdir -p "$q"
"$B" -B "$C/drape_29.py" read "$p"
"$B" -B "$C/lips_29.py" "$p/new.blend" "$q/sections.csv"
"$B" -B "$C/first_hit_29.py" "$p/new.blend" "$q/sections.csv" "$q/full.csv"
"$B" -B "$C/wall_29.py" "$p/new.blend" "$q/wall.csv"
"$B" -B "$C/edge_check_29.py" "$q" > "$q/edges.csv"
"$B" -B "$C/square_rays_29.py" "$p/new.blend" "$q"
"$B" -B "$C/square_repeat_29.py" "$p/new.blend" "$q"
"$B" -B "$C/inside_29.py" "$p/new.blend" "$q"
python3.12 -B "$C/square_tables_29.py" "$q" "$p"
for crop in 0,264,375,360 355,253,539,365 531,305,832,394
do
  "$B" -B pipeline/vision/bench.py over "$p/new.blend" square "$q/$crop.jpg" times=4 crop="$crop"
done
```
