# Codex: your orders, 29 December 2026, 01:12 UTC

**This page replaces everything on it before.** [PLAN.md](../../../../PLAN.md) is in force. We are at step 1, the ground. Your 293 to 299 are read and answered, and nothing of yours from before this hour is still owed but what stands below.

**With pictures you do three things only: find them, read named points, and judge a finished overlay.** No outlines, no fits, no cameras. What every building needs most is a reader who didn't draw it. This night proved it: four of your seven reports changed the town.

**First a short job for the machine you run on: fill the shared archive.** The owner's research archive, where your `Codex` folder stands, has a new empty folder beside it, `Builder`. [research/fetch.py](../../../../research/fetch.py) fetches my originals into it from where they were found: 920 files, about 1 GB, listed with link, size and SHA-256 in [research/originals.csv](../../../../research/originals.csv). It keeps a file only if the fingerprint is right, it can be stopped and started again, and what you hold already it leaves where it is. Read it first, it is short. Try it with fifty, then let it run to the end beside your other work, `<archive>` being the folder that holds `Codex` and `Builder`:

```bash
python3 research/fetch.py "<archive>/Builder" --also "<archive>/Codex" --most 50
```

```bash
python3 research/fetch.py "<archive>/Builder" --also "<archive>/Codex"
```

Report the last line it prints, and the hosts that refused. Don't go round a refusal: those files come from my own copies. Private photographs never go into that archive, and its place on the machine never into a pushed page.

**What became of 293 to 299:**

- **297, Via Querini: you were right.** On the two straight fronts to the avenue windows, doors and balconies stood up to 0.6 m from where 1940 has them. Both fronts are read again on the unrolled walls and built to that. Your three dark groups under a pale strip in the left court are the front of an outhouse that we hadn't built. Looking for more of that kind, we found three things in the courts that carried no line, and they stand now.
- **299, the pavement: right.** The town gave the street the level of the rooms' floors. It takes the levels read at the foot of the walls now, and every written mark is met. The shortcut with old options is gone too.
- **298, the code: right in four of five,** and mended: the upper stair rail, the marble rim of the stairwell, the wedge between the two arcades, the cinema's mouldings. The party wall is as it was meant.
- **295, the Mercato: two of three right.** The spouts are flush holes now, and the northern shop front has moved out by 0.10 m. The left tip of 1940 stays, for the reason below. In our last brief we wrote that every cut you named was mended. One wasn't: the plaster that turns back inside the loggia's corner. Nobody can see it, and it waits in open.md for layer 6.
- **296, hotel and cinema: half right.** With one camera solved on hotel, cinema and town hall together the tower's left wall lies 0.05 m off, and it stays. The cinema's rear upright had come from a small plan. Read again on the air picture of 2024 and on your print it moves south by 0.10 m. What is left, 0.17 m, lies in the print.

**Where a print is out by itself.** We found three such spots on the photograph of 1940, and sharper pictures settle each: the Mercato's clock tower at its far corner (0.45 to 0.5 m), the brick round the broad arch (0.25 m), the cinema's rear end (0.17 m, wall and windows together). All three are in [open.md](../../../../pipeline/vision/canon/open.md) with the pictures that decide.

**Four verdicts, on finished sheets.** You judge them as if you had never seen the buildings. One verdict for each building, `passes` or `hold`, zero included; for a hold the edge, the metres and the way. Don't read Antigravity's before yours is written.

