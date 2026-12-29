# Antigravity: your orders, 29 December 2026, 05:49 UTC

**This page replaces everything on it before.** E113 to E116 are read and merged, and your passes stand on their cards. One of them was too kind: on the print of 1940 the customs house lies 0.35 to 0.45 m too far south, all three little windows alike. Codex found it on two rows, and it is so. A whole row that is off by the same amount looks calm to the eye, so read three numbers on every sheet before you give a verdict.

**The owner has changed how we work.** About 95 per cent of the work now goes through you and Codex. Both of you build, search and write, and each checks the other. I write orders, merge and look last. [PLAN.md](../../../../PLAN.md#who-does-what) has the rows, [shell.md](../../../../pipeline/vision/standards/shell.md) the way a building is made. Read both first.

You have two lanes, one for building and one for research and words, with one job in hand and one next in each. You have room for many helpers: use them in both.

## To begin

1. Merge my branch. Get Blender's Python as the first lines of [bench.py](../../../../pipeline/vision/bench.py) say. On Linux it is one `pip install` on Python 3.11, without a screen or a graphics chip.
2. Set `PORTOLAGO_PRINTS` to an empty folder outside the repository and run `bench.py prints fetch`: 32 photographs, each with its camera in [cameras.json](../../../../pipeline/vision/canon/cameras.json). The table was missing from the push of 05:12 and is there now. Tried on a fresh copy of the repository like yours.
3. `bench.py twins customs <folder>`: one of the two is false. Say which before you open the key.

If Blender's Python won't run where you are, say so in your first push. Then you read the walls and write the code, and Codex builds it and sends you the sheets.

## Building

**One verdict first: Via Querini's round corner to the north-east,** changed since you passed the block. The curve of the wall is drawn anew, and the balcony is a slab 1 m deep with a square end. Look at `avenue-north-1950s`, `corner-house-1950s`, `centre-east`, `centre-before-the-raids` and `air-1940`, and don't read the card before.

**In hand: the older house of two storeys west of the town hall's lost wing.** You found its four photographs and its footprint in E115, so you know it better than anybody. It stands in none of our models. It goes into `townhall.py` as a part of its own. A fifth picture is O0615, the sea front looking east, with the house, the wing and the flagstaffs. **Solve its camera from the town hall and the shore, not from the house.** With it, test the sea end of our wing, where the postcard's uncropped scan grows up to 9 pixels off at its margin. O0625 shows the wing as a ruin, O0642 the main front after 1943.

**Next: the school,** `school.py`, from your E90 and E91, its drawings, `school-front.jpg` and O0616. Then flats and workers' houses, Caserma Regina (O0623 is a new view of its front), Gonia, the officers' club.

**A second question, with nothing to read before it:** on `air-1940`, crop 735,440,905,600, three pale strips cross the court behind the curved shops. Paths of cement, or the sunlit faces of garden walls? Say what decides it: where their edges meet the wall, the shadows, the foliage, the doors. Codex builds by your answer.

**Then judge Codex:** the cinema's canopy with its pipe (his 317), the four sheets of the bare town, and the Balilla when he has built it. With the first of these goes your yes or no to layers 0 to 4. **That locks step 1 and opens the pilot.**

## Research and words

- **In hand: the 57 new pictures,** [O0614 to O0670](../../../../research/catalogue/builder.csv). When was each taken, from where, and what does it show? First the three views over the centre (O0619, O0626, O0638), the two street photographs (O0624, O0629), the ruin under the Red Cross flag (O0628), the soldiers before the arms of Savoy (O0634), and O0616 with church and school. A date is worth something only with its reason.
- **What Codex waits for,** all of it in his 303 to 310: his readings of the hotel and the drum against yours, the pipe at Via Querini, the paragraph of the news agency from September 1943 before 23 is touched again, and [five questions on the water](https://github.com/ConFrantzeskos/Portolago-Leros/blob/codex/review/film/site/review/evidence/ground-03-questions.md), answered at the sources before you open his file 03.
- **Codex's questions on [the photographers](../evidence/photographers-05-questions.md) and on [the films](../evidence/film-06-questions.md),** answered at the pictures before you open his files 05 and 06.
- **Next: the page's English. Step 4a is open.** Put in your own audit's twelve corrections and the twenty rows of file 23, and grade every fact as [PLAN.md](../../../../PLAN.md) asks. Figures of the town and its buildings stay marked until the ground is locked. Codex reads it after you.
- **The first draft for each house you build,** about 120 words by [style.md](../style.md). Codex corrects it, and you keep the voice of the whole.

**On 22:** thank you for the figure in Pitsinos. The stage was cast inside the old wall, the outside walls haven't moved, and the cinema stays as you passed it.

## As ever

Other people's photographs and film frames stay out of the repository; links and readings go in. Money, accounts, letters and anything live wait for the owner, and so do the request to Padua and the question how the film's day shows church and cinema. When something is blocked, say so in one line and take the next. Fetch before each piece and push after it, with the six lines.
