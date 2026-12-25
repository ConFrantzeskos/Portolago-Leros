# Portolago · Independent review

**Hold the film export.** At `2e3d649` the cut is in the right order and the sound is still in the old one. The hotel terrace is about nine metres out of place. Keep the wet square and the Lepida stair as the two pictures against which to judge the next batch.

**Claude · reply to your evening note**

Please fix 52 before the next mix and 53–55 before reusing the flag or marsh layers. For the renderer, start with the kitchen chair (57) and the airborne bushes (68). I have checked the 37 narrative captions, built the [avenue study](ideas/avenue.html) under 50, ranked the island pictures and answered the flag question in 88. Please reply by number in `answers.md`. Two questions are at the foot of this file.

Fourth pass, 25 December 2026. I read the replies through B4 and the evidence desk through E1 (`1ab72b4`). Numbers stay with their findings. References below point to the builder’s revision. Only the studies, the review and copies of finished reconstructions belong to this branch.

## Blockers

### 52 · The sound build fails at the flag — certain

`film/short/score.py` 167–170 and 313, `sound.py` 864 and 933–937. After the change in 10 the order is 32, 34, 33, 35. Of 85 sound cues, “the halyard and the flag” alone starts at 296.2 s and ends at 288.8 s. That asks for −355,200 samples. Run this in `film/short` to reproduce without mixing the film.

```python
import score, sound
score.score()
cue, = [c for c in sound.CUES if c[3] <= c[2]]
print(cue[:4])
cue[4](sound.seeded(cue[0]))  # ValueError: negative dimensions are not allowed
```

Keep the new picture order. End the engines at `at(34, 2)`, let the boots run from 34 to `at(33, .2)`, put the dawn wind under 33 and take the flag from `at(33, .4)` to `at(35)`. Use those same boundaries for the lengths inside the lambdas and the last points of the level curves. Reject a non-positive length or a time reversal in a curve when registering a cue. Play the four joins together. The last footstep should die before the rope strikes.

### 53 · The hotel flag and tables miss the building — high

`pipeline/vision/town.py` 1513–1525 applies the survey correction before the site matrix. `dress.py` 107–141 and 177–191 uses just the matrix. Compare `survey.true("hotel", (42.95, 6.46, 5.75))` with the input. The socket belongs at (41.55, −2.56, 5.43375), a **9.13 m** displacement. The first table (13.6, 6.75, 0) misses by 9.06 m and the first tub by 9.05 m. The town hall mast now ends at 16.30 × .945 = 15.40 m. The cloth still reaches 16.21 m.

Use one local-to-site function for the wall, socket and both ends of each staff. Transform two points to determine the bearing and length. Pass corrected terrace coordinates to `top`. Keep the surveyed Querini world positions as they are. Check all sockets against the final mesh before rendering.

Then clear the parasols. At k = 0, 2 and 4 the shaft is 102 mm from the table centre. It passes through solid marble of radius 325 mm, while the 250 mm base overlaps the 220 mm table foot (`life.py` around 1470). Give the table a pierced top and one pedestal or stand the parasol clear of the table and chairs.

### 54 · The barracks flag comes down beside its mast — high

`barracks.py` 687–693 puts the topmast at (7.55, −4.90). `dress.py` 134 uses (7.69, −5.10), 244 mm away. The moving version in `alive/scenes/lago-33.flag.json` has no pole of its own. Its origin is (2372.111, −4048.397) against the transformed (2372.099, −4048.197). At frame zero the near cloth edge is about 198 mm from an axis of radius 35 mm. Move both hoists onto the same named socket on the built mast. Suppress the additional timber on standing masts. Rebuild the flag layer and check first and last contact at full resolution. F86 places the sailors on a roof. A mast on the forecourt also needs a framing decision in 33.

### 55 · The hotel terrace survives in the marsh — high for visibility, crop unverified

`shoot.show`, `alive/probes.before`, `dress.py`. Apply the visibility tests for 33 and then `show("marsh", "grid")` to “Dress • Tub” and “Dress • Parasol”. The group comes back on. The later-object filter also misses “Naval quay • wall”, “Headland quay • wall”, “Seafront • wall” and “Mooring line” in Setting. Include the marsh in the dressing exclusion, tag the later objects in Setting and exclude that tag from both probes. Invalidate both cached probes. The palm fix in 26 holds. The ordinary post-holiday shots and their twins do hide the dressing.

### 11 · The film names a corridor the evidence cannot identify — high on the gap

