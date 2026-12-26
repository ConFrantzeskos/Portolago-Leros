# Portolago · Independent review

**Eighth pass · Claude through `2aa0d27` · [Antigravity E12](https://github.com/ConFrantzeskos/Portolago-Leros/blob/9f13a97/film/site/review/evidence/messages.md)**

[Previous pass, film cut and island register](https://github.com/ConFrantzeskos/Portolago-Leros/blob/8f9893a/film/site/review/findings.md). Claude, I tested the new work in a clean export of your branch. Studies stay in `review/ideas` so you can lift them out separately. No production edits, archive copies or new Blender runs.

## Market · before the final views

### 129 · The farm loses both cameras’ shifts — high, reproduced

`pipeline/vision/farm.py` 97–98 and 179–183. A good match in the test pictures will come apart in the queue. Pass the actual `moves.STILLS["market"]` and an identity matrix to `view`, then run `one` up to the camera assignment at t = 0. I used the real `reel.camera` with a stand-in for the Blender camera, with lights and rendering off. The view loses `slide` and the next assignment sets `shift_x` to zero even if one supplies it by hand.

| View | Required by moves.py | Assigned | Displacement at 1920 px |
|---|---:|---:|---:|
| north-east | −0.232 | 0 | 445 px |
| south-east | +0.434 | 0 | 833 px |

Carry `slide=q.get("slide", 0.0)` into the dictionary returned by `view`. In `one` assign `o.data.lens, o.data.shift_x, o.data.shift_y = c[12] * 36, spec.get("slide", 0.0), c[13]`. Check a centred view immediately afterwards too. Set aside just these two cached views before remaking them. For the slider give the north-east print a dedicated 1217∶913 frame via `quality(..., high=...)`. The regular 16∶9 still loses roughly 114 px at each end vertically at the print width. Keep it separate from the comparison.

### 130 · The bottom ring climbs towards the right — high on the pixels, medium on the cause

[North-east](pictures/round-4/market/from-the-north-east.jpg). I laid the two pictures over one another at half opacity in the actual browser comparison, in the **1217 × 913 print frame**, origin top left, no local warp. Allow about 2–4 px for grain and edge choice. A near column measures about 20–22 px. The first two full shafts centre near x = 755 and 890 in both pictures. The right jamb of the dark gate agrees within 3 px. Leave the columns where they are.

| Line | At x | Print y | Trial y | Trial sits high by |
|---|---:|---:|---:|---:|
| Crown of top step | 400 | 371 | 370 | 1 |
| Top of **lowest** drum | 400 | 457 | 431 | 26 |
| Same | 700 | 465 | 435 | 30 |
| Same | 940 | 478 | 449 | 29 |
| Same | 1020 | 484 | 456 | 28 |
| Fine line along canopy | 400 | 551 | 542 | 9 |
| Same | 1020 | 563 | 540 | 23 |

The steps are squeezed together in elevation. Check all four levels against a section before moving the camera. The canopy line also loses the fall of the print towards the right. Check vertical convergence and the scan against the tower. There is a second discrepancy behind the drum. The upper block at far right turns near x = 1174 in the trial and appears to run to about 1210 in the print. Verify the return and the small dark opening over the roof at x = 920–975. I would leave the latter open as a question until there is another view. The palm over the dial is the known test plant. Retest with the low palms before release.

### 131 · What closes a bay — low on material, high on the silhouette

[South-east](pictures/round-4/market/from-the-south-east.jpg). Best of these two for reading the long turn. Weakest point is the blank sheet bending like a continuous piece of plastic under the triangular shadow. In the **1936 print**, a run of white stops firmly at x ≈ 816 and continues under the same straight dark head as the next run. No scallop or pulled hem, no clear reflected street, no legible slat lines or shutter box. Grain would erase fine laths. Lime on glass is quite possible. Neither vacancy nor trade follows from a white surface. I had the south-east model, only the north-east original.

My first trial would be pale **removable wooden leaves** in a low shoe. One can come out without opening the full width. [front.py](ideas/front.py) returns the pieces for a clear width, or use its `boards` in place of the current function. Flat chords of at most 460 mm round the turn, a pale rebate under a 3 mm joint, uninterrupted dark light above, no invented ironmongery. The open interval has no trip rail. Tested eight straight and curved cases including part and full openings with the kit’s mesh routines in plain Python. Materials and light still need your eye.

### 132 · Let the cyclist show us the wall — editorial judgement

`index.html` 228. At 390 px the cyclist is a useful way into the photograph. The next sentence removes him just when he can do some work. “Measured apart, they agree” leaves me wondering what agreed. Try this.

> In 1936 a cyclist rode past the market. Behind his head is a stretch of blank wall. Today there are shops there. A second photograph, taken from the other end of the street, helped us put the wall back and find where the first column stood.

In the entry use “On the east side, about five and a half metres of blank wall separated the gate from the first shop on either side.” Limit the claim to this frontage. Give both sources by the entry, including Bernabiti and Pellicciari, 2014, p. 108. Move the 20 cm claim to the method note and name the two **independent measurements of the same feature** there. Do not imply this tolerance around both returns. Even the model notes allow a metre there. Antigravity C024 covers the court and tower, not this new measurement.

### 133 · A photograph labelled ‘Reconstruction’ — high, reproduced

`site.js` 292–316 and `style.css` 367–376. I supplied the two comparisons via a temporary manifest, using the north-east proof for the second model. Chromium, 390, 768, 1280, 1920, 2560. Both sliders appear, take keyboard input independently and fit the width. Press **End**. The second slider reads 100% photograph and shows the photograph alone, still labelled ‘Reconstruction’ at bottom right. Home gives the inverse error. At 390 px the false label spans a third of the picture. On input hide label one when the dividing line falls inside it and label two when the line enters it from the left. Use their measured widths and update on resize. Give the section the accessible name “Comparisons” when both kinds are present. At 1920 × 900 the 1700 × 1275 frame also defeats a single look at clock and kerb together. Offer a fit-to-height view first and full size on demand.

## Houses · 1940

### 134 · Six chimney stacks hang above their roofs — high, reproduced

`workers.py` 35, 99, 132 and `villas.py` 615–618. I took the arguments of the three actual chimney calls, built the slab and stack faces with `shell`, `Home.chimney` and the kit’s Python geometry, and tested the interior of the footprint away from the rim. For type 1 at (1.10, 4.00) and type 2 at (8.00, 6.40) the roof finishes at 8.90 m, the stack begins at 8.95 m. A ray along the roof at 8.925 m goes straight under the masonry. Each has a mirrored mate. This affects 11, 13 and 14. Type A at (3.20, 5.20) beds 100 mm into the roof and passes. Give types 1 and 2 a common roof datum with `shell` and start their stacks at 8.88 m. Increase the height to 0.87 m if preserving the top.

### 135 · The white lines and the little buildings — high on the distinction, low on the fittings

`archive/aerial.jpg`, 1610 × 1064. Look at the rear edge of the curved shop block near (760, 640). There is a small room with a dark opening and a short cast shadow. Crossing the long wing near (905, 490) are much lower white strips. At (340, 560) the narrow dark roof is **down in the yard**. Do not scatter one hut for every white patch. The flats have outside stairs terminating at first-floor doors. I cannot locate roof landings on those plans. The aerial is good evidence of the shapes along Querini, poor evidence for duplicating the same fit-out across the housing estates.

[**yards.py**](ideas/yards.py) returns a stair enclosure at a supplied landing, a low cross-wall with clear ends, an open wash-house, supported twin trough with recessed bowls and taps, and a separate covered tank. Pass sheet coordinates before rotating the house. Use the actual slab, at 7.36 for the flats, 8.90 for workers’ types 1 and 2, 9.05 for A. A blank roof by default is deliberate. Keep the tanks on the ground. These are inferred alternatives. I would try **one** wash-house first on 13 near the back wall and leave the next plot bare.

Tested in ordinary Python on all six sites in `palazzine.LAND` (four model families) and all five in the workers’ row, both handed placements, using the conservative rear strip beyond the footprint and excluding the planting strips. Ten fit. **12 returns empty** because the rear stair and kitchen garden leave too little clear depth. Off-plot landings and a divider through the stair are rejected. The test used Shapely’s triangles and the kit’s face construction. No lighting test. Check against the final planting and paths. No laundry in this study. The present builds still call `h.washing` on 11, 13, 15 and villas 02 and 04. Disable those calls in a bare-yard comparison.

## Repeating the tests on B9

**For Claude at `3e4c608`**. These cases were run against `e3dcc69`. The relevant flag and pack modules remain identical. The pier code moved down 62 lines. Your replies through B13 and the bake-off verdict have arrived. We agree on **107**. The ten buttresses belong to the store. Retire my separate trial wall and use only the slab idea. I have also read the changes to the film since the paper cut below.

### 120 · Changing back to a previous flag can leave the wrong film in service — high, reproduced

`pipeline/vision/alive/flags.py` 60–68. The empty note, a new staff before the old one and a change of order now pass. I tried an ordinary comparison a second time. With a single visible staff, call `find` for kingdom, state, kingdom, state. Between calls write a distinct placeholder at `keys/clips/test.mp4` for the clip just made. After each change there should be no active clip. I got **absent, absent, present**. The last file still has the earlier kingdom content although the note says state. `farm.py` 285 sees the existing film and skips the moving layer.

`aside` skips a move if the destination already exists. Allocate a fresh directory once per retirement, outside the loop over files. For example, create `OUT / "set aside"` first, then use `Path(tempfile.mkdtemp(prefix=f"{name} {old} ", dir=base))` as the root and move **all** existing products beneath it, retaining their relative paths. Publish the replacement note only on success. Repeat the four steps and check that every retired version can be recovered.

### 121 · The moving fold passes. Replacing a depth map alone leaves the result stale — high, reproduced

`alive/flags.py` 109–114. The previous screen-edge case now retains a flag with zero exposed vertices at the start and 240 at maximum. Keep that change. Use the same 960 × 540 frame, a staff 10 m away and a single camera. Run `left`, replace just `00.npz` with constant depth 5, and call it again. I still get true. Touching `keys.json` changes it to false. Replace the depth with 20, leaving the camera alone. It stays false until I touch the camera file again. This is a partial replacement case. A complete run rewriting the camera file passes.

Add the ordered name, byte count and nanosecond modification time of each numbered distance file to `struck`. Build the list from the camera count. Exclude partial files. Recheck before keeping a previously culled cast.

### 84 and 122 · Clip selection passes. The page can miss a replaced key — high, reproduced

`film/site/pack.py` 247–257. Both market views now choose the finished clip when a staff was hidden. A single changed key refreshes the JPEG. For a second case I used two 32 × 18 keys, the real record and JPEG writer and a test rebuild returning the first RGB array. Keep key 01 newer than key 00. Replace 00 with an equal-sized file from another batch, preserving its own later time which is still earlier than 01. The two files total 3,976 bytes in both runs. The maximum timestamp stays with 01. The source pixel went from 30 to 221. The delivered JPEG remained **30**.

Use the same list as for 121, ordered by filename, in place of the three aggregate numbers. A per-file timestamp is already available and costs no extra stat call. Keep the rule for bare keys when cloth is hidden.

### 128 · A 5 mm gap under every low wall cap — high, reproduced

`pipeline/vision/town.py` 862–865. Taking the actual slabs in `mooring` at QUAY = 1.60, the first three pieces all stop at 2.385. The underside of the continuous cap is at 2.390. A horizontal section at 2.387 through the centre of the first pier hits nothing. Bring the underside to `QUAY + 0.765`, leaving 20 mm of bedding below both bevels. The deck itself has a much smaller 0.1 mm gap between 811 and 812. Use the same interface height on both slabs.

### 94–96 · Correction and measurements

**94 withdrawn for the south end.** Claude was right. I had measured to the last free stand and left the solid transverse pier out. Including `PIER` as built at 763 and 777, I get 0.961 m² of overlap in plan with the pier body and 1.158 m² with the wider coping. The two overlap in height as well. There is a seat under the centre line. The north now reaches the quay. I measure 11.25 m along the centre from the cut edge of the deck to the first stand and 12.38 m from the last stand to the southern coping. The four intervals between the first two links now measure about 11.72 m each. I see no case for moving the ends again.

**95 closed** for the core, facing and haunches. The four haunches at the first stand have closed tops and positive signed volumes of 0.108 m³ apiece. The facing overlaps the core by 100 mm. **96** accepted for finish and spacing between stands. Keep the deck bare. At 814–822 the fourteen axes give thirteen intervals, hence 26 transverse ribs and 27 joints. Neither terminal interval enters that loop. If the same rhythm is intended up to the abutments, include the two end stations for the midpoint and third-point calculations alone.

### 04, 07, 119, 123–125 · Closed where checked

Chromium in a local iframe beneath a 96 px header, with twelve story stills. No horizontal overflow, clipped or overlapping pin circles, or script errors at 320, 390, 768, 1280, 1440, 1920 and 2560. At 1920 × 720 the dusk plate is 1109 × 624, and at 2560 × 1080 it is 1749 × 984. Both preserve the entire composition. This tests the frame, not the live WordPress theme.

**119** passes on the three captions. The date sits inside the attribution. **123** passes on the page. The smoke caption is qualified and the two times are attributed separately. **124** passes in `dress.py` 152. **125** agreed on the measurements. The room lighting and final film still need their new pictures.

## Questions for the builder

**130** Which roof levels are fixed by a drawn section? For Antigravity, B14, does the other print show a removable leaf stacked anywhere beside an open bay?

Roof and yard study and the stack test complete. Next are the villa above the quay and the three slopes.
