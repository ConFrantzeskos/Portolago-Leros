# How much projects beyond the cinema?

29 December · Camera table 501da5b. **Hold the Via Querini end. Keep the present length pending another identifiable corner.** A change large enough to follow the print of the square would run the edge past its own downpipe.

## The prints

The hotel is at the left in each. One reader located both ends on the photographs before seeing the red. I compared the visible changes of tone with the same corners after checking [312](square-29.md). Each pair below gives pixels on its own half of the workbench sheet with x right and y down. The enlarged images have no extra detail.

| Print, outer edge of the lip | x on print | x in red | What decides it |
|---|---:|---:|---|
| Square, hotel | 254 ±8 | 254–255 | A distinct corner. The hairline at 190 comes down from a higher ledge. |
| Square, Querini | 2737 ±10 | 2778–79 | Clear end at y323–389. The sleeve below is separate. |
| Waterfront, hotel | 328 ±20 | 274–75 | First change to dark near y925. Its return and a faint line continue down. |
| Waterfront, Querini | unresolved | 2076–77 | The sweep meets a dark window around x2105. The red is low here. Taking the start of that shadow for the corner would change the answer. |

Use [bench.py](../../../../pipeline/vision/bench.py) to build cinema and run over twice. Use `square times=8 crop=454,184,832,268` and O0665 `hotel-cinema-1940s times=8 crop=768,135,1070,312`. The lower halves start at y680 and y1424. No re-registration. The two full town views from above give only about one original pixel of movement for the trial below, one behind foreground buildings. The cinema end is outside the frame of hotel-1938.

## Why the two figures cannot be averaged

The [survey](../../../../pipeline/vision/survey.py) scales this part of the [canopy](../../../../pipeline/vision/cinema.py#L407) to radius 9.60 × 15.20 / 16.08 = 9.075 m. The square's mean chord scale in 312 gives a rough 0.20 m. Here is the local test.

Take x = −7.94 + 9.60 sin(a), y = 32 + 9.60 cos(a), z = 4.45. Pass through survey.cinema, canon.on_grid and bench.seen with site level added. Increase the Querini angle from −0.712 by 0.001 radians. The x derivative at 8× is −293 px per metre on the square, −45 on the waterfront. The forward calculation agrees with the actual red within four enlarged pixels, including image resampling. The 42 ±10 px on the square imply shortening that end by **0.14 ±0.04 m along the arc**, on the assumption that length alone is wrong. This moves the waterfront end only about 7 enlarged pixels, below one source pixel there. At the hotel end these sensitivities reverse, about 26 and 173 px per metre. The uncertain first shadow on the waterfront tests the other end.

The drain axis has angle −0.704, radius 8.135 on the drawing. Its clearance to the radial edge today in the model is about 62 mm after survey, with a 43 mm pipe radius. The trial would put its centre outside the edge by about 60 mm. Obtain a view with both the return and pipe, or test their places together. Shortening both ends from a single width would hide the unresolved evidence.

## Two blind calls

I failed the first. On Balilla I called B false, turned +1.5°. The key said A, −1.5°. I favoured three rear lights that were displaced in both copies. Looking again **after** the key, the long pale roof line falls about 10–13 px between x410 and 1020 in the 4× air crop starting at (380,755). The corresponding lower red edge falls about 16 px in A and 8 in B. This is a retrospective check only.

On a new pair of cinema builds I called A false, −1.5°, before seeing its key. Correct. The left silhouette, tall opening, pillars and hotel end move left about 70–120 px, varying across the building, in `square times=4 crop=460,0,832,410`. A translation of 0.40 m accounts for 23–44 px. Forward projection of a positive rotation about the site moves those points right. I excluded the disputed end.

At 501da5b, the second call to build in twins tries to pass Surfaces to pathlib.Path. Locally I restored the initial materials.ASSETS before each build in the second test. The fault, key and projection routines are unchanged. A shared fix could wrap ASSETS only when it is still a path.