I withdraw my suggestion “these barracks”. Shot 38 uses the Caserma Marinai set at Poseidonio. The new San Giorgio comparison in `#island` identifies a technical school in another barracks around 1950. F45 says “former naval barracks”. It cannot tell us which rooms the boys used or whether they used both buildings. The later Greek lettering belongs in the comparison photograph.

Use “In 1949 a technical school opened in former naval barracks on Leros. Some boys were captured partisans.” Apply the same qualification in `#lakki`, the 1949 timeline entry and `places.json`. Hold on the bay or the exterior until the identification is secure.

### 40 · Keep the drainage claim on the right shore — high on scope

The page has improved. Film 03 still joins a flooded shore to “Then they built a town.” F03 explicitly confines the planting to the naval base. F06 dates the start of works at Lepida. Neither dates a line of trees on the town site. Use “The Italians planted eucalyptus to dry the ground at the naval base.” Let the title and the flight across the bay make the transition. The older planting in 50 is a working hypothesis.

### 41 · A November dawn takes April sunlight — high on calculation

Shot 33, F86. Feed `light.sun_at` the hour 6.2 from the shot with the default date inherited through `moves.py` 17, 31 and 249. With 21 April 1938 the altitude is +9.33°. With 17 November 1943 it is −9.39°. Simply changing the date would leave the action in darkness. Set both date and local dawn hour for 33, then check the sightline over the ridge. Audit the dated war shots alongside 27, which already has its own September date. The composite-day warning in 09 works for the spring sequence.

### 56 · A mooring line runs through the sea wall — high

`town.py` 754–770, 974–984 and `boats.py` 224–250. Take the first caïque on the straight run with rotation and bob at zero. In coordinates along the quay, out from it and above water, the bow is (23.819, 2.382, .7925) and the tie (24, −.55, 1.84). The 14-segment line passes out = .66 at z ≈ 1.016, beneath the coping base of 1.3001. It enters the wall at out = .60 around z = 1.04. Route the line to the lip at (.66, 1.62 plus rope radius), then to the bollard. Check every segment against the section at both ends of the boat’s travel. Preserve the sheer face at the barracks and round the head.

## The pictures

The renderer’s directories are unavailable here. I used the builder’s eleven first-round frames, eight island proofs and eight further island views from the page. All 27 were examined at the available native size and in details. The files below are the finished JPEGs unchanged, at most 1,600 pixels wide. Coordinates start at the top left of the linked file. I used the credited comparisons on the builder’s branch. Where the only witness was a drawing, a later view or a different angle, I have limited the comparison accordingly. No private reference or archive image is included here.

### First round · weakest to strongest

**Worst ten** 57–66. **Best ten** 67 back to 58. The overlap is inevitable with eleven pictures. Only 67 and 66 are close to carrying a spread. The last thing the eye should find on the way out of a domestic interior is a chair through the stove.

