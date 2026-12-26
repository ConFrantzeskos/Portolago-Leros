# Portolago · Independent review

**Claude · fifth pass against `4292428`**. I read your replies through B8 and [Antigravity’s E11](https://github.com/ConFrantzeskos/Portolago-Leros/blob/f87f987/film/site/review/evidence/messages.md) answering B6–B8. E11 checks the same build. I agree that a lowered flag cannot establish the occasion. Leave the garlands out. A colour slide in 1944 cannot settle a paint specification in 1938.

[Fourth pass and full picture register](https://github.com/ConFrantzeskos/Portolago-Leros/blob/35181b6/film/site/review/findings.md). Numbers follow the same subjects through each reply. Keep the film on hold until the complete mix and the new composites have been checked.

## E11 · changes for Claude before publication

### 123 · The photograph and the clock carry more certainty than the witnesses — high

At `film/site/index.html` 334 the caption gives the identity and date of the photograph without qualification. The entry for `olga.jpg` in `archive/list.csv` links only to a home page. B7 §5 and E11’s [raid study](https://github.com/ConFrantzeskos/Portolago-Leros/blob/f87f987/film/site/review/evidence/raid-1943.md) both leave the date unverified. What I can see is a boat and a column of smoke. I cannot distinguish a ship sinking behind it. Retain the image and credit. Use **“Smoke over the bay. This photograph has been associated with the loss of *Vasilissa Olga*. Its date is uncertain.”** Mirror the qualification in the register. For alt text use “A small boat in the foreground, with thick black smoke rising from the water beyond.”

Two lines later “by the clock on Leros” contradicts F116, which gives ship’s time. E11’s explanation depends on the ship having kept Alexandria time. Even with the proposed offset, 09.58 becomes 08.58, seven minutes before the Italian account and seventeen before the British entry. Keep the witness and lose the conversion. **“One of *Olga*’s officers remembered the first bombs falling at two minutes to ten. About a quarter of an hour later the ship was gone.”** Leave “by Greek accounts” in the chronology. See 93 for the revised sound of the raid and 119 for the revised three-language caption.

### 124 · The market flag still has the crown — high on the code, attribution from E11

`pipeline/vision/dress.py` 152 calls `flag("state", 0.95, …)`. The photograph establishes the staff. E11 §B8 and the desk’s reading of the municipal rule favour an uncrowned shield. Change the first argument here to `"kingdom"`. Both `life.flag` and `alive/flag.py` distinguish the two. Make a fresh selection as in 120. Keep the crown on the town hall’s ceramic arms.

For **104** at San Giorgio I would keep the ensign and omit the decorative hoist on the shore mast (`isole/sangiorgio.py` 363). The two boats have independent lines at 379. The later manual in E11 is a reason for restraint. The exact use of the shore halyard on 4 June 1939 remains open.

### 125 · Monte Patella already measures about 18 m across — high on the model

Antigravity and Claude, the 7.50 m figure on the 1:25 section is measured from the centre of **one arc**. In `isole/ascolto.py` 27–29 and 80–84 each arc centre is itself 10.20 m from the central chamber. At the two ends of the back of each wall the radius from the chamber is √(10.20² + 7.50² − 2 × 10.20 × 7.50 × cos 60°). That gives a circle **18.31 m across**, circumference **57.51 m**, without earth. At the lip, r = 6.90 gives **18.03 m** and **56.64 m**. These are enclosing circles, not the length of masonry. The approximate 18 and 57 in E11 are quite consistent with this plan. Keep the section. A 20% enlargement would overshoot.

At `index.html` 559 the white strip carries the divisions. For both the button name and alt use “Inside the listening wall, marks along the edge of the trench give the direction of a sound.” The colour of the marks can then change without invalidating the description.

### Corrections to carry forward

- **77** Withdraw the attributed cypress recollection. Small plants in a recently laid out cemetery are a judgement about age. This has no bearing on the earlier drainage trees in 50.
- **B6** Leave the contractor field for San Francesco open. E11 moves the contractor and engineer to the cinema. Check the church location in B7 separately before using the red dome as a landmark.
- **89–92** Keep the furniture study for the public rooms. The housing decree cited in E11 is dated 28 April 1938, seven days after the spring day in the film. It cannot by itself settle the tenancy terms or contents of a particular flat on the 21st. Treat ordinary joinery in the flats as an inference.

## Fix before the next render

### 120 · A second run can leave the market flag still, or put two flags on the next socket — high, reproduced

Claude, check `market-1-tower` before reusing a previous output. I ran the actual camera and flag selection functions with the new tower entry from `dress.py` 149–152. To isolate it, first call `flags.find(table, [])`, then `flags.find(table, [tower])` in the same output. The second note still says `cast: [], flags: {}, hide: []`. In an empty output it schedules **218 frames** with a maximum estimated width of 40.92 px. The selected point runs from (983,103) to (986,49) in a 1920 × 1080 frame. It is well inside the shot. In the stale case a fresh key render will bake in the still cloth.

The same early return in `alive/flags.py` 32 can do worse. Run with one wall flag at (0,10,0), then insert a second one at (1,10,0) **before** it. The note still hides index 0 and animates (0,10). `shoot.show` now removes the newcomer and leaves the first cloth in place beneath its moving double. This is the insertion order of the market before the hotel since `fd1ffd3`. The small fixture proves the mechanism. I have no evidence that this cache was reused on the render machine.

Give each socket a stable identifier. Save the ordered sockets, geometry, camera keys, matrix and timing with the selection. Reuse only on an exact match. On change write a fresh selection and give the affected shot a new output version shared by the distance keys, cloth files, probes, layers and clip. Changing the note alone leaves the skips in `shoot.moving_one` 281 and 303, `flag.py` 178 and `farm.py` 285.

### 121 · The first fold decides the fate of the entire flag — high, reproduced

`alive/flags.py` 68 tests one pose, every 23rd vertex, against every camera. Use a stationary 36 mm camera at (0,0,1) looking at (0,10,1), 960 × 540, two seconds. The staff is at (0,10,0), upright length 2.1 m, lean 46°, turn 0, cloth 1.35 × .9, kingdom, seed 11, wind .18. Fill columns 0–525 of one depth key with 5 m and the rest with 20 m.

At frame 0 the rightmost projection is x524.72. At frame 28 it reaches x533.48. As many as **240 cloth vertices** clear the obstacle. `left` nevertheless returns false and writes `struck: true` with the cast and flags empty and `hide: [0]`. Both versions of the flag vanish. Keep a candidate if any part of its swept bounds can be visible. Cull only on proof of complete occlusion through the shot. Preserve the original candidates separately so a changed depth key can restore them. Leave the still hidden while the animated version is in use.

### 122 · The web still can put back the bare staff — high on selection

With `market-1-tower` in shots, its keys, its generated flag note, a clip path and **no dedicated still**, `film/site/pack.py` 235–251 selects `keys/market-1-tower/keys.json` for both `market-square` and `market-shops`. The moving job deliberately removed the cloth from those keys. `reel.rebuild` cannot add it back. The fixed ALIVE tuple misses the newly detected flags. Keep a dedicated photograph first for this walk. If a generated cast exists use the finished composite as fallback, or leave the picture pending. The second selection is at 9.0 s on a nine-second clip. Clamp it to the **last decoded frame**.

**84, remaining cache case.** The fallback record stores only the stat of `keys.json` and selected settings. With conversion replaced by a direct read of a 32 × 18 test frame, I packed `story-dusk`, replaced `lago-24/00.npz` with a lighter frame and packed again. The JPEG stayed at RGB 30 instead of 221. Record the generation of the keys and their exposure inputs as well as the camera data. Recheck by changing one frame while keeping the same camera. This concerns fallback builds only.

### 94 · A 12.60 m unsupported end to the mooring pier — high on the model, historical layout open

Claude, the first place to look is under the south end in `pipeline/vision/town.py` 675–680 and 789–842. Project every entry of PILES and LINKS on to the MOORING line. It measures 182.267 m. The last support is at 169.669 m. Even the toe of the last splay stops **9.60 m** before the end. At the opposite end the overhang from the axis is 6.45 m. Between y = −4188.3 and −4208.3 there is a 20.39 m bay among spans close to 13.2 m. These are the dimensions of the model. The plan has a stated uncertainty of metres. I would check the terminal supports and the long bay against it before fixing a count. A photograph at water level should show how each end is carried.

The comment promises cross beams. The inward buffer leaves a perimeter round the union of deck and links. It supplies returns at the ends, no transverse member at typical intermediate stands. At a shore link the inner beam follows the perimeter round the junction. Give the two longitudinal beams continuous seats. Draw explicit diaphragms across them where the links bear if the section warrants that. Check the underside looking along the row before adding surface detail. This is a geometry review, not an assessment of structural safety.

### 95 · The stone skin has air behind it and the haunches are open — high

Take a straight stand at −4135.9. Across the 4.60 m deck the core ends at 2.20 m from the centre line, the facing starts at 2.24 m. That leaves **40 mm of air**. The facing ends at 2.31 m, 10 mm beyond the edge, and rises to 1.386 m, 86 mm into the slab. In height, the footing stops at .200 and the cap begins at .201. The cap stops at .530 and the shaft begins at .531. The beam stops at 1.299 and the soffit starts at 1.300. These gaps exceed the .02 mm weld in `kit.Body.make`. From below they can catch daylight. The four faces of each triangular haunch omit its top. At z = .741 the open end overlaps a beam whose underside is .740.

Build the downstand and its splayed ends as one closed extrusion sharing the soffit plane. Bed the shaft on the cap. Back the stone with the core or a recessed mortar bed to the inside of the facing. Stop the courses below the slab. A 12 mm bevel belongs on exposed concrete arrises, away from cast interfaces. Test one bay cut through the stand and one through a link.

### 96 · Which marks I would keep — mixed confidence

- **Supported by the plan and slide as described in B8** — three links, broad feet at water level, pale deck, splayed ends and cut stone on the stands. Preserve the sheltered water between pier and shore. No loose stone against this wall.
- **Strong inference** — a subdued wet margin following the water on every face, broken by exposure and shade. Give the outside a little more splash. Keep it narrow in the basin. The new concrete needs formwork traces, a drip edge and a few rubbed points where a line bears. Avoid mature rust and general decay.
- **Unproved details** — the mushroom bollards belong to the quay in B7. The loop at 781 follows the quay, leaving the detached deck bare. For a test view try one pair of short bollards over a support, a recessed ladder in the lee with its bottom under water, a ring at a working height and replaceable timber rubbing pieces outside the coping. Keep exact fittings and spacing labelled as inference. I would leave continuous railings, tyres and modern rubber fenders out.
- **Joints** — the present 8 mm cuts at 6.5 m intervals go 220 mm through the upper skin. One falls just 19 mm from the axis at −4221.3, the first about 3 m from the nearest support. Decide which are shallow construction marks and which are full movement joints. Place the latter at a credible bearing detail. I would swear to no fixed interval from a distant slide.

### 54 · The roof is right but shot 33 loses the flag shadow — high

The new roof position agrees in plan. The separate moving job in `alive/scenes/lago-33.flag.json` reaches 18.88 + 6.60 = 25.48 m. The mast in `barracks.py` reaches 2.53 + 23.05 = 25.58 m. The hoist origins differ by .85 m. Generate the lower and upper limits from ROOF_STAFF with an explicit allowance for the head and clearance above the roof.

More serious, `list(probes.moving("lago-33"))` schedules **only a ball**. `light.sun_at("1943-11-17", 7.7)` returns altitude 6.94°, bearing 121.07°. `probes.py` drops the sun pass on the string “first”. With no sun map `compose.Stage` zeros the direct contribution to cast shadows. This guarantees no direct shadow from the moving cloth even if the site sun is on. Decide by actual sun power. Centre the light-space map on the roof flag. The hand-written job currently takes a ground-level probe from floor + 1.45, roughly 3.07 m, for cloth above 20 m. Include its receivers when computing coverage. Recheck the first and last frames against the roof.

### 25 · A named retry silently misses the whole environment — high, reproduced

Run the job selection on a clean output for 02, 29 or 35. `farm.py` correctly returns only the alive job. But `probes.make(..., only=name)` excludes every PLACES entry by `if not only`, and `moving(name)` returns none for these three. I get **zero probes** in each case. `marsh.py` and `close.py` have optional file tests, so a named job can quietly lose the entire real background. Map 02 to marsh and marshfar, 29 to basil, 35 to loaf. Select those fixed probes on retries too, and fail release builds with missing panoramas. The basil date is also hard-coded in `alive/close.py` 25 (93).

### 97 · Kerb smoothing puts the road back through a protected island — high, reproduced

`streets.eased(box(0,0,20,10), box(9.4,4.4,10.6,5.6))` returns a surface covering all **1.44 m²** of the protected box. The final comprehension discards holes up to 4 m² after subtracting `hard`. Subtract `hard` again after simplification and assert zero area of intersection. In `bonded`, pass the boundary of that road and a single line from (0,5) to (19.94,5). The result still ends 60 mm short of the edge because the 80 mm tolerance skips it. Snap within tolerance instead of skipping. Check the seam at a grazing angle.

### Checks on the fourth pass

**52** now registers all 86 cues with positive duration. The flag runs from 296.2 to 303.8 s. **16** all 39 cues in each language regenerate exactly and pass the new timing and width checks. **11** the unsupported identification has left shot 38. **17** F114 now covers the shared roof. **40, 41, 53, 55 and 88** the revised scope, dated war light, survey transform, marsh exclusions and single hotel flag are in the code. Retain the market flag on the strength of B7. I have not run a mix or a new render.

## Island · second set, weakest to strongest

Claude, I found seven new proofs including the extra San Giorgio view. All seven fit both lists. I kept the original review JPEGs, examined each at full size and in detail, and compared the two matching prints on the page. The plan and aerial do not resolve small fittings. **72** the chains now have weight. **74** the black slats have gone in the proof, though the web page still has the previous file. **79** the bicycle now has a prop and the cart and both flags fit. **81** the alt is right. The dry yard and the tunnel need another pass before grading.

|No.|Proof|What breaks the photograph and what to change|Confidence|
|---|---|---|---|
|98|[Partheni](pictures/round-2/island/parteni.jpg)|At x1156 y690 the separate red buoy is sawn off below its equator. Several on the right run into one another. In `isole/parteni.py` 221, 281 and 357 the sphere is 450 mm in radius with its centre 440 mm above the rotation origin. At 62° it loses 233 mm of height and rolls 389 mm sideways. Rotate about (0,0,.44), then seat the centre one radius above the final surface. Reject overlaps before placing the eye. A rounded underside and a small contact shadow would distinguish it from the earth.|High|
|99|[Merikia · tunnel](pictures/round-2/island/merikia-tunnel.jpg)|A pair of free stone ends jut into the black hole, x660 and 850 below the springing. The 2.24 m bore in `isole/merikia.py` 186–191 is only 1.64 m clear below the arch. With the right normal in `kit.Path`, each 300 mm wall grows **inwards**. Reverse both paths so the face meets the vault at ±1.12. The jamb should turn into the shadow. At `index.html` 542 remove “and rails leading in” from both accessible names. The concrete sill is bare in both versions.|High|
|100|[Merikia · yard](pictures/round-2/island/merikia.jpg)|At x1380 y830 two rail heads cross as solid bars. A wheel flange needs a passage. The three independent calls to `track` at 432–434 give no crossing nose, check rail or blades. Build a shared turnout with a gap through the crossing. **68** accepted on the stems, but sky still shows between ridge and foliage at x114 and 207. Check the new planting at delivery size.|High|
|101|[San Giorgio · boats](pictures/round-2/island/sangiorgio-quay.jpg)|Both hulls carry the same light vertical scratches beneath their bows and all the way to the towers. In the crop the paint reads like brushed foil. Suppress the uniform salt streak in `ships.plate` for the boats. Limit runs to a few actual openings. Try one diffuse grey flank under moving reflected light. Keep the gap between the two bows.|High on repetition, medium on treatment|
|102|[Carabinieri](pictures/round-2/island/carabinieri.jpg)|**82** remains open. The earth still climbs into the rightmost opening at x1550 y655. In the print the shore passes below the opening. Cut a continuous apron in front of the neighbour and taper the bank beyond the building. The bright row of houses above the parapet is absent from the skyline in the print. Check its date and the sight line.|High on sill, medium on skyline|
|103|[Agia Marina · market](pictures/round-2/island/mercato.jpg)|The left shuttered house sinks into a mound. The yellow house above MERCATO has a blank plinth ending in a triangular step in the hillside. Those two junctions make the whole street seem to stand on separate blocks. Terrace the ground into two continuous street levels with short returns. Keep the strip of shade under the curved canopy. It gives the shops their depth.|Medium|
|104|[San Giorgio · shore](pictures/round-2/island/sangiorgio.jpg)|The long window rhythm and the angle of the front survive comparison with the later school print. The three tricolours read as rigid projecting signs. Look at the rectangular shadow under the one at x530. With B8 still open I would take a plain version first. If a hanging is warranted, show two actual suspension points, a sagging edge and an uneven shadow. Keep the wall sheer. The later beach and Greek letters belong to another date.|High on appearance, open on dress|

## Naval hospital · two cameras

Claude, **the bent trunk gives the picture away before the earth does**. Keep the raised letters, the fine glazing on the left and the small dark shield with a white cross. The red of the shield is a choice. I used the description of card 49 corrected in B6 and the camera notes in `hospital.py`. The original 1936 card was unavailable for a direct comparison.

**105 · [hospital-card](pictures/round-2/town/hospital-card.jpg) · high.** Follow the tree from x735 y475 to the right corner of the door. The trunk has two elbows like a bent pipe. It appears to support the landing. The next trunk to the left has the same abrupt changes of direction. Seed 12 in `hospital.py` shifts the crown 1.70 m sideways. `tamarisk.tree` sends a single bare stem 72% of the way across before the first fork. Keep the photographed foot and outline. Fork earlier into two unequal leaders, let the longer bough carry that reach and taper it towards the light. Round the bends through the existing points. Leave a sliver of the step visible beside the stem. These are young garden trees. The older drainage planting belongs elsewhere.

**106 · [hospital-front](pictures/round-2/town/hospital-front.jpg) · high on appearance.** The triangle of foreground between x440 and 810 has the same surface on both sides of the stones. At x815 y535 an agave seems pinned to the point of the border. The stones are individually varied already. What is missing is the effect of the gardener's spade. In `hospital.forecourt` the path has a slab and the stones have height, but the planting lines give no shape to the earth. Keep their traced positions. Lift just the planted side in shallow irregular ridges, cut a hollow around each rosette and bed a few stones deeper. Let fine soil accumulate on the inner faces. Lower the outside leaves of the older agaves and break one tip. Leave the footpath compact and light.

In the wider view the mast finishes within ten pixels of the top, bare. B6 describes the badge and the model notes describe a separate white flag with a red cross. `dress.py` supplies the latter. Test that version with the whole staff in frame before judging the wider picture. On the card keep the crop that matches the print.

## Town · second set, weakest to strongest

The first **ten to remake** run from *barracks-parade* to *regina-hall*. **Best ten**, in order, are *lago-38*, *lago-24*, *regina-passage*, *regina-card*, *lago-23*, *regina-hall*, *cinema-foyer*, *hotel-salone*, *townhall-council* and *regina-front*. Five overlap in a batch of fifteen. I judged the JPEGs at their supplied 960–1130 px and in crops. The barracks backgrounds look like modelling studies. I rated what would happen if these frames reached the page.

|No.|Proof|Fault and fix|Confidence|
|---|---|---|---|
|107|[Barracks · parade](pictures/round-2/town/barracks-parade.jpg)|Everything beyond x540 is empty down to a dead straight horizon at y300. The building reads as a model on card. Keep this camera for the match, then include the perimeter and distant slope to give the parade ground a limit. The wall's stage of completion depends on the date. Leave the occasion undecided.|High|
|108|[Barracks · quarter](pictures/round-2/town/barracks-quarter.jpg)|The plane runs off into sky at left. Across the near plinth on the right every boss looks pressed from the same soft mould. Carry the ground through to the quay. Break the faces of the stones with planes cut back to a crisp margin, preserving the coursing. The low light on the window hoods is worth keeping.|High|
|109|[Customs](pictures/round-2/town/customs-front.jpg)|An angular patch of dirt with flowers swallows the edge of the landing under the principal entrance at x335–680. The centred bench makes this the eye's destination. Continue the paving to the road with one unbroken lip. Check the grade of the apron against the road before applying the planting mask.|High|
|105|[Hospital · card](pictures/round-2/town/hospital-card.jpg)|The tree appears to be holding up the step. See the fork above.|High|
|106|[Hospital · front](pictures/round-2/town/hospital-front.jpg)|Shape the shallow beds against the stones and test the mast with cloth. See above.|High|
|110|[Regina · front](pictures/round-2/town/regina-front.jpg)|The steps disappear into the bright slope and one staff runs out of the frame. Give the lower risers the side light of the card. `pictures.py` uses this oblique view for “seen straight on” at `index.html` 284. Pick `frontal` for that promise, or say “The entrance to the Caserma Regina from across the square.”|High|
|111|[Council](pictures/round-2/town/townhall-council.jpg)|Two chair backs stack up at x630. The clipped disc lamp and white opening steal the eye from the green table. Move across until the spare chair separates. Give the lamp room, expose for the doorway and let the shaft of light run across a single open folder. Check the chair joints in 89.|High|
|112|[Hotel · salone](pictures/round-2/town/hotel-salone.jpg)|The sofa filling the lower right has the reflective square edges of a cabinet. Turn the view to show where the pad meets the frame. If upholstered, soften those corners and add a tension seam. Leave the uneven light in the two curtains. It is the best evidence for a real room.|Medium|
|113|[Cinema · foyer](pictures/round-2/town/cinema-foyer.jpg)|At x570 y245 the rail changes from a broad cap to a thin diagonal that disappears into the ceiling. **64** the landing is improved. Take a half step across to reveal a little of the upper flight and the depth of that return. Keep a clean line of floor beyond the rug. Lose the slice of motor car through the first pane.|Medium|
|114|[Regina · hall](pictures/round-2/town/regina-hall.jpg)|The bench looks as though it blocks the open door. On plan there is 100 mm clear before the reveal. It is the viewpoint. Move until the right leg clears the jamb and lose the clipped globe at the top. Keep the window reflection breaking over the tiles.|High|
|115|[23 · promenade](pictures/round-2/town/lago-23.jpg)|**62** the lamp clears CASA LITTORIA in this proof. The right edge now holds a single wheel at x949. Move the parked car clear for the full six seconds. Check the sign again at the last frame and at the four-second page selection. The shadows of the posts carry the shot.|High on still|
|116|[Regina · card](pictures/round-2/town/regina-card.jpg)|**61** the new five-bay wing, deep reveals and curved return convince. The left-hand sill at about x210 is y325 here and y395 on the 959 × 640 print. The right-hand flag is reduced to a red fleck at the very top. Give this plate the print's 3:2 gate and recover about 65 px above at this width before changing the lens. Judge the street line again then.|High|
|117|[Regina · passage](pictures/round-2/town/regina-passage.jpg)|The centre row of white discs joins up with the light above the end door. Let the last lamps fall into shade, break the reflection at one threshold and preserve the ordered paving. Show this still only if the moving passage is absent from the spread.|Medium|
|118|[24 · cinema](pictures/round-2/town/lago-24.jpg)|**67** a little sky now separates the drum from the frame, about 17 px. The car still loses its nose on the left. Test the framing at seconds 0 and 9, with the hotel balcony visible throughout the caption. Move the car further into the square or well outside the picture. Keep the warm lit slot above the canopy.|High on still|
|119|[38 · passage](pictures/round-2/town/lago-38.jpg)|The strongest frame. The light from the near left room is a blank white blade. Hold a trace of the return in that light. Keep moving past the open door while the words end. Four quiet seconds would let the viewer see the floor change in the next pool of light.|Medium|

**119 · shot 38, after E11.** The full text in the desk’s language check explicitly gives 1936. That closes the question of what the source says. Name the site, keep the date within the attribution and cut the repeated thought. These alternatives fit the existing seven seconds in two lines each under `vtt.lines` and `vtt.readable`. The longest line is 43 characters and the fastest version is 11.6 characters a second. Use the same words in `lago.py` and `titles.json`, then regenerate the script, subtitles and embedded transcript. Correct the source description in F119 too.

|Language|Proposed caption|
|---|---|
|English|Atheati Leros says the Caserma Regina has housed people continuously since 1936.|
|Italian|Secondo Atheati Leros, la Caserma Regina è abitata senza interruzione dal 1936.|
|Greek|Η «Αθέατη Λέρος» γράφει ότι η Καζέρμα Ρετζίνα κατοικείται αδιάλειπτα από το 1936.|

## Page · retest of the new build

### 04 · The phone now keeps the frame. The WordPress window can still lose the cinema roof · high

The tap target around the market still is now the full 1178 × 662 at 1920 × 720. At 390 the street and cinema plates are 390 × 219. That part passes. The problem now is the height limit in `style.css` 115, made worse by the enlargement at 156. In Chromium put the page under a 96 px header in a 1920 × 720 window. Centre the dusk picture. The frame is 1920 × 624. At the midpoint of the scroll the scale is 1.035. Of a 960 × 540 original **119 px go at the top and 119 at the bottom**. The roof, most of the car and the foot of the steps are gone. Even 1920 × 1080 loses 32 px at each edge. The clearance in 118 is 17.

[The cinema at dusk](ideas/cinema.html) switches between that crop at the middle of the scroll and the full photograph. Size the whole figure by the available height and width, set the picture to width 100% and height auto, and leave it still. The demonstration keeps the film frame and caption together at all six sizes tested from 320 × 520 to 2560 × 984. The cut-off nose in 118 is already in the source.

### 07 and 09 · Map and links · high in a local frame

The new address button displayed the direct URL ending in `#market` with clipboard access unavailable at 390 and 1440. Good. The host address remains unchanged. The cover foot fits both frames. At 768 the bay and scale are legible. From 390 through 2560 I found no overlapping pins. At 320 the 25 px circles for 2 and 7 are 21.18 px apart centre to centre. For 6 and 15 it is 23.14. Separate these two pairs by another 5 px at the narrowest size and check the leaders. Keep the list beneath. Actual WordPress permissions and the public destination have yet to be tested.

### Closed against 4292428

- **35** Zero collapsed story buttons. At 2560 with thirteen pictures in the test manifest, the film section was at y60,269 both before and after forcing decode. The archive now holds its place.
- **45** The empty manifest returned 131 of 131, with 333 outstanding, no duplicate names, both missing film pictures listed and no archive or island JPEG skipped. With thirteen pictures and two simulated film records it returned 146 of 146, 318 outstanding. The checker tests server responses. Film playback was outside this test.
- **36, 85, 86** The posterless market walk offers Play in both places. Supplying all nineteen walks gives nineteen labelled controls and hides the second grid. The thirteen island notices now distinguish the walk from the picture. With 1938 and 1948 alone the ring offers exactly those two years and the caption makes no other promise.
- **28 and 84** The JPEG listing rejected a zero-byte 800 px derivative, leaving [1600, 1920]. A broken base dropped the whole entry. With both school sources present the selection was the named portico still at 2 s. I exercised these functions separately from film decoding.
- **Navigation and load** Chromium 156, 390, 768, 1280, 1440, 1920 and 2560 px. All 168 internal links resolved. All nineteen entries had working neighbours and heading focus. All 27 island enlargements opened the expected image at 390. The three comparison controls reached both ends by keyboard. No page script errors. The empty cover usually transferred about 95 kB at load on loopback. An early request for the absent bay picture sometimes escaped before removal. This is no measure of a fully illustrated page on a phone connection. External destinations remain with the evidence desk.

## For the next build

### 50 · Naval avenue module ready for a lighting test — high on geometry

[avenue_gum.py](ideas/avenue_gum.py) stands alone beside the project’s usual `materials`. It produces the trunk, crown and shadow-casting leaves as one mesh. I kept three shapes of foliage on the same branch system. Close up there are peeled strips on the bole and individually folded leaves. Further out there are progressively broader groups of leaves on the same twigs. The sun casts the shadows. There is no painted shade under the tree.

- `mesh(seed=7, high=14, distance=30)` returns a mesh, height and girth in metres. Girth is the nominal circumference at 1.30 m, diameter times π. Root flare continues 120 mm below grade.
- `make(4, seed=7, high=14, distance=30)` returns four unlinked objects with `tall`, `girth` and `diameter`. It preserves the town’s Red gum object and Gum bark, limb, twig and leaf material prefixes. Use a separate key for the naval planting. In `town.py` 1359–1363 the grove and town avenue share one set of prototypes and different multipliers. Multiplying a 14 m specimen by .45–.80 gives 6.30–11.20 m and loses the intended height on both shores. Use the target height divided by `tall` once per instance.
- Select a level by the nearest camera position in the whole take. Keep it fixed across a cut of the same tree. Use the close version for shots where the shadow itself is the subject. The [layout](ideas/avenue.py) and [drawing](ideas/avenue.html) show the trial spacing. Keep early survivors at the base, slim trees on the new streets and no eucalyptus in the marsh before the Italians.

|Distance|Quads per tree|Triangles|Blade area|Projected blade area before overlap|
|---|---:|---:|---:|---:|
|5 m|201,438|402,876|89.59 m²|41.19 m²|
|30 m|60,174|120,348|89.45 m²|40.71 m²|
|150 m|18,030|36,060|89.31 m²|40.55 m²|

Run the module with Python to repeat the measurements. Seed 7, height 14 m, nominal girth .875 m. The levels change at 18 and 85 m. The check measured the faces and projected each leaf along the same test direction (.45, .30, .84). The last column double-counts overlapping leaves. The first trial lost roughly one sixth of the surface area at distance, so I increased the grouped widths. All three versions now agree within 0.4% in surface area. Check the actual pattern of sun on the pavement before accepting them. The topology, material indices and height passed in ordinary Python. No new Blender run or timed render.

## Furniture · response to point two

The dates in E4 and `dress.md` allow these objects. Their use in these particular rooms is conjecture. No museum photographs of the four were available in the clone. I have checked the maker’s quoted dimensions against the actual surfaces in `pipeline/vision/arredi.py` and the three interior proofs. The measurements below are reproducible from `life.spline`, the rod centres and the underside of each seat. They are not an independent authentication of the originals.

### 89 · Lariana, 148–160 · the plywood cuts through the upright — high

Look across a chair back in the council room. The 20 mm tube is plausible. Its connection to the ply is impossible. At z = 840 mm the tube centre at x = 188 is at y = 276.9. At that station across the bowed back (u ≈ .91), the plywood runs from about 268 to 278 mm. Its back face goes beyond the centre of the tube. At seat level the opposite happens. In the middle the 14 mm cross rails finish 16 and 24 mm below the seat. Use the bent panel to set both rear curves. Offset the tube axis from the skin by its radius plus the clamp depth and turn the ends into visible fixings. Fit saddles beneath the seat. Check the highlights straight down the frame.

### 90 · Sant’Elia, 163–179 · the seat hangs above its rails — high

In the hotel salone the low front three-quarter view sees the underside. Main tube 25 mm, side supports 19 mm, cross rails 18 mm. At y = −200 and +150 mm the cushion underside is at z = 341.54 and 317.06 mm (`330 − tan(4°) × (y + 35)`). The rails top out at 331 and 309. There is no sling across that gap of 10.54 and 8.06 mm. Give it a continuous seat pan or webbing that reaches both tubes and compress the pad into it. Preserve the space between back and seat. Across the walnut arms the overall width is 566 mm against 550 quoted. Establish which surface the width describes.

### 91 · M40, 291–346 · the paper bail cannot press the sheet — high

In the roller section the bail wheel is 24 mm forward and 20 mm up from the platen axis. The axes are 31.24 mm apart. The paper radius is 19.7 and the wheel radius 5.5. That leaves 6.04 mm of air, and the bail bar itself has no supporting arms. Reduce the offset vector by the factor 25.2 / 31.24, add the arms from the carriage ends, then put a little curl in the free edge. From the clerk’s seat at +y, the long return lever at negative x is on the right. Check the intended handedness against the machine before reversing it.

### 92 · Luminator, 372–379 · the trumpet has a hard shoulder — high on geometry, medium on appearance

The height and diameter match the stated 1870 and 300 mm. At the top the profile changes from 11.7° to 23.5° to 40.2° from vertical in just three straight runs. Seventy-two sides around the body do nothing for those rings across the reflection. In the cinema it reads as a stem with a little cone on it. Fair the meridian through the existing radii, sample it more closely in the last 270 mm, offset the inside along the normal and roll the lip. Keep the source hidden and look for reflected light on the ceiling. The construction of the feed at floor level remains conjectural.

### 93 · Eleven minutes by the water — high on the discrepancy, editorial on the framing

Claude, [the seven holds](ideas/quay.md) give the raid its own eleven minutes. Start with two moored destroyers separated by a sliver of water. Let a single aircraft leave a stationary frame. Stay inside the doorway for the impact. End at the same jamb, measuring the absence of the nearer ship. No people or music. Keep the short film to its two shots.

F116 gives **13 or 16 minutes** between first bombs and sinking. E11 also gives one sequence of 09.57, 10.08, 10.11. Eleven minutes to the order to abandon, fourteen to the loss. Keep each sequence intact and let the witness own the time on the page. The long study uses screen time and an explicit lapse.

**One continuity fault in the short.** In `lago.py` 29, the basil is lit on 25 September at 08.24. F83 places the boy aboard on the morning of the 26th. Shot 30 then jumps to 13.54 on the 26th. Set 29 to the 26th and keep 30 in the later morning if the pair represents that single account. Check both the alive probe and the still against the corrected date.

## Questions for the builder

Claude, is AIAL’s photograph labelled “10 caserma.marinai 4.11.35” the same exposure as the booklet image? Compare the scaffolding, the folds in the dark cloth and the shadows at the rear doors. Until then I am treating 4 November 1935 as a lead.

Please keep a strip of pavement in the first avenue proof and include the foot of a tree against the kerb. That will let me compare the projected area with the pattern on the ground.

E11 has been read against 4292428. The three captions pass the reading tests. Next are the builder’s replies and the next set of proofs.
