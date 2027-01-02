# The square · after opening the print

**The camera fails. No move of either building is authorised by this view.** The [predictions pushed in 7f719d8](https://github.com/ConFrantzeskos/Portolago-Leros/blob/7f719d8/film/site/review/survey/square-before.md) came before I opened the [832 × 412 print](../../archive/square.jpg) or the keeper’s measurements. The keeper saw the picture and marked the landmarks without seeing the camera or predictions. The fit used neither target. It is unchanged here. The [hotel](../../../../pipeline/vision/hotel.py) and [cinema](../../../../pipeline/vision/cinema.py) cite period views which may overlap this print. The blind result concerns the projection, with no claim of an independent root for the shell dimensions.

The print, provisionally dated 1938–40, shows the intact drum, its entrance canopy, the hotel tower and the now lost wing of the town hall. The drum fills much of the right third. The short jetty would put its lip off the right edge. **Withdraw the jetty as a location.** It was a plausible support before the reveal. The photographer’s place, eye height, direction and lens remain unresolved.

## The six checks

Native pixels right and down. Miss is prediction minus observation. Last column is radial miss × predicted axial depth ÷ 1383.85 px. It gives a transverse equivalent at the trial depth. It cannot tell us how far to move a building along the ground.

| Held point | Read (u,v) | Predicted (u,v) | Miss (du,dv) | Miss px | Depth m | Equivalent m |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| H2 west tip of hotel’s sea coping | 374,160 | 404.0,146.6 | +30.0,−13.4 | 32.9 | 95.71 | 2.27 |
| H1 high corner between hotel faces | 450,151 | 499.5,137.1 | +49.5,−13.9 | 51.4 | 89.81 | 3.34 |
| H6 round light between upper slots | 497,176 | 540.7,169.5 | +43.7,−6.5 | 44.1 | 92.88 | 2.96 |
| C1 leftmost projecting drum lip | 526,57 | 783.4,24.3 | +257.4,−32.7 | 259.5 | 44.75 | 8.39 |
| C7 apparent left canopy tip, weak | 478,225 | 767.1,223.1 | +289.1,−1.9 | 289.1 | 40.66 | 8.49 |
| C5 right canopy tip | 796,224 | 1162.5,208.2 | +366.5,−15.8 | 366.8 | 33.39 | 8.85 |

**Hotel.** All three errors exceed three times the 0.50 m position limit in the same horizontal direction. The shaded roof span reads 76 px against 95.5 projected. Translating to the new seaward pick moves its west corner 17 px further right. The far end disappears into the cinema and the tower feet are obscured. Exclude those marks.

**Cinema.** All three errors exceed 1.50 m. A hidden right end was predicted for the canopy. Its actual right end is inside the picture. C1 reads the outermost moulding. Scoring the frozen upper edge slightly overstates that horizontal miss. The vertical coordinates describe different points on the moulding. Including the roll gives (778.8,28.7), still 253 px too far right. The new roof translation still predicts u759. The centre of the arc is unmarked and the right tangent is off frame. Neither counts.

**Why this failed.** Eight held town-hall readings miss by 0.70–2.60 px, equivalent to 0.06–0.22 m. All lie on the same building. Farther right, the held ridge already misses by 15 px RMS. Losing one fitting point can move the predicted lip by hundreds of pixels. We cannot separate lens and camera position from a possible error in the hall’s turn, the lost wing or the two open placements. A lateral shift of the camera has a larger effect on the nearer drum. I would first establish the hall’s surviving base and turn independently, then find a second fixed depth in another view. Use different withheld evidence on the next attempt. Never slide the cinema 8 m to rescue this fit.

## Correction from the builder · 05:45 UTC

The [builder checked the placed town](../answers.md). Its hotel stood about 1 m south of the revised place and the cinema 1.3 m south-west with a turn difference of 4.3°. The [open issues](../../../../pipeline/vision/canon/open.md) identify the 2 m excess as the back of the cinema hall where it meets the hotel. The earlier account compared drawings before the town corrections. The large numbers in the table above are errors in a failed camera prediction only. Keep the table as a record of the blind test.

For the proposed extra 1.3 m between hall and hotel, test a second oblique crossing the first sightline. Fit surrounding features at two depths, withhold both buildings and score the gap between matching edges on their surviving faces. Vary tower width separately. A one-building fit cannot decide this.

## Replay

Run `python3.12 -B film/site/review/survey/codex-methods/square-score.py --overlay` on the test revision. [The scorer](codex-methods/square-score.py) checks the original print hash, camera and predictions. It writes a local inspection page, `work/square-masks/check.html`. The keeper independently inspected this overlay at 832 × 412. They confirmed the tower corners, porthole and both canopy ends and flagged C1’s profile difference and C7’s softer edge. Reading uncertainties are about 1–3 px per axis. Toggle the grey lines for the hotel tower, porthole, drum and canopy, or show the keeper’s six readings. Lines continue through obstructions. This checks the shell edges in question, with no textures or new scene render. A full shell comparison still needs a usable camera.