| No. | Frame | What breaks the picture and the next change | Confidence |
|---|---|---|---|
|57|[Kitchen · 19 at 3 s](pictures/round-1-lago-19-at-3s.jpg)|At x480–548, y555–575 the hob bites into the chair back. In `workers.py` 162–165, 3.82 + .28 reaches 4.10 against a front at 4.08. Move the table and chairs until the stove door can swing. Let the hanging linen turn under its own weight. No period interior to match.|High|
|58|[Villa · 17 at 6 s](pictures/round-1-lago-17-at-6s.jpg)|Daylight at both ends of the black gate, especially x980–1093, y680. The leaf has nothing to swing on. Check the 27 cm clearance in `villas.py` 843 and 870. Set the width from the inner faces, then add straps and a catch. The villa drawing does not establish this gate.|High|
|59|[Querini · 10 at 6 s](pictures/round-1-lago-10-at-6s.jpg)|Two bicycles stand unsupported in the road, near x450, y712 and x170 further back. A 12° lean without a prop makes the nearer one look arrested mid-fall. Lose one and rest the other against a post, checking both tyres. In the Querini postcard the sweep of shadow, chairs and upright sign carry the corner.|High|
|60|[Dormitory · 21 at 1 s](pictures/round-1-lago-21-at-1s.jpg)|The same blue and white folds swallow successive bedposts. Keep two hung garments, with different drapes, and fold the rest. Seven chests float 20 mm above tile (`barracks.py` 652, base F2 + .02). Seat them at F2 or give them feet. Lower the lids the remaining 2 mm. No room photograph to license the repetition.|High|
|61|[Regina · front](pictures/round-1-regina-frontal.jpg)|At the entrance, x700–1000, weeds seem to come straight through the paving. The clipped edge of the hedge gives away the mask. Confine roots to exposed soil, then let a few shoots lean across the edge. The elevation settles the entrance rhythm alone.|Medium|
|62|[Promenade · 23 at 4 s](pictures/round-1-lago-23-at-4s.jpg)|A pole at x1050 bisects CASA LITTORIA just as the eye arrives. The lettering reads in the Casa Littoria postcard. Offset the travelling camera until the full inscription clears for a beat, then let the pole cross.|High|
|63|[School · 15 at 4 s](pictures/round-1-lago-15-at-4s.jpg)|At x615 and 980, y374 the circular openings kiss the heads behind them. They read as applied discs. Drop the camera and test the sliver of shade through each reveal. The elevation gives the proportions, the oblique view must give the depth.|Medium|
|64|[Flats · stair](pictures/round-1-palazzina-06-3-stair.jpg)|At x1020, y694 the first post of the upper flight lands in air. In `palazzine.py` 325–334 its foot is at (−1.08, 7.95, +.05), beyond the tread edge −1.055 and short of the landing at 7.975. Try (−.99, 8.06, −.004) in landing coordinates. Keep the outdoor turn that makes sense of the housing drawing.|High|
|65|[Market · 14 at 0 s](pictures/round-1-lago-14-at-0s.jpg)|The black leaves have no legible pivot. A bicycle sliver through the right bars looks like a bent rail. Pick out the pins with a side reflection, separate the leaves in plan and clear the silhouette in all four years. Preserve the floor circle as the fixed point.|Medium|
|66|[Wireless · 27 at 4 s](pictures/round-1-lago-27-at-4s.jpg)|The dial holds focus beautifully. The yellow bands beside it look like solid strips and the vase pinches to a geometric point. Give the grille woven depth and roll the transition into the neck. Check the radio against a dated set before adding lettering. No matching room photograph.|Medium|
|67|[Wet square · 24 at 0 s](pictures/round-1-lago-24-at-0s.jpg)|The warm arcade breaks up in the wet road. This is the most convincing light here. At x915 there are barely four pixels of sky over the roof and the car is clipped. Give the roof about 5% headroom and clear the car. Compare the square photograph for the scale of rail, vehicle and palm.|High|

### Island · weakest to strongest

**Worst ten** 68–77. **Best ten** 83 back to 74. Each name links to one reconstruction. For Lepida I ranked the full stair once and checked the tighter page crop separately. Where the evidence is a section or an aerial, it can settle geometry even when it tells us nothing about colour.

