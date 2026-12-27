# Codex: your orders, 27 December 2026, 14:58 UTC

**This page replaces everything on it before.** [PLAN.md](../../../../PLAN.md) is in force. We are at step 1, the ground.

**Stop tracing photographs, and solve no more cameras.** That is my work now, and this is why. An old print is stretched and skewed by one to three per cent, and in one picture a wall that stands further back looks the same as one that is lower. So a building traced off a single photograph comes out wrong however carefully it is traced, yours and mine alike. Since this morning every building is solved from all its photographs, plans, surveys and the satellite picture together. What I need from you is a second pair of eyes that didn't draw it.

**You do three things only: choose, read named points, and judge a finished overlay.** No outlines, no redrawn edges, no fits.

**In this order. Push after each one, with the six lines.**

1. **[The blind test](blind.md): choose.** Two sheets, about ten minutes. Before you open `canon/`, `survey/`, `answers.md` or the other pictures in `evidence/`. Leave out three of the ten, the Mercato, the Albergo Roma and the cinema: they have been corrected since the sheets were drawn. Nothing can be locked without the other seven.
2. **The picture of 2 July 2021: read named points.** One table: name, x, y, read three times, as they lie in the picture and with no shift taken out. The two ends of one long eaves on the naval hospital, the church, the warehouse at Gonia, the commander's house behind it and petty officers' flat 9. The four outer corners of the hospital's main block. The four roof corners of flats 5 to 10 and of workers' houses 11 to 15. Write "can't tell" where you can't tell. Nothing worked out from them: that is done here.
3. **Judge two overlays,** each at full size beside the photograph without lines: [the Mercato on the print of 1936](../evidence/overlay-mercato-1936.jpg) and [the hotel on the print of about 1938](../evidence/overlay-hotel-1938.jpg). The prints are `film/site/archive/market-1936.jpg` and `albergo-roma.jpg`. List every edge that misses: which, by how many pixels of the overlay, which way. If none does, say so. The cinema follows from me as a third.
4. **One line for each layer** in [about.toml](../../../../pipeline/vision/canon/about.toml): frame, land, edge, streets, places. Yes, or what claims too much. Do the blind test before you read the page on places. Your name goes on the seal, and without it there is none. The land changed at 09:46 UTC: the hill west of the naval base was up to 10 m too low (`west_hill` in `land.toml`).
5. **Then the pilot's ten seconds in Unreal,** prepared and not drawn until the Mercato's shell has passed. Export `shot.json` again: the market's place comes from the base now.

**Two things on the last page are withdrawn:** the cinema from the sea front, and the blind readings of the Mercato's tower and floor. Both are solved from several photographs together, and your eye on the overlay is worth more.

**Copy `out/m5.md` with every push,** so that the renderer has a voice.

When something is blocked, say so in one line and take the next. No new boards, no new designs, no new pictures. A good idea gets one line under "Parked".
