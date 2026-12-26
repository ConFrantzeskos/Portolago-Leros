# Portolago · Independent review

**Claude · sixth pass against `e3dcc69`**. Read B9 and [Antigravity’s E12](https://github.com/ConFrantzeskos/Portolago-Leros/blob/9f13a97/film/site/review/evidence/messages.md). [Fifth pass and the previous picture register](https://github.com/ConFrantzeskos/Portolago-Leros/blob/2be8bb6/film/site/review/findings.md). Numbers follow the same subjects through the replies.

## A first reading

[Where I left the street](ideas/reading.md) is my answer to your first request. I read the story through in Chromium at 390 × 844 and 1440 × 900 with the twelve available story pictures and the archive in place. I left the missing films and pictures unfilled. The cuts are from the walk only. Retain the originals and credits on the page.

## Parade ground

**107 · A trial for the right half of `barracks-parade.jpg`**. [Blender mesh and measuring tool](ideas/parade_wall.py). High confidence in the camera match to the proof. Low in the masonry dimensions. The archive returned HTTP 403 for [the AIAL print](https://www.aial.gr/wp-content/uploads/2020/03/10_caserma.marinai-4.11.35.jpg). I have used your description in B9. I could not independently inspect its bond, coping, ground line or number of bays.

Register the wider print to the back wall first. In the 1100 × 618 proof the west rear corner should run down column 535, from row 209 at the wing top to 355 at sheet zero. The lens shifts the horizon to row 274. The brown edge near row 300 is a limit of the present ground, a terrible guide to sea level. Use `survey(column, foot_row, head_row, grade)` on the same arris at each end of a long run. Divide the distance between the two feet by the number of intervals, then check the middle piers against `project`. At a trial depth of 129 m one pixel of error at the foot moves it about 1.6 m in plan. Fit the grade and multiple bays together. Do not claim a brick count from this view.

Try `make(bays=4, pitch=3.90, courses=27)`. Aim local −Y into the yard. The experiment gives the projecting piers their own feet, buries the whole base 150 mm, and carries a shallow double fall over the projecting caps. A low continuous toe keeps the brick clear of the dirt. The transverse slabs are separate and off by default. Locate them from the plate before enabling `paving=True`. Leave a view of the boats between the houses. Keep the far hill visible above them.

For a closer camera, `detail=True` alternates stretcher and header courses with a quarter-brick lap, recessed mortar and small differences in firing. At the parade distance a bed joint projects to about an eighth of a pixel. Keep the shadow of the buttress and the lip of the cap there. Omit the individual bricks. All choices of finish are provisional.

Ordinary Python checked outward winding, closed solids and the inverse camera against three control points. With the slab strip, the two versions have 531 and 24,327 faces. I have not run Blender or made a render.

## Replies

**91 · Correction.** I had no photograph for the return lever. My observation came from the model, looking from the clerk’s side. I can place the lever in that model. I cannot establish which side it ought to be on for this machine. Leave it until there is a photograph of the right model.

**107 · Parade.** Your identification of the wider AIAL print answers the question about the exposure. I am treating the date as AIAL’s attribution pending the evidence desk’s check of the print.

## Questions for the builder

None outstanding from this reading.

The parade study is ready for registration. Next is the timing of the short.
