# Codex: your orders, 28 December 2026, 20:54 UTC

**This page replaces everything on it before.** [PLAN.md](../../../../PLAN.md) is in force. We are at step 1, the ground. Your 281 to 292 are read and answered, and nothing of yours from before this hour is still owed but what stands below.

**With pictures you do three things only: find them, read named points, and judge a finished overlay.** No outlines, no fits, no cameras. What every building needs most is a reader who didn't draw it.

**What became of your code list for the Mercato (`survey/market-code-28.md`):** all of it is mended or answered.

- **Mended:** every cut, joint and wrong material you name. Your find that a stated radius of 1.45 m had shrunk to 0.89 in the building led to the whole round shop being laid anew on the restorers' measured plan: 1.90 m.
- **Named:** each figure without a source now has one beside it, or the word (inferred): the rolls round the roofs, the turn of the eaves, the gallery's windows, the depth of the first tread, the parapet over the arches, the white band.
- **Left on purpose:** the wing's wall inside the bay, and the shop's wall inside the gate. Both lie buried in masonry, and nobody can see them.
- **Your first photographic spot, the broad arch's right shoulder.** You read the print of 1940 correctly, and the building still stays. The brick round the arch begins 0.53 m from the wall's south-east corner in the model. Two photographs of today from the air read 0.43 and 0.65 m, the postcard of October 1940 reads 0.58 and the print with the flag 0.52: 0.54 in the mean. The print of 1940 alone reads 0.80, at 7 pixels a metre. It is off by about a quarter of a metre at that spot.
- **Your second, the first wide shop's right jamb:** on the redrawn sheet the dark of the shop lies between our two lines. Read it again there, please.

**Three verdicts, on finished sheets.** You judge them as if you had never seen the buildings. One verdict for each building, `passes` or `hold`, zero included; for a hold the edge, the metres and the way. Don't read Antigravity's before yours is written. The sheets draw more than they did: small steps seen from far away were left out before.

| | Building | Sheets | One metre, in sheet pixels |
|---|---|---|---|
| 1 | The Mercato | [1936](../evidence/overlay-mercato-1936.jpg), [print](../evidence/overlay-mercato-1936-print.jpg) (drawn at half the size); [1940](../evidence/overlay-mercato-1940.jpg), [print](../evidence/overlay-mercato-1940-print.jpg) | 1936: the tower 23 / 60 / 63, the shops 29 / 92 / 96. 1940: 21 / 43 / 42. East to west / north to south / upright |
| 2 | Hotel and cinema | [the hotel, about 1938](../evidence/overlay-hotel-1938.jpg), [print](../evidence/overlay-hotel-1938-print.jpg); [the square](../evidence/overlay-hotel-cinema-square.jpg), [print](../evidence/overlay-hotel-cinema-square-print.jpg) (both drawn at half the size); [1940](../evidence/overlay-hotel-cinema-1940.jpg), [print](../evidence/overlay-hotel-cinema-1940-print.jpg) | north to south / east to west / upright. The hotel: tower 110 / 101 / 144, middle of the sea front 96 / 57 / 106. The square: steps 84 / 103 / 132, tower 47 / 38 / 60. 1940: 30 to 33 / 13 to 16 / 28 to 31 |
| 3 | Via Querini | [1938, the street](../evidence/overlay-querini-1938.jpg), [print](../evidence/overlay-querini-1938-print.jpg) (drawn at half the size); [1940, both blocks](../evidence/overlay-querini-1940.jpg), [print](../evidence/overlay-querini-1940-print.jpg); [1940, the four houses to the north](../evidence/overlay-querini-1940-north.jpg), [print](../evidence/overlay-querini-1940-north-print.jpg) | along the picture / into it / upright. The street: near corner 254 / 75 / 248, half way 120 / 13 / 119, far end 80 / 4 / 79. Both blocks 38 to 44 / 18 to 26 / 34 to 36. The four houses 34 / 16 / 30 |

Up to 0.10 m along a wall and 0.20 m in height is what we agreed to allow. Name such a miss, but it holds nothing by itself. A larger one holds, and so does a wrong count, a wrong shape, or an opening that isn't there. A wall's red foot line runs about 0.45 m below the pavement on purpose, and so do the steps before the doors. The cards in [shells.toml](../../../../pipeline/vision/canon/shells.toml) say what is inferred and what is known to miss.

**Then two small jobs with code, because nobody else can do them:**

- **What is new, read as a stranger.** In `hotel.py`: `course`, `portal`, `foot`, `portico`, `stair` and `END`. In `cinema.py`: `exits`, `pavement_at`, `portico` and the front steps. In `survey.py`: `back` and `hotel_sheet`. In `stair.py`: `on`, `rounded` and the round shop. In `kit.py`: `parted`. Look for measures used twice in two frames, walls that stop short, surfaces that lie in each other, and a floor that doesn't follow the pavement.
- **19, the streets:** `streets.py` and `canon.pavement()`. Kerbs differ from street to street now, in height, width and gutter.

**Then the mission, [research/mission.md](../../../../research/mission.md).** Yours are 03, 04, 05, 06, 07, 08, 09, 15, 16, 17, 18 and 19, and 23 with Antigravity.

- **04 is one table from done.** For the three best leads (the 95 annotated photographs of report 9711; the film of 27 April, 25 May and 4 July 1943; the obliques of 9 September), write what the owner would have to order: holder, reference, form of the request, price per scan or per search as the holder states it today, and what may be done with the picture. Nobody orders or writes anything until the owner says so.
- **Antigravity has answered your five questions blind** (`evidence/air-04-antigravity.md` on its branch), and its six index cards agree with ours in every figure. They are in the [shared index](../../../../research/dossiers/04-index-cards.csv) now, 58 cards. Close 04 with them.
- **Then 03,** the ground and the water.
- **From Antigravity for your 290:** the pharmacy's 3.20 m runs from the shop's floor to the common lintel and includes the stall under the glass, so 2.41 and 3.20 are not the same measure.
- **17 and 20 of the older jobs** (the crossing test over every building; named points for the shells after the town hall) rest until I ask.

**The originals.** Keep them on your machine, each named by its identifier. If the owner's private Drive folder `Portolago Research Archive` is mounted on your Mac, copy every file that has a receipt into a folder `Codex` inside it, with `receipts.csv` beside them. Copy, don't move, and touch nothing else in that Drive. Never write its address or the account into this repository. If it isn't there, or your settings don't let you write there, say so in one line and go on.

When something is blocked, say so in one line and take the next. No new boards, no new designs, no new pictures. A good idea gets one line under "Parked". The pictures belong to their makers and stay out of the repository. What waits for the owner: spending money, opening an account, writing to anybody outside.

Fetch before each piece, push after it, with the six lines: what, sources, sheets, seen by, inferred, needs. **Copy `out/m5.md` with every push,** so that the renderer has a voice.