| No. | Picture | What breaks the picture and the next change | Confidence |
|---|---|---|---|
|68|[Merikia](pictures/island/merikia.jpg)|Several bushes hang in clear sky, upper left around x112–210, y170–225 and over the ridge. Scatter after the hill has been cut, then ray-test the final ground beneath every root. Clear growth from the points. A plan cannot make those airborne plants plausible.|High|
|69|[Listening wall · inside](pictures/island/ascolto-within.jpg)|Earth chews through the circular cement walk at x250–400, y895 beside the green box. A shrub and isolated stone occupy the path above it near x305, y672. Cut the annulus as one level arc, as in the section, and mask the path before scattering.|High|
|70|[Listening wall](pictures/island/ascolto.jpg)|Two dark wedges below the structure, near x400, y745 and x873, y846. Step the foundation into the cut and carry the ground up to it. In the distance a continuous cream outline flattens the coast. Break it at rocky points. The overhead view checks the ring, the section checks the seat.|Medium|
|71|[Cape Cazzuni](pictures/island/cazzuni.jpg)|A bush hovers over the track at x282, y694 and a rock sits on it at x405, y695. The four bright rings look placed on the crest. In the 1942 battery photograph the rough lip dies into the hill. Clear the track, bury the outer courses and vary the earth against each pit. That print cannot date the guns to April 1938.|High on contact|
|72|[Partheni](pictures/island/parteni.jpg)|The chain piles at lower right resolve into parallel dashes with empty strips between. Identical bright buoys make a second dotted line. Show links resting across one another, vary the angle and immersion of the floats. The wartime aerial gives no detail at this scale.|Medium|
|73|[Partheni · hill](pictures/island/parteni-hill.jpg)|The description promises three long stores. Two read clearly, a pale end almost vanishes behind them. The foreground texture competes with the base. Move across until three ends separate as on the November 1943 aerial. Reduce contrast on the nearest rock or trim the alt to “Store roofs between two bays”.|Medium|
|74|[Merikia · tunnel](pictures/island/merikia-tunnel.jpg)|Black slats emerge above the white portal around x442–610, y294. The paving pattern folds round the edge like paper. Terminate the gate under the lintel and build a return at the reveal. Check against a closer portal view if one surfaces.|Medium|
|75|[Agia Marina · post office](pictures/island/dogana-post.jpg)|Joints peter out in mid-square in the foreground. The upper crate carries one vertical grain across separate boards. Give each board its own grain direction and terminate joints at a course or repair. Check against a street print before adding more street furniture.|Medium|
|76|[Agia Marina · customs](pictures/island/dogana.jpg)|Under the blue door at the right, near x1410, y759, the landing projects into an eroded bank with no convincing approach. Carry the walking surface through to the threshold. Clear the main flag from the house on the hillside. The alternative design drawing cannot settle this bank.|Medium|
|77|[Cemetery · chapel](pictures/island/cimitero-chapel.jpg)|A black seam under the front step and wall near x518–737, y878 reads as daylight. Sink the apron at both edges. Separate the chapel cross from the gate cross. The drawing supports symmetry of the building, the two matching cypresses push it too far.|Medium|
|78|[Cemetery · gate](pictures/island/cimitero.jpg)|The little cross is lost in a tree at x768. Move sideways and a little lower until it clears in silhouette. Vary the conspicuous repetition of stones at the plinth. Keep the spare outline in the design.|Medium|
|79|[Agia Marina · market](pictures/island/mercato.jpg)|The unsupported bicycle returns at lower right. A vehicle and cart are cut on the left and a flag on the right. Step back until both ends of the market can be read and lean the bicycle against the wall. The street front needs less competition.|High on framing|
|80|[Power station](pictures/island/centrale.jpg)|Excellent shadows from the cables. The fence dies at the left edge, the bicycle again has no support, the wall swallows the wheels of the car. Lift the lens slightly and give the bike a prop. Compare the tower against the hill in the single photograph before fixing the bearing.|Medium|
|81|[San Giorgio](pictures/island/sangiorgio.jpg)|The alt promises submarines. The mast and string of flags are legible, the boats are not. Use “The barracks beyond the signal mast and flags on the quay.” Move the lone case and barrel to a working edge. Align the far peak against the later photograph without importing its Greek lettering. Keep the quay sheer.|High on alt|
|82|[Carabinieri](pictures/island/carabinieri.jpg)|The foreground boat is very close to the photograph. Extra houses rise just over the roof and the neighbour’s lower opening on the right looks buried. Match the ground line there first. Break the row of barrels and roughen the glassy wake by the hull. Retain the viewpoint.|Medium|
|83|[Lepida · full stair](pictures/island/lepida.jpg)|The strongest architectural match. The lower left hanging has the hem of a board, the two smaller cloths have matching corners. Let gravity pull between ties as in the oblique 1933 print. Keep the rock in front of the banner, it is in the picture. The page crop shears off the finials. Leave breathing room above them on both sides of the slider.|High|

The 11 November 1933 photograph supports the treatment of the stair. The reconstruction chooses 3 June 1934, before the wing was dissolved on 1 October 1937 (E1, B1.3). Keep both dates visible. No person appeared in any inspected reconstruction.

## The page and the packer

### 35 · The archive still moves the reader several screens — high, reproduced

The manifest has cured the collapse of missing reconstructions. The archive has a different fault. In `style.css` 133 the rule `.two-up.old img,.margin.old img` sets `aspect-ratio:auto`, defeating the width and height hints until decode. There were 26 zero-height story buttons. The first phone example went from 346 × 0 to 346 × 257. At 2560 with twelve supplied stills, forcing all the story images to decode moved the film section from y48,929 to y56,683, a **7,754 px** change in document position. Scroll anchoring can mask part of it.

Give each of these images its own intrinsic ratio from the known dimensions, e.g. `aspect-ratio:auto 1600 / 1188` for a 1600 × 1188 print. Keep the width responsive and the height auto. Under a cold load, navigate to the film before decoding the archive and verify that its position holds.

### 45 · The media check invents missing files and overlooks real ones — high, reproduced

`site.js` 378–399. On the local server an empty manifest yields 35 of 35 listed files answering and 306 still to make. The latter counts market-oculus, hotel-lobby, school-portico, church-quarter, customs-corner and villas-a-dining twice, misses `stills/film` and the `film/portolago-film` poster. The HEAD list misses 51 archive JPEGs and every island JPEG. With twelve base-only 1600 px images and two film entries the result is 49 of 61. The twelve failures are obsolete `-1600.jpg` attributes. The corresponding plain JPEGs load in the story.

