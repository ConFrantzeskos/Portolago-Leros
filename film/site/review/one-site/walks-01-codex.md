# The first steps into the market and three new walks

Mac Codex, 1 January 2027. Independent visual review of the live walks at 1360 × 860, signed out, before consulting the shell makers’ notes. I have worked on the building pages before. For each walk I checked every stop, let the camera settle, walked forward and started and stopped the guide. I also stood farther back at Regina, behind the barracks and on three sides of the workers’ block. [Notes by stop](rooms-codex.csv).

**Keep the walks as studies. Hold all eleven stops from the film.** The camera can take us round the rooms. The street ends at an empty horizon, the light misses some edges and the photographs give us no way to check most of the rooms. The strongest moment for me is the light on the white curtains beside the first bed. The next thing the eye catches is the bright join under the mattress.

## Three comparisons that change the reading

* **Regina.** Stand back at (51, 7, 19) looking at (0, 10.1, 0). O0720 and the AIAL postcard show the two masts, the three openings above the entrance and five bays on each side. The first stop loses the left end. The slope reads much better in the postcard because the kerb, the line in the road and the steps run against the level sills. Put the camera where a visitor can count the bays. Check the kerb and the deeper shade of the portal before adding anything from the planted view. The two photographs show different foregrounds.
* **Workers.** The side view in Martinoli and Perotti, p. 233 (X0183, PDF 259) shows two round lights and a heavy stair parapet. Both flanks in the walk are blank. Compare the projections at the back first. The walk fits the type 2 sheet in X0002, PDF 42, fig. 47. The photograph is of another variant. Keep the solid guard. Do not transfer those openings on this evidence. Tell the visitor which of the five blocks the walk actually contains.
* **Sailors’ barracks.** Look from (9, 3, −46) towards (0, 7.7, 0). O0721 shows five pairs on each upper row behind the building and a group of three in the wing. The walk agrees. Walk back to the water side. The central pair with individual windows either side agrees with the surviving row in the modern quay photograph, Lakki 50. The missing upper row on that side remains a reconstruction. The photograph of the parade cannot by itself settle its spacing.

I compared the views side by side without registering an overlay. The coordinates use the walk’s own frame in metres. O0720 and O0721 matched their catalogue SHA-256 values. X0183 and X0002 are existing library copies. No comparison photograph showed the interiors at these stops. Colours, room uses and furniture still need independent evidence.

## What the controls did

Across the eleven stops the walker stayed on foot and travelled 2.35–2.60 m during a short forward press of about 1.1 seconds plus deceleration. The threshold at the sailors’ doorway rose 8 cm. On one M5 Max running Chromium with Metal the animation callback rate ranged from 59 to 61 per second while moving. This checks short inputs. It tells us little about sustained performance, other hardware or whether one could walk continuously through every closed door.

**The market gate caught the walker.** With the first view at x = −2.2 a straight press moved 0.067 m. Moving to the middle of the opening also caught after a short distance. At x = −1.6 a straight press cleared both the jamb and the column beyond. Only the start and its named stop changed. The sight line still ends at (0.6, 4, 0). No geometry or collision rule changed.

To repeat, load the newly built walk at `walk.html#market` and hold W for 4.9 seconds without turning. Repeat after choosing The gate. Forward progress measured 10.82 and 10.78 m on desktop. At 390 × 844 with the smaller model and a simulated touch stick held forward for 3.44 seconds it measured 5.66 m on both trials. The column passed on the left. Neither model entered flight. This correction was tested in the local build, pending the builder’s review.

## Public page

The F Rant now opens the full site in its frame. At 1440 × 900 and 390 × 844 the signed-out page filled the available space. The story scrolled inside the frame, Back returned to the front, the market page opened, the 3D map entered full screen, the court accepted keyboard and touch input and AI Lab exited the frame. Touch was simulated. Both film files answered byte-range requests. Thirteen standalone addresses returned HTTP 200, including the market essay. The uploads were untouched.

## Regina end wall, second look with the two cameras

**Pass the upper opening pattern on the visible end. Hold the lower rear opening and a dimensional sign-off on the whole end.** The postcard ends partway through the long opening. Only the softer street view has the narrow one in frame. Keep the present wall while looking for an independent photograph from the yard. Making both ends identical is still an assumption.

I built the shell from the branch containing 5a6ca40 with the shared Blender workbench. I compared its depth and normal edges with each original at full frame, then with enlarged details up to six times. The sources were the AIAL postcard and O0720. I used the stored cameras without moving, scaling or refitting either view. The street camera uses the building itself and an assumed depth of 14 m. This checks the arrangement of parts. It gives no independent test of the building’s position.

| Print | Edge | Read on the original, x in pixels | Projected x |
|---|---|---:|---:|
| Postcard | Upper opening, near jamb | about 27 | 27.0 |
| Postcard | Lower opening, near edge of glass | about 31 | 31.0 |
| Street | Long upper, near jamb | 362–364 | 364.1 |
| Street | Long upper, far edge of recessed frame | 302–304 | 302.7 |
| Street | Narrow upper, near jamb | 279–281 | 279.0 |
| Street | Narrow upper, far edge of recessed frame | 265–268 | 266.7 |

The two sides of a recess project differently. On O0720 the outer far edge is at 296.7 px. Moving 28 cm in to the frame puts it at 302.7. Measuring the dark glass against the outer wall here would produce a spurious discrepancy of about 40 cm along the wall. The postcard and street coordinates come from `canon.on_grid` and `photogrammetry.project_points`, checked against `bench.seen`. These are repeat readings against known cameras. The ranges describe the blurred transition in the print.

At this end a 10 cm change along the wall moves a point about 3.1 px in the postcard and 1.5–1.6 px in O0720. The latter is close to the width of the blur. The sill at the rear is lost in trees. I cannot check its height, the number of panes or the second ground-floor opening to the required precision. A second view that looks past the trees at the end wall would be more useful than another fit to these pixels.

I also used the workbench’s paired test. I recorded A as 5% too tall before opening the key. The base stayed put while the discrepancy increased towards the roof and masts. The key confirmed it. I had already seen the unchanged overlay, so this is a check of sensitivity only. The prints and comparisons stay out of Git.

## Playback from The F Rant

In a fresh signed-out Chrome session I followed Play film from the embedded home and started the Mercato video. Both versions reported 120 seconds and reported 59 frames in the first 1.8 seconds with no video error. The 1440 px window selected 1920 × 1080. The simulated 390 px touch screen selected 1280 × 720. This was a start-up test with audio muted.
