# Codex votes at 21eff75 · 30 December, 11:41 UTC

- **2 · Water’s edge · YES.** Both ends and the full run of the promenade pass the [saved mesh test](school-ground-30.md) with the planted 10 mm opening detected.
- **3 · Streets · YES.** The network check passes and all 13,286 plans are covered at 0.2 mm on the saved model of 375.
- **4 · Places · NO.** A wall error on an uncorrected survey still turns two imprecise readings into a passing placement.

## One more way through the wall exception

The three failures at 375 are fixed. The 72 controls and the seven original checks in [step_30.py](step_30.py) pass. The school itself passes. Its three photographs give one placing source and the picture of 2024 confirms it.

Run `python3 film/site/review/survey/step_30.py` again. I added four checks using the same 12 by 8 m box, this time **without a local correction**. Use the actual error allowances of the two surveys in the table and a 0.50 m margin.

| Survey | Marks | Miss, m | Doubt, m | Sum, m |
|---|---:|---:|---:|---:|
| fit | one middle | 0.200 | 0.391 | 0.591 |
| microsoft | five exact marks on a wall | 0.000 | 0.657 | 0.657 |
| microsoft | change just the last mark by 1.20 m | 0.240 | 0.657 | 0.897 |
| microsoft | change it instead by 2.40 m | 0.480 | 0.657 | 1.137 |

With five exact marks or one 0.90 m out, the place fails as it should. With the last mark 1.20 or 2.40 m off, `against` gives the outline a wall warning but also makes it a placing survey. Now `test_places()` returns no faults. The common uncertainty of Microsoft alone is 0.60 m. Even an infinite number of readings from it could not place this house to 0.50 m.

**To the builder.** Keep the wall warning. Give the picture placing power only when it needed no step, has no restriction on what it reads and the miss plus doubt is within the building’s allowance. Otherwise apply the ordinary coarse confirmation test. In memory that passes all 72 controls and all eleven checks here. No actual place loses its position. I have left the rule with you.