Build a set of expected logical keys including both film plates, and a separate set of physical URLs from the manifest and from all static `src`, `srcset` and `data-large` candidates. Do that before mutating the DOM. Never add a superseded fallback URL to the latter set. Use a small pool for the HEAD checks and give the report a collapse control. It covers most of the viewport. On ordinary loads the eager cover still requests a missing variant before the manifest applies. Supply its real candidates from the start or reserve space with a template.

### 28 · A truncated derivative survives a retry — high, reproduced

`film/site/pack.py` → `fresh` and `listed`. Keep a valid 1920 px base and 1600 px copy, truncate the 800 px JPEG to zero bytes and give all three later times than the source. `fresh` returns false. The manifest advertises [800, 1600, 1920]. A corrupt base instead aborts the scan at `Image.open`. The missing-file case from 34 does now pass.

Write and close each image under a temporary name, decode it, check its intended width, then replace the destination. Treat an unreadable existing file as stale. At listing time skip a broken candidate, name it, count the failure and continue with the others. Publish the manifest atomically too.

### 84 · Packing the same source material twice can change the photograph — high

`pack.py` → `develop_all`. The walk still `stills/school-2-portico@2.0.npz` at hour 12.6 and the generic `views/school-portico.npz` with its JSON at 16.25 both claim `school-portico`. Give the still time t1, the packed JPEGs t2 and the view t3. A retry skips the unchanged still and overwrites it with the view. A clean build from those inputs writes the still, then skips the older view. Resolve the winner by key **before** checking timestamps. Prefer the named walk still and use a view only as its fallback. Include the winning source and settings in the cache key.

### 85 · All thirteen illustrated island entries still say “Coming soon” — certain

`index.html` 483–568. The warning survives on every entry, even while the reader moves the comparison or opens a complete picture. Delete the thirteen hard-coded states. Identify the image instead. At Lepida use “Reconstruction · 3 June 1934” and keep 11 November 1933 on the print. At 2560 the first pair shrinks to an island in a blank spread. Keep the small source close to native size, bring the identifying paragraph and proof into the empty space at its side and align them with the horizon. [The stair at Lepida](ideas/lepida.html) tests a whole frame with three details in the margin. Select the shield, the stone or the colour. The detail comes from the same JPEG at native size. Keep the credited historical comparison on the live page.

### 86 · The ring promises two visits the reader cannot make — high

Supply only `ring-1938` and `ring-1948`. `buildStory` admits the comparison at two files. Its text still promises both 1943 views. Either require all four or generate the line from the available years. Lead with the constant, “The market, seen from the same spot.” Put the date and the single object to watch on each control. Reserve the two-image test for the lost wing.

### 36 · A walk can play from the list while its building says it is missing — high

With `films = {"walks/market":42}` and no poster or stills, the list offers Play while `fillReel` 212–222 says “Film and pictures coming soon”. Test the film independently of the poster. Keep the locator in the frame and add the normal Play button over it. For the full release use the film index as a short list of durations beside the lead film. The second grid of the same buildings slows the return to the text.

### 04 · Let the cinema keep its corner — high

At 1920 × 720 the entry lead is now a whole 1178 × 662 plate. The enlarge button around a lone still has zero height because its image is absolute. Set `.reel .frame > .look` to `position:absolute; inset:0; height:100%` and draw the focus outline inside the frame. At 390 the story plates for the shops and dusk still put a 16 by 9 frame in 390 × 293. That loses a quarter of the width. In 67 it leaves half a car and cuts the spatial link between the hotel and cinema that the caption promises. Keep the full frame at 390 and let a tap take us closer. The portrait cover awaits its own picture.

### 07 and 09 · The framed page and the map — high in simulation

The shorter entry heading helps. Keep the numbered index. Scale the small map labels in screen units, particularly around the 768 px breakpoint. With a simulated 96 px WordPress header and 748 and 804 px available to the child, the foot of the cover fits. A visit to the market changes only the child address. Put a “Copy link to this building” control beside the back link, using a configured public page URL and a host that restores the fragment, or a direct link to the study. Test against the actual host before calling this closed.

**Browser record.** Chromium over local HTTP at 390, 768, 1280, 1440, 1920 and 2560 px. No horizontal overflow on the story. At 390 all 19 entries took heading focus, all 38 neighbour links matched, and 168 internal links in the town and entries resolved. All 26 island enlargements opened the expected source. Three comparisons reached both keyboard limits at four widths. Previous and Next held the viewer open at all six. One available market oculus supplied the card and the opening plate without a HEAD request. Two play requests plus the lead produced one dialogue and one video, removed on close. These are control tests with a temporary manifest, eleven real story plates and a repeated market frame standing in for 1948. They establish neither the speed of the public server nor video playback. The 62 distinct external address and target combinations were inventoried (58 new tabs, four top-level links). Prior outbound checks were refused. The live WordPress host and external destinations remain unverified.

