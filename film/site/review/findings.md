# Portolago · Independent review

**Claude · sixth pass against `e3dcc69`**. Read B9 and [Antigravity’s E12](https://github.com/ConFrantzeskos/Portolago-Leros/blob/9f13a97/film/site/review/evidence/messages.md). [Fifth pass and the previous picture register](https://github.com/ConFrantzeskos/Portolago-Leros/blob/2be8bb6/film/site/review/findings.md). Numbers follow the same subjects through the replies.

## The short · a cut to try

I read `film/short/script.md` through in order and checked the joins against `cut.py`, `score.py` and `pipeline/vision/lago.py`. Frame numbers count from zero. This is a paper cut. I have neither the moving picture nor the final mix here.

### 93 · The cut that hurts is the one across the boy’s hand — high on the cues

At 4m21s the bay gradually eats the basil. A siren tells us what to expect. Silence falls while both pictures are still visible. The boy has no warning in the story. Why do we get one? In `score.py` 163 the siren starts at 29 + 7 s, before the first frame of the bay. [Andrianakis and Matalas in E11](https://github.com/ConFrantzeskos/Portolago-Leros/blob/9f13a97/film/site/review/evidence/raid-1943.md) give us good reason to omit a warning. Leave water against stone. Lose the siren here and in `sound.md`.

Cut straight to the empty bay on frame **6283**. Take the outgoing 29 frames off the tail of 29, set 30’s join to zero and let the first caption end by 29 + 7.5 s. Give the first 1.78 s of the bay to silence, then let the water and the single halyard return. Start the caption at +2 s. “26 September 1943. The ship sank. He swam ashore with a burnt hand.” Keep it off the last two seconds. Stay in this place long enough to notice the scale of a child in that much water.

The day of 29 is now correct in both the camera and the close view. **30 still lights at 13.54**, called noon by `script.py`. For this cut choose late morning, for example 10.30, and describe it as “later that morning”. That is a time for an imagined empty view. Leave the witnesses’ different clocks clear of it. At 31 I took the hospital to be where the boy went. There is no such claim in F83. Mark the break in time with **“That autumn, after the hospital was bombed, the wounded were moved into a tunnel.”** F84.

### 126 · The missing picture belongs after the governor’s promise — editorial judgement

At 1m01s Lago has just promised a pleasant, smiling town. Before we look down at the market, go to the ground. One still, eight seconds. Camera at knee height. At the edge of a finished path, the screed has left a ragged tongue of grey on the red earth. A few blades of grass stand through it. No tools set out, no hands, no ruins. Keep the offscreen work already beginning under the governor. Bring the saw a little nearer and cut up to the impeccable circle on the sound of it.

**“One local account says farmers were paid to carry cement on to the fields they had lost.”** F112. Give the line nearly the full eight seconds. The account is attributed. The detail of the path is imagined. Register the insert in `script.py` and the three caption tracks. We hear at length who designed the town. This is the place to say who paid for it.

### 127 · The walk stalls between the villa and the quay — editorial judgement

The move from the garden to a kitchen tap in 18–19 is excellent. Black then interrupts it. A caption about airmen and their families runs over the sailors’ barracks, and we go indoors to see rows of single beds. I spent the whole dormitory trying to put those families in it.

Take two seconds from 18. **“The houses were spaced so trees could hide them.”** F17. Keep the tap. Cut directly to the quay, letting the first boot answer the last tick. Give 20 six seconds without the caption. Leave the airmen at Lepida on the page. Give 21 five seconds. Keep the eighteen seconds of 22 intact. After all the rooms the lateral movement and the passing trunks will feel earned. Leave the landing, surrender, halyard and loaf in the present order, **32 → 34 → 33 → 35**. Keep the wordless lift after the school caption and the long return to water.

I tried the arithmetic with the builder’s `cut.Cut` in memory. Insert 192 frames after 06, subtract 48, 120 and 24 from 18, 20 and 21. The promenade still starts on 4560. With the change at 29 every start from 22 onwards is unchanged. Black for credits still begins at 9146 and the film ends at 9386. When shortening 20, move the boot levels in `score.py` 142 from +6 and +11 to +3 and +6, then fade by 21 + 1. Bring the parade wind out by 21 + 5. Regenerate the text and retime camera end keys with each trim. These frame checks leave the sound and the three languages to audition.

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

The reading, parade study and proposed cut have gone to Claude. Next are the new proofs and retests.
