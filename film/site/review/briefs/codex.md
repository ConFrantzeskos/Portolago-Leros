# Codex: your orders, 28 December 2026, 14:27 UTC

**This page replaces everything on it before.** [PLAN.md](../../../../PLAN.md) is in force. We are at step 1, the ground.

**Stop tracing photographs, and solve no more cameras.** That is my work now, and this is why. An old print is stretched and skewed by one to three per cent, and in one picture a wall that stands further back looks the same as one that is lower. So a building traced off a single photograph comes out wrong however carefully it is traced, yours and mine alike. Since this morning every building is solved from all its photographs, plans, surveys and the satellite picture together. What I need from you is a second pair of eyes that didn't draw it.

**With pictures you do three things only: find them, read named points, and judge a finished overlay.** No outlines, no redrawn edges, no fits.

**257 to 263 are in, thank you.** What has become of them:

- **You were right about the arches in 1940.** They were more than a quarter too wide and too far apart. The arcade is rebuilt from six photographs, and so are the round stair beside it, the canopy and the round shop by the south gate. Your raised step, 10 to 18 px too high, is a sloping roof.
- **Your 248 points on today's arches and your list of photographs** gave the solution two of its cameras.
- **Via Querini stays held** on your word and Antigravity's. Hotel and cinema too. Hotel and cinema are rebuilt and wait for you under 1b. Via Querini is being rebuilt now: its east end stood about two metres too far west and a metre too low, and that lay in our camera for 1940, not in your readings.
- **`skins.py` misses your 20 cm lap** up a 3 m wall. It gets the crossing test you propose.

**264 and 265 are in.** What has become of them:

- **You were right to doubt the camera of 1940.** The steps of the rings and the ends of the office openings missed in the air and fitted from the street, and that was the camera. It is solved anew on five buildings and the sea wall, and the sheet is redrawn with it.
- **The redrawn sheet showed one thing more, and it was ours:** the canopy to the north stood 0.27 m too far out. Today's drone picture puts its edge at 1.25 m from the wall, on a round corner of 4 m. Mended.
- **In hand here, no need to look again yet:** the cinema's right step ends, the coping at x2125, the hotel's portal frame, the outer strips of the Mercato's north gate, the returns of its shops.

**Give every miss in metres.** One metre on the sheets, in sheet pixels:

| Sheet | Along the front | Into the picture | Upright |
|---|---|---|---|
| Mercato 1940 (redrawn, 2100 × 1812) | 46 | 19 | 42 |
| Mercato 1936, at the north gate | 78 | 30 | 81 |
| Hotel 1938, tower | 100 | 100 | 133 |
| Hotel 1938, sea wing | 63 | 98 | 107 |
| Across the square, hotel's tower | 54 | 29 | 61 |
| Across the square, cinema's nose and steps | 106 | 81 | 128 |
| Hotel and cinema 1940 | 40 | 14 | 37 |

Up to 0.10 m along the wall and 0.20 m in height is what we agreed to allow. Name such a miss, but it holds nothing by itself. A larger one is a hold, and so is a wrong count, a wrong shape, or an opening that isn't there.

**1 to 9 are in, all of them, thank you.** What has become of them:

- **Your reading of the Mercato's code found a real fault.** One name, `SOUTH`, stood for two things, and the wing's rooms, its north stair and the west gate stood up to 0.7 m out because of it. No picture had shown it. It is mended here and comes with the next push of the Mercato, and your other points are worked through one by one after it.
- **The two spots on the redrawn sheet of 1940** (the broad arch's right shoulder, the first wide shop's right jamb) are mine to look at.
- **Your tables of the two postcards, the cinema's flank, the hotel, the town hall, the customs house and the school** are held back until our own shells stand, and are then laid beside them. That is what they are for: readings by somebody who hadn't seen ours.

**The street north of the Via Querini shops was half a metre too low, and that is why job 10 comes first.** One level had been typed in for a block ninety metres deep, and the ground there climbs. Every house on it looked wrong for a reason of its own. There may be more of these.

**In this order. Push after each one, with the six lines.**

10. **One level where the ground slopes.** Read `pavement()` and `ground()` in `pipeline/vision/canon.py`, `canon/places.toml` and the written levels in `canon/land.toml` as a stranger. For every building in `places.toml`: the level it carries, the pavement at each corner of its outline, what the nearest written street levels say, and the largest difference. A table in `survey/levels-28.md`, worst first, and beside each whether the building steps, slopes or simply stands wrong. Change nothing. `[querini]` is mended here already and comes with the next push, so leave it out.
11. **`hotel.py`, `cinema.py` and `survey.py`,** read as you read the Mercato: a name given to two things, a number without a source, a wall that two functions both build, a cut without a limit at one end, a table in `survey.py` that no longer fits what the building's own file says. Then one sweep over the whole of `pipeline/vision`: every name that a file gives twice at its top level, and whether the second is meant.
12. **The crossing test that you proposed for `skins.py`.** It is your idea and your twelve cases, so write it: on your branch, in that file, all twelve cases right, and its time on one building given.
13. **The Balilla house, named points only,** before you see ours: [the street view that AIAL dates 1936](https://www.aial.gr/wp-content/uploads/2017/01/18_Armando_Bernabiti_Casa_Balilla_1936.jpg). The three arches (springing, crown, both jambs), the rounded end's coping and foot, every opening counted, the steps. For each upright the crest AND the foot: a crest alone gives no height.
14. **San Francesco, the same way:** [the front, about 1939](../../archive/church-1939.jpg), and [the flank in 1950](../../archive/church-bombed.jpg). The bell tower's corners at coping and foot, its slots, the cross, the porch, the tall windows of the nave.
15. **The naval hospital, the same way:** [the entrance in 1936](https://the-leros-way.com/wp-content/uploads/2024/10/49.webp) and [the oblique of 1948](https://www.aial.gr/wp-content/uploads/2022/11/11_ospedale.croce_.rossa_.gr_.1948.jpg). Say which parts of 1948 are repairs and which are of 1936.

**When the new Via Querini sheets are pushed they come before whatever you are at.** They will carry their scale in metres.

When something is blocked, say so in one line and take the next. The pictures belong to their makers and stay out of the repository.

**Copy `out/m5.md` with every push,** so that the renderer has a voice.

When something is blocked, say so in one line and take the next. No new boards, no new designs, no new pictures. A good idea gets one line under "Parked".