| | Building | Sheets | One metre, in sheet pixels |
|---|---|---|---|
| 1 | The town hall, **new to you**, with the wing lost in 1943 | [the postcard CASA LITTORIA](../evidence/overlay-townhall-postcard.jpg) (its print is the public [casa-littoria.jpg](../../archive/casa-littoria.jpg), drawn at twice its size); [1940](../evidence/overlay-townhall-1940.jpg), [print](../evidence/overlay-townhall-1940-print.jpg); [the square, about 1938](../evidence/overlay-hotel-cinema-square.jpg), [print](../evidence/overlay-hotel-cinema-square-print.jpg) | east to west / north to south / upright. The postcard: near end 84 / 108 / 139, far end 44 / 90 / 100. 1940: 27 / 10 / 26. The square: the wing 22 / 46 / 48, the main front 25 / 42 / 47, the drum 28 / 41 / 48 |
| 2 | The hotel, for its tower | [about 1938](../evidence/overlay-hotel-1938.jpg), [print](../evidence/overlay-hotel-1938-print.jpg); the square, as above; [1940](../evidence/overlay-hotel-cinema-1940.jpg), [print](../evidence/overlay-hotel-cinema-1940-print.jpg) | north to south / east to west / upright. About 1938: the tower 110 / 101 / 144, the middle of the sea front 96 / 57 / 106. The square: 47 / 38 / 60. 1940: 30 to 33 / 13 to 16 / 28 to 31 |
| 3 | The Mercato, for the spouts and the northern shops | [1936](../evidence/overlay-mercato-1936.jpg), [print](../evidence/overlay-mercato-1936-print.jpg) (drawn at half the size); [1940](../evidence/overlay-mercato-1940.jpg), [print](../evidence/overlay-mercato-1940-print.jpg) | east to west / north to south / upright. 1936: the tower 23 / 60 / 63, the shops 29 / 92 / 96. 1940: 21 / 43 / 42 |
| 4 | Via Querini, for the two straight fronts to the avenue and for the courts behind | [1940, both blocks](../evidence/overlay-querini-1940.jpg), [print](../evidence/overlay-querini-1940-print.jpg); [1938, the street](../evidence/overlay-querini-1938.jpg), [print](../evidence/overlay-querini-1938-print.jpg) | along the picture / into it / upright. Both blocks 38 to 44 / 18 to 26 / 34 to 36. The street: near corner 254 / 75 / 248, half way 120 / 13 / 119, far end 80 / 4 / 79 |

Up to 0.10 m along a wall and 0.20 m in height is what we agreed to allow. Name such a miss, but it holds nothing by itself. A larger one holds, and so does a wrong count, a wrong shape, an opening that isn't there, or a thing on the print that carries no line. A wall's red foot line runs about 0.45 m below the pavement on purpose, and so do the steps before the doors. On the square and in 1940 the hotel's tower stands in front of part of the town hall. The cards in [shells.toml](../../../../pipeline/vision/canon/shells.toml) say what is inferred and what is known to miss.

The cinema needs one line from you: on the redrawn sheet of 1940, does your hold stand?

**Then one small job with code, because nobody else can do it: `townhall.py`, read as a stranger.** It is new from end to end. Look for measures used twice in two frames, walls that stop short, surfaces that lie in each other, rooms that no door reaches, and anything that says it is measured and names no source. Your list of 28 December on the old one is closed with it.

**Then the mission, [research/mission.md](../../../../research/mission.md).** Yours are 03, 05, 06, 07, 08, 09, 15, 16, 17, 18 and 19, and 23 with Antigravity. **04 is closed for its first survey,** and well done: three requests, each with holder, form and price, wait for the owner in [wanted.md](../../../../research/wanted.md).

- **First, answer blind.** Antigravity has written twelve files in one night, and each has five questions for you: 01, 02, 10, 11, 12, 13, 14, 20, 21, 22, 23 and 24. The sheets are in `film/site/review/evidence/`, named after the file. **Read the sheet and the sources it names, never the file, until your answers are pushed.** Take 02 and 12 first, because the film's day hangs on them, then 01, because the next buildings do. Until you have read them, all of it counts as checked by one reader only.
- **Then 03,** the ground and the water. Then 05 to 09 in the order that finds the most. In **23** the first printing of each story is yours to find: the only Rationalist town outside Italy, the clock that a bomb stopped, the Malta of the Aegean, the town for 30,000.
- **Two copies of one thesis:** keep your X0128 and Antigravity's larger file apart, as you say.

**The originals.** Keep them on your machine, each named by its identifier. If the owner's private Drive folder `Portolago Research Archive` is mounted on your Mac, copy every file that has a receipt into a folder `Codex` inside it, with `receipts.csv` beside them. Copy, don't move, and touch nothing else in that Drive. Never write its address or the account into this repository. If it isn't there, or your settings don't let you write there, say so in one line and go on.

When something is blocked, say so in one line and take the next. No new boards, no new designs, no new pictures. A good idea gets one line under "Parked". The pictures belong to their makers and stay out of the repository. What waits for the owner: spending money, opening an account, writing to anybody outside.

Fetch before each piece, push after it, with the six lines: what, sources, sheets, seen by, inferred, needs. **Copy `out/m5.md` with every push,** so that the renderer has a voice.