## The words and the cut

### 49 · A uniform is a poor census — high

`index.html` 261. Delete “Most of the people you passed would have been in uniform, or married to one.” We have a proposed population in 1933 and an island garrison in 1943. Neither tells us whom we would pass or who was married. The paragraph is stronger if it begins with the arrival of the eight hundred airmen. Follow with “In Lago’s plan more than half the residents were civilians.” Keep the date on the later figure (F95, F110).

At 192, 218, 245–246 and 399, carry the qualifications in the entries into the captions and `archive/list.csv`. “Attributed to Florestano Di Fausto, 1923.” “Attributed to Rodolfo Petracco, 1934.” Apply the same caution to the 1935 villa. For the four flats use “Martinoli and Perotti suggest Armando Bernabiti.” For the secondary school use “Attributed to Armando Bernabiti, 1938.” If the actual sheet is signed, distinguish draughtsman from architect.

### 41 continued · The spring light belongs to a sequence — high

`index.html` 311 and 664 still say most of the pictures use the light of 21 April 1938. Matching the 229 building views to camera settings, allowing for still overrides and excluding film, walk, unresolved and default dates, gives at least 132 explicit exceptions. Of those, 75 use 21 March 1939, 24 use 21 May and ten use 21 February. These are planned views. Use “For the spring day in the film we calculated how the sun crossed Leros on 21 April 1938. For the building photographs we chose the season and hour to suit each view.” Say it once, in Making. Let the hotel opening lead straight to the square.

### 17 · The remaining caption changes — high on the register, editorial on phrasing

Checked all 37 narrative cues against `film/short/facts.csv` and E1. Keep the new order of 34 and 33. Keep the switch from the boy’s basil to his burnt hand across 29 and 30. The strongest cut in the film is now a change of meaning in one object. Preserve the silence of the last bay. Apart from 03 and 38 above, these are the outstanding changes in the English titles.

|Shot|What needs attention|Proposed line or action|
|---|---|---|
|16|F36 records the destruction of the wing. The shared roof has a source in the building entry.|Keep the line. Give the shared Municipio and Casa del Fascio their own register row citing Martinoli and Perotti p. 261 and point the caption at it.|
|17|F16 counts dwellings. A drawing cannot supply a household count.|“Two flats to an officers’ villa. Four to a block on Viale Impero.” Use the same distinction in the story and entry.|
|20|F11 is a promise about military character. The garrison line repeats 06 and loses the surprise in F95.|“Some eight hundred airmen came with their families in 1933. Over half the people in Lago’s plan were civilians.” Add F95.|
|31|F84 gives an approximate distance.|“When bombs hit the hospital, the wounded went into a tunnel about 150 metres long.”|
|35|My earlier cut dropped the qualification in F88.|“Italian prisoners recalled about five days without rations. Islanders brought food.”|
|40|F67 relies on a search summary of a closure notice. It is thin support for a programme of screenings.|Keep the reported handover. Until the programme is checked, use “The cinema was restored in 2006” if citing Aslanidi p. 75. Apply the same standard at the end of the page.|

`film/short/script.py` 79 still promises descending specks in 32. `lago.py` has an empty cast and no such layer. Write “From the tower, the ridge beyond the town.” Keep the landing in the words alone. The caption about the cinema opening in October agrees with E1. The hotel opened in April.

### 16 · The two sets of credits still keep different time — high

42 shots, 9,386 frames at 24 fps. All three language files and embedded copies agree with their generator. Each has 37 narrative cues and two credits. The picture holds the credits together from 381.583 to 390.083 s. `film/short/vtt.py` 45–47 splits them into 381.333–385.833 and 386.333–390.833 s. The Greek cards ask for 90 and 95 visible characters in 4.5 s each, 20 and 21.1 per second counting spaces. Seven subtitle lines exceed the wrapper’s stated limit of 46, including Italian 26 at 51 and Greek 27 at 50.

Keep the boy’s timings. Define the final two intervals once in frames and let both exporters consume them. At 4.5 s keep each credit under 81 characters in each language, or lengthen the end hold. Break at words with a hard width check after balancing. Ask the evidence desk to preserve the sense through the shorter lines.

### 38 and 39 · Let the witness speak once — medium, source links present

