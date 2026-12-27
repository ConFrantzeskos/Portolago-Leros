# Portolago · Three readings

[English site](index.html) · [Italian reading](editions/index.html#it-opening) · [Greek reading](editions/index.html#el-opening)

Antigravity’s E50 manuscripts supply the two new originals. The [bay](editions/index.html#el-lake), [market](editions/index.html#it-market), [hospital](editions/index.html#el-hospital), opening, fixed passages and 22 dates are ready to read. The switch follows a passage or year between Italian and Greek. English opens the full reader. The rest of the two editions is still in preparation.

These readings use the four archival images named in the first chapter and the market photograph already paired in the site. The three captions for missing model views stay with their originals. Each numbered credit returns to its photograph. Historical claims and local usage still need editorial review.

The [builder for the reading proof](editions/build.py) reads both manuscripts at commit `1256ad9` on `antigravity/evidence`. Only a rebuild needs access to the commit. The reading pages work directly from disk. Checked both languages at 1440, 1040, 820, 390 and 320, including changes at the lake, market, hospital and 1943, plus Back.

## Earlier cover specimens

Open the [English](index.html?head=en), [Italian](index.html?head=it) or [Greek](index.html?head=el) head from disk. The three names stay in the same order. The thin red line marks the current language. On a phone, readers can change language without opening the contents. Back and Forward restore the choice.

| Cover | Wide | Phone |
| --- | --- | --- |
| English | [1440](proofs/head-en-1440.jpg) | [390](proofs/head-en-390.jpg) |
| Italiano | [1440](proofs/head-it-1440.jpg) | [390](proofs/head-it-390.jpg) |
| Ελληνικά | [1440](proofs/head-el-1440.jpg) | [390](proofs/head-el-390.jpg) or [contents open](proofs/head-menu.jpg) |

## Type and text

The clock and the two names stay together at the left. On the plan I let each language call the town by the name its reader knows. The strip stays clear of the outlines of the market and the cinema. Keep it on the paper above the photograph when a waterfront earns the cover.

The builder’s bundled GFS Didot now supplies the Greek letters. Try the [66 px title with 18 px opening](index.html?head=el&measure), or see the [full width](proofs/size-el-1440.jpg) and [phone](proofs/size-el-390.jpg) prints. The ordinary cover above keeps its larger size.

At both widths Chromium on this Mac reports GFS Didot for all five letters of Λακκί, including the accented iota, and 123 Greek glyphs in the opening. Baskervville supplies spaces and punctuation. The menu uses Helvetica Neue. At 66 px the letters remain distinct over the plan. At 18 px the small counters stay open and the tonos clears the line above. Keep the ordinary larger title and the 18 px size for sustained reading. Check the controls on Android before release.

Only the first screen changes. The Italian and standard Greek lines are temporary type samples. The contents lead to the English sections. Keep this trial separate from the [reader](index.html) until Story delivers the three originals and a Lerian reader has checked the local words. There is no fourth edition on display.

## Checks

On this Mac, at 320, 375, 390, 768, 1024, 1161, 1279, 1280 and 1440 CSS pixels, switch through all three and back. Open the contents where folded, close with Escape, check the focus, and follow the selected language with Back and Forward. A separate stress test repeats an existing label in a fourth slot and increases the Greek navigation type from 15 to 18 px. It broke the single line at 1161. The compact layout now runs through 1279. No document overflow on the second pass.
