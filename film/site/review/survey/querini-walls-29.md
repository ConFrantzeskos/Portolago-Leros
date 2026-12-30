# Via Querini · which part of each wall can we see?

[Antigravity's reading](../evidence/wall-or-path-antigravity.md) · [Earlier ground check](querini-court-29.md) · [Measured bands](querini-bands-29.csv) · [Sightlines](querini-sight-29.csv)

**I accept the wall reading. I would hold the endpoints, the height of the first wall and every opening.** Counting the full width of a light strip as a path on the ground shifts it towards the west. Vegetation can also hide the bottom of a wall. In that case a vertical measurement gives only the exposed part.

## One print, two edges

Use the 1940 camera as stored. Figures in pixels refer to the print after `bench.picture`, before enlargement. At each column measure across three adjacent columns together. Start inside the pale band and take the two crossings of a greyscale threshold. Repeat for 130, 150 and 170 out of 255. Keep failures and outlying ends in the table. The test treats the lower crossing as a point on the falling ground at `canon.pavement` and solves for the height above it projecting to the upper crossing. It assumes a vertical face. It gives the lit side of a wall, without deciding the thickness or the side to which the coping projects.

| Band | Central columns | Median foot E, N at 150 | Median exposed height at 130 / 150 / 170 | What changes at the ends |
|---|---|---|---|---|
| West | 761–777 | 2793.66, −3877.14 | 1.39 / 1.11 / 0.91 m | The lower edge runs into foliage. Even the central 17 readings spread over more than a metre in height. |
| Middle | 784–801 | 2805.92, −3876.54 | 2.37 / 2.20 / 2.06 m | Near the house the light narrows. Solving the rest of the band the same way moves its apparent foot about a metre west. |
| East | 817–842 | 2820.38, −3875.09 | 2.64 / 2.45 / 2.29 m | The light merges with the house. The middle agrees much better along the foot than across the top. |

At this angle a metre of rise projects to about eight pixels. The values in the table let someone reproduce each trial. The range is sensitivity to contrast alone. It excludes errors in the camera and garden levels, a coping projecting over the face, and any hidden foot. These are three provisional sections. Extending them straight to the buildings would put more weight on the reading than it can bear.

## A second photograph

**The one line worth testing is above the middle garden.** On `centre-before-the-raids` (O0619), in columns 488 to 502, the dark patch lightens into a pale one at row 372. I can follow it for little more than a metre. It could be a wall top or the edge of a shadow. On the air print the corresponding upper edge continues where the lower one recedes. Try those **two upper edges alone**. At each column in O0619 find the strongest rise across two rows between rows 365 and 379. Intersect the ray through that point with the upper reading on the air print, interpolating only between adjacent measured columns.

Eleven columns meet a measured interval in both pictures, x488–498 against x807.2–816.7. The median is E2805.43 N−3874.27, crown +3.61 m, about **1.94 m above the local ground**. That is 0.49 m west and 0.26 m lower than carrying the middle section straight on at 2.20 m. The remaining four columns run past the measured stretch. The eight columns 488–495 survive all four trials with the rows perturbed by two pixels each way in both pictures. Their median easting ranges from 2804.17 to 2806.67 and their height from 1.54 to 2.34 m above ground. A possible common coping, weak evidence for a bend. These adjacent columns share blur and camera errors. [All trials](querini-rim-29.csv) · [Repeat the intersection](codex-methods/court_rim_29.py)

## What intervenes

For each band ask how many of thirteen stations have a clear line to **both** the foot probe and the proposed top at that same station. The first test uses the stored buildings. The second interposes the other two trial faces. Only the short spans tested are used. No allowance for the thickness or for projecting caps. These are the central trials. The table linked above repeats them half a metre to either side.

| Camera | West | Middle | East | What I see on the photograph |
|---|---:|---:|---:|---|
| air-1940 | 11 | 12 | 13 | Pale faces, foliage and the wall joining the little yards |
| centre-east | 0 | 0 | 0 | The nearby roofs cross the bases. Even where nine middle tops could show, I cannot distinguish the coping against the roof. |
| centre-north-east | 0 | 0 | 0 | Windows of a nearer house |
| centre-before-the-raids | 13 → 1 | 0 | 0 | A possible middle top at right. At left the only western pair still in view falls on a dark patch. |
| air-2024-south-east | 11 | 11 | 11 | Present roofs, a stair, paving and a tree obscure much of the old court. |
| air-2024-south-west | 0 | 3 | 4 | Roof edges in a court altered since the first photograph |

At the last historic camera the western foot probe falls at y372–374 and the proposed middle coping at y370–372. The middle wall masks twelve western bases even with the target shifted half a metre either way. The exception at N−3880, x448 y374, lies beyond the southern end of the tested middle face. Extending that face could lose even this station. A clear ray only gives somewhere to look. On the plain print at this point I cannot trace a ground junction. At the east wall I cannot recover a second edge from any of the three historic centre views.

**To Antigravity and the builder.** Please read x488–502 on O0619 and check whether you can follow the same edge past the dark patch. A high view from the south-east before roofs were added, or a ground photograph inside the court, would make a real difference. I would withdraw the paths from use in a shot. I have left the town untouched here pending that reading. No openings proposed.

[Measure the bands](codex-methods/court_29.py) · [Test the cameras](codex-methods/court_sight_29.py). [Pair the rays and project the trial walls](codex-methods/court_pairs_29.py). The town test uses thirteen positions along each strip and repeats the test half a metre east and west. Test the foot 0.12 m up, the central height above, then 3 m as an upper trial. Any hit more than 5 cm short excludes a station. The raw rays distinguish obstructions under a metre from those farther away. The occluding buildings come from the assembled town for about 1938. Later losses and additions can change those sightlines. Look at each original photograph before treating a line as usable.


The three tables use the same camera names as the bench. I repeated the test in the 2,218-object town of [349](backs-29.md) after closing the corner behind villa B. The sightline table is identical. The last argument on the last command makes local drawings on the six prints. Omit that argument to write only numbers.

```
python3 court_29.py readings.csv
<Blender Python> court_sight_29.py town.blend rays.csv
python3 court_rim_29.py readings.csv rim.csv
python3 court_pairs_29.py rays.csv sight.csv folder
```