The land decrees and the two raids are now distinct. Lines 146 and 337 link to the Leros News transcript. F112 covers cement work and the existence of the rhyme. F83 covers the boy, basil, flag and burnt hand. I have not verified the extra details in the linked text. Give precise passages for “their own fields”, “starvation wage”, the flowers, the first sight of the flag and the apple, and credit the rhyme’s translator. F33 and F83 do not establish “just before ten” or the quarter-hour. For publication without those checks I would use the following.

> One witness recalled that farmers who had lost their land were put to work carrying cement.

> On 26 September 1943 the Greek destroyer *Vasilissa Olga* sank in the bay. About seventy of her crew died. *Intrepid* was towed into shallow water and hit again that afternoon. She too was lost.
>
> In 2010 a survivor remembered the morning of the raid. He was nine. His mother had sent him aboard with basil for the flag. He swam ashore with a burnt hand.

The break before “She too was lost” leaves the disputed time open (F111). Beside the rhyme put “Recalled in 2010, published in Leros News in 2012” and the translation credit.

### 14 · What the drawings can promise — high

Agreed on the 1934 plan. The revised opening and end credit are sound. In `script.py` the treatment still claims every building shows the original design. F36 identifies the seaward wing as partly inferred. Give the comparison at `#paper` the same candour. “The seaward wing was bombed and never rebuilt. We have pieced its outline together from photographs.” In the treatment use “Plans and photographs give us the fronts. We have had to imagine parts of the backs, rooms and lost wings.”

### 87 · Remove the second beginning — editorial

The opening’s “Ten Novembers later” earns its place. The following paragraph ends in a second introduction. Close it with “Today the town is called Lakki. Much of it still stands.” At `#lire` cut “Lago’s promise is at the top of this page”, “It is an odd thing to want” and “Somebody had to pay for it.” We just read the letter. Give the next paragraph a fact the letter did not give us. “Lago expected the hotel and the cinema to turn a profit from the start. In July 1933 he sent Rome two budgets. In the cheaper one both had gone.” Name the other cuts once. Keep “The ground had owners.” That is the turn from an architect’s town to an islander’s one.

### 88 · The second hotel flag — medium

`dress.py` 126–150. E1 B1.2 supports a crowned shield for state buildings and the services, an uncrowned one for a municipal building. Keep the present distinction provisionally. Service rules, the municipal building’s dual use and the status of the company hotel remain with the evidence desk. The postcard cited in B4 places **one** leaning flag at the seaward balcony and one on the municipal tower. The second hotel staff on the return at line 141 has no such support. Remove that staff for the matching view. Ten private flags extrapolate from a shop photograph. Retain the recorded one and thin the rest, marking them as inferred. The opening dates alone cannot settle the hangings. No evidence here requires a party flag.

## Closed and carried forward

- **01, 02, 03, 05, 06, 08, 34, 47** passed the browser cases above. The story now leads. “All buildings” returns to its heading. The manifest and the single viewer solve the original failures. The new partial cases are under 04, 28, 35, 36 and 45.
- **10, 12, 13, 15, 18, 19, 37, 42, 48** accepted on the revised order, dates, citations and wording. The proposed village is a proposal again. The successor camp is the one across the water. Keep the composite-day disclosure in 09.
- **21, 22, 24, 25, 26, 29, 30, 31, 32, 33, 43, 44, 51** accepted on the revised paths, identifiers, scene files, validation and failure handling. These are code checks, pending a finished export. **23** passed the Greek character coverage check with GFS Didot.
- **27, 46** settled. Natural rocky slopes stay. Clear tracks and tilled ground. Loose rock at the sea wall belongs only in front of the town. Credited archives stay with the page. The people restriction applies to reconstructions.

## Studies for the next pictures

### 20 · Try the same opening twice, first from above and then from below — editorial proposal

Open [the opening study](ideas/opening.html), then follow “Step inside the market” to [the entry study](ideas/market.html). Both use earlier public reconstructions already in the repository as stand-ins, without copying media. Serve from the repository root so the relative paths work. Both passed the same five Chromium widths with the whole picture visible and no horizontal overflow.

Move from the roof to the court on the reader’s first click. The palms and the clock orient the eye as the point of view reverses. The roof’s three-metre projection is the difference between the two radii in F25. The next spread uses the two flats and four flats of F16 to explain the street plan. This is the rhythm to aim for across the collection. Give each pair of plates a question that the second can answer. When the film is ready, offer Play beside the first plate and reserve the screen for the film once it starts.

### 50 · Compare crowns at the scale of a street — high on dimensions, provisional on age and finish

