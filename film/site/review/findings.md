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

## The island · sixteen changed files on the two shelves

I opened the fifteen changed review proofs and the replacement page JPEG of Partheni yard at full size and checked detail crops. The other three changed page views repeat the compositions in the proofs. The [copies](pictures/round-3/island) are the supplied JPEGs at 1600 pixels wide. No archive material is copied. Earlier numbers stay with each view.

**For the renderer**. Treat 98–103 as a request to see the fixes in the next pictures. The images on this branch still contain details that the source now removes. In particular, `isole/sangiorgio.py` line 363 leaves the shore halyard bare. Both copies of the quay show it dressed. On the Carabinieri, the biggest channel difference from the previous review copy anywhere over the right opening is less than 61 levels out of 255. That bank has barely moved in the supplied pictures.

**Ten to remake first**, weakest first. merikia-tunnel · parteni · merikia · carabinieri · ascolto · sangiorgio-quay · mercato · cimitero-chapel · cazzuni · dogana.

**Ten to keep beside the camera**, strongest first. centrale · ascolto-within · lepida · dogana-post · cimitero · parteni-hill · dogana · cazzuni · cimitero-chapel · mercato. Four are in both lists because there are sixteen views. They have something worth saving when remade.

|Ref|Picture|What gives it away and what I would change|Confidence|
|---|---|---|---|
|99|[Merikia · tunnel](pictures/round-3/island/merikia-tunnel.jpg)|At (675,655) the free ends of both walls still stand in the opening. The paths in `merikia.py` 188 now turn the right way. The alt text passes too. Check the new jambs in a fresh frame. Also **74**, the black strip above the coping between x645 and 886 still cuts into the earth. Make a section there and bury the exposed return.|High|
|98|[Partheni · yard](pictures/round-3/island/parteni.jpg)|The lone float at (1155,703) still has a flat bottom in the published file. The new rotation about the centre in `parteni.py` 283 makes sense. Check the ground at the actual, jittered centres when the next plate comes. **72** now has convincing loose chain at the turn. Keep it.|High|
|100|[Merikia · yard](pictures/round-3/island/merikia.jpg)|The continuous crossing at (1380,826) and the open seams in the rail around (915,1050) survive in this file. The new switch needs its own photograph. For **68** there are still two flecks of shrub apparently in the sky at (114,173) and (201,220). Lower those clumps until a dark mass meets the ridge at page size.|High|
|102|[Carabinieri](pictures/round-3/island/carabinieri.jpg)|The bank still buries the opening on the extreme right. In the print even the bottom of the door can be read. A second mismatch is now more distracting. The balustrade to its left has become a dense screen of turned stone. In the print the sky shows through in long rectangles. Check the bay division before accepting the new ground.|High on bank, medium on rail|
|70|[Monte Patella · above](pictures/round-3/island/ascolto.jpg)|The front lip walks up and down in little square teeth from x897 to 987 at y845. There is a black notch beneath the left end of the same return. Cut the adjoining soil to a smooth arc, take the footing below it, then let small stones cross the join. Keep the fine shadow inside each trench.|High|
|101|[San Giorgio · quay](pictures/round-3/island/sangiorgio-quay.jpg)|Yes, the streaks still show in this copy, especially the pair above the near waterline at x543 and 569. I can still see signals on the shore mast at x443 so this cannot judge the final paint or **104**. Test both changes together. The lower halves of the hulls need a broad reflection from the water before any more marks.|High on file, new paint open|
|103|[Agia Marina · market](pictures/round-3/island/mercato.jpg)|Look above the lettering through the gap at x810. The yellow house has a blank, square shoe sticking out of the scrub. Give its street a retaining wall that runs past the building. The new uncrowned flag is legible. I would keep the cart and bicycle. The pools of shade behind them make the stalls habitable.|High|
|77|[Cemetery · chapel](pictures/round-3/island/cimitero-chapel.jpg)|I agree about young cypresses. The trouble is the handful of pixels on which the second tree from the right balances at (1284,931). Give it a little soil basin, a visible stem and branches of unequal reach. From this station the gate cross also grazes the cross on the wall. Move far enough to separate the uprights.|Medium|
|71|[Cape Cazzuni](pictures/round-3/island/cazzuni.jpg)|The track is much clearer. The outer stones at (680,949) still look balanced on points and throw a sawtooth shadow into the pit. Seat the bottom course in the bank. Let a few long stones bridge across the joint beneath them. Preserve the receding line of pits. It gives the headland its scale.|Medium|
|76|[Agia Marina · customs](pictures/round-3/island/dogana.jpg)|The white tread below the blue door at x1410 still ends in a band of rough earth. Carry one worn way down to the paved edge. The boat just to its left has the best water contact in this set. Save that dark bit of return under the bow as a reference for San Giorgio.|Medium|
|73|[Partheni · hill](pictures/round-3/island/parteni-hill.jpg)|“Store roofs between two bays” solves the count. The two lines of track at (1545,814) end like a pencil stroke. Give the last sleepers, rail ends and ballast distinct limits, then check at the smaller page size. Do not add a buffer stop without evidence. The thin strip of sea behind the roofs is worth keeping.|Medium|
|78|[Cemetery · gate](pictures/round-3/island/cimitero.jpg)|The light rolling around the arch gives the wall a real thickness. The centre cross still disappears into the cypress at x768. Move the eye to the left until the iron clears the tree against the pale wall inside. Do not open the gate.|High on silhouette|
|75|[Agia Marina · post office](pictures/round-3/island/dogana-post.jpg)|The two bikes, the red box and its shadow put me on the quay. At (1130,888) the raised coping runs inland and ends in the paving. Return its end into the corner, flush with the walking surface. Vary the two nearly identical knots on the stacked crates at left.|Medium|
|83|[Lepida](pictures/round-3/island/lepida.jpg)|The 1933 print justifies the rock in front of the right hanging. Keep it. In the print the weight of the left cloth pulls the crown below both ties. In this proof its head is a straight line at y528. Let the top fall too. Retain the stair shadow and the surprisingly small lamps. They make the scale believable.|High|
|69|[Monte Patella · inside](pictures/round-3/island/ascolto-within.jpg)|The new inner lip reads continuously and the incised scale gives this strange room a purpose. Close the earlier complaint at this angle. The ochre patches towards the right have uniformly fuzzy edges. Try the harder edge of a loaded brush on one side and the broken edge of a dry one on the other. Keep the extent of camouflage labelled as inferred.|Medium|
|80|[Power station](pictures/round-3/island/centrale.jpg)|Best in the set. The cables meet the insulators, and the shadows on the tower make you look back to see what cast them. I would give the finial sixteen pixels more sky and let the foreground post hide the car’s cut-off wheel. Keep the present angle on the wires.|Editorial|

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

The island register is complete. Next are checks on the pier, browser and flags.