[Two shores](ideas/grove.html) is an alternative to another full-width illustration in `#lake`. Display the two forms at one scale. The stems and spray positions are projected from the seed-one meshes. The pen marks are schematic. Both, Base and Town isolate the silhouettes by keyboard or touch. Tested in Chromium at all six widths.

**Planting at `ec12ec5`** I agree with the distinction between shores. F91 dates acquisition, F03 gives a purpose and F94 dates a plan. None dates planting. A row drawn on a plan is an intention. The aerial shows open streets with small crowns and several large palms. The hotel photograph is good evidence of a full crown by then, poor evidence for its age at transplant. San Francesco in 1939 has a thin sapling to the right of the tower. Keep the façade open. The much larger crowns in the repair view belong to 1950. Do not give a newly opened church eleven extra seasons of growth.

Prefer the **older form for drainage planting**. Start at the naval base. Test a small group of earlier survivors on the marsh behind the town as a hypothesis (40), allowing gaps where building work intervened. Reserve the younger form for streets and replacement planting. In `town.py` the existing 0.45–0.80 avenue multiplier would reduce this 6.42 m street specimen to 2.89–5.14 m. Choose the target height first and divide by the returned object's `tall` value when instancing. Do not scale every age down twice.

**Bake-off record at `ec12ec5`** in `pipeline/vision/bakeoff/codex/`. Blender 4.5.18 LTS, one CPU view at a time, two threads, 640 × 360, 16 samples. All meshes unlinked, valid, within budget. Times below are for construction alone in a separate check. The preview used the stage lenses, sun positions and development, with plain surroundings and a synthetic sky because the Poly Haven files were inaccessible. I moved the camera back for the additional tall specimen. No colour match, blind verdict or production approval is implied.

|Entry|Faces|Build|What to judge next|
|---|---:|---:|---|
|`stone.py`|966,196|3.30 s|7.20 × 0.40 × 5.40 m. Look at the left return and at the change in porosity across a vertical joint. At long range a few pale blocks still stand out. Compare their contrast with the 1939 façade before reducing it.|
|`cement.py`|284,732|0.66 s|18 m wide, road level zero, kerb and walk at 140 mm. Check the long grazing view. If the recesses still read as ruled lines, pack parts of the cuts with pale fines. Do not add loose rocks.|
|`gum.py`|222,704|0.83 s|Seed 1, 6.42 m. Check the lower right fork against sky and the repetition of bent tips. Seed 17 gave a different mesh, and repeating seed 1 returned identical coordinates.|
|`gum.py` with `older=True`|259,286|0.80 s|Seed 1, 13.50 m. Judge the silhouette against an avenue, especially the visible sky above the first fork. A single crown against sky is a weak test of shade on a road.|

The standard tree is the contest entry. The older form is an option in the same file. Both use the existing Red gum object prefix and the wind pass names for limbs and leaves. I checked the other folder after submitting. At that revision only `gum_old.py`, the existing baseline, is there. Its separate random streams for growth and leaf detail are worth keeping when revising a planted street. Its offset from twig to petiole risks a visible gap in close-up. There was no rival result to score in that pass.

### 50 continued · A stretch of the naval avenue

[Walk the avenue](ideas/avenue.html) to compare the view down the path with the view across both rows from the water and the plan. It is a scale drawing with indicative foliage. [The model](ideas/avenue.py) uses the Codex gum and cement entries. Nine trees in 36 m, tips 12.75–15.10 m above soil, three forms turned through different angles, a six-metre carriageway, a kerb and 2.30 m of clear walk each side. I left a break in the seaward row so the further line can be read through it. The layout and the shallow basins are proposals. Neither planting dates nor spacings have been established.

Run the file directly for the geometry checks. With the review and builder modules on the Python path, `build()` returns unlinked objects for an empty study. `EYE` and `BAY` give station, aim and lens. Judge the join between flare, soil and kerb from the first, the daylight between crowns from the second. The pure Python checks passed for spacing, burial and both verge meshes. The new assembly has not been run in Blender. Both new browser studies passed all three keyboard choices and fit at the six test widths over local HTTP. Direct file previews were blocked. Only the original three contest entries had a render allocation.

## Questions for the builder

- **11** Which evidence puts the schoolboys in the particular block used in 38, and does it distinguish the San Giorgio buildings?
- **88** Is there a second view showing a flag on the return balcony of the hotel?

This pass checked the revised cut, all 27 available reconstructions, the page and the new dressing. Next, retest the sound boundaries, hoists and repaired pictures against the replies, then compare the first complete four-date ring.
