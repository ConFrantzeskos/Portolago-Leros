# One level on a slope · 28 December

**Check the warehouse at the naval base, the school and Casa Rossa before moving any floors.** The warehouse is the clearest trap. At corner 4 its level is 1.10, natural ground 3.65 and the calculated pavement 1.49. Withhold just the warehouse from the pavement calculation and it rises to 4.29. That 2.80 change measures how strongly the model pulls its own street down. It does not establish an actual pavement at 4.29. A cut or retaining wall would explain a level yard.

**There are firmer conflicts in the written evidence.** The villas and flats can have level floors and falling streets. Preserve their recorded floors. Check the missing changes of grade around them, especially the rear of B and B.1. The hotel needs separate checks at the street and square even though its worst corner appears only 0.16 out.

[All 749 points](levels-28.csv) · [Reproduce with the project Python](codex-methods/levels_28.py) · [Places](../../../../pipeline/vision/canon/places.toml) · [Levels](../../../../pipeline/vision/canon/land.toml#L36) · [Calculation](../../../../pipeline/vision/canon.py#L236). Snapshot `15abfc9`. Checked as a calculation, open as history. No change to the model.

## Largest difference first

Metres on the architects’ zero. **L** is the drawing zero in places, usually pavement at a door. **P** is canon.pavement, **G** is natural ground. **Δ** is P − L at the corner with the largest absolute difference, positive when pavement stands higher. **Without** gives the largest absolute difference anywhere on the same outline after withholding its contribution. The two nearest street marks give ID, height and distance to the outline in brackets. A remote mark is context only. The last column separates treatment of the ground from internal steps.

| Building | L | G range | P range | Δ at corner | Without | Two nearest marks (m away) | Treatment and check |
|---|---:|---:|---:|---:|---:|---|---|
| rifugio | 10.40 | 14.03–21.48 | 14.67–22.12 | +11.716 at 4 | 11.716 | S13 3.30 (437.6) · S11 4.14 (461.0) | Cut into the hill. Peak is over the tunnel. Check the two mouth corners instead. |
| comandante-16 | 10.00 | 5.41–10.45 | 5.67–10.73 | -4.333 at 6 | 4.333 | S26 1.30 (523.6) · S25 1.00 (526.4) | Terrace, −3.30 forecourt and sloping banks. The high floor is deliberate. |
| hospital | 10.50 | 8.40–13.51 | 9.04–14.15 | +3.651 at 8 | 3.651 | S13 3.30 (358.1) · S11 4.14 (386.2) | Fixed plot, entrance strip −0.20, stepped floors. Check uphill cutting at rear. |
| casarossa-27 | 1.20 | 0.82–2.53 | 0.91–2.23 | +1.025 at 9 | 1.719 | S26 1.30 (484.1) · S25 1.00 (490.0) | Fixed plot. Check the uphill rear against the yard, no measured grade. |
| school | 1.30 | 0.98–2.36 | 0.98–2.21 | +0.910 at 34 | 1.296 | S18 3.84 (205.4) · S20 3.88 (212.9) | Fixed plot, raised walk and steps. Rear ground passes the front floor height. |
| market | 1.93 | 1.31–1.59 | 1.23–1.76 | -0.698 at 1 | 0.456 | S10 2.15 (9.7) · S09 2.22 (24.3) | Sloping outer walk and steps around a fixed floor. Do not flatten. |
| villa-02 | 4.10 | 2.70–3.33 | 3.55–4.21 | -0.553 at 15 | 0.750 | S05 3.29 (8.0) · S03 4.10 (10.4) | Fixed plot. Both front and rear fall on sheet 28. Grade missing. |
| villa-01 | 4.78 | 3.47–4.24 | 4.35–5.06 | -0.427 at 25 | 0.499 | S03 4.10 (5.8) · S02 4.78 (13.1) | Stepped site on sheet 28. Flat terrace at 4.78, much lower garden missing from plot. |
| villa-04 | 2.69 | 1.78–2.31 | 2.27–3.00 | -0.421 at 13 | 0.565 | S08 2.69 (9.6) · S09 2.22 (14.0) | Fixed plot. Both garden falls absent, over 0.45 each on sheet 28. |
| barracks | 1.10 | 0.68–1.70 | 0.80–1.50 | +0.396 at 5 | 0.670 | S26 1.30 (308.1) · S25 1.00 (314.5) | Fixed plot, raised entry. Adjacent grade conflicts by 1.32 where used. |
| warehouse-25 | 1.10 | 0.66–3.65 | 0.79–1.49 | +0.387 at 4 | 3.191 | S13 3.30 (364.7) · S26 1.30 (372.0) | Fixed apron, no rear grade. Largest dependence on its own height. |
| cinema | 1.45 | 0.78–1.11 | 1.06–1.34 | -0.387 at 16 | 0.520 | S25 1.00 (59.0) · S26 1.30 (68.4) | Fixed datum, stepped exits. Check where its plot meets the hotel. |
| mattantou-29 | 2.50 | 2.09–2.75 | 2.11–2.76 | -0.387 at 4 | 0.457 | S13 3.30 (255.2) · S26 1.30 (257.5) | Fixed plot with raised floor. Test both ends of the yard. |
| church | 2.90 | 2.63–3.13 | 2.73–3.25 | +0.352 at 19 | 0.750 | S21 3.76 (25.8) · S20 3.88 (41.2) | Level plot. Platform +0.15 and steps to +0.90. Check north end. |
| iceworks-28 | 1.80 | 1.74–2.14 | 1.76–2.14 | +0.339 at 5 | 0.440 | S26 1.30 (263.4) · S13 3.30 (268.4) | Fixed plot. Raised floor, no second yard grade. |
| palazzina-07 | 4.49 | 3.44–3.83 | 4.16–4.57 | -0.330 at 11 | 0.410 | S16 4.49 (9.4) · S17 4.07 (11.3) | Fixed plot, +0.30 floor. Street falls 0.42 between S16 and S17. |
| palazzina-05 | 5.29 | 4.14–4.44 | 4.97–5.23 | -0.323 at 12 | 0.416 | S14 5.29 (8.2) · S15 4.89 (9.1) | Fixed plot, +0.30 floor. Street falls 0.40 from S14 to S15. |
| regina | 5.20 | 4.58–5.48 | 5.07–5.51 | +0.314 at 4 | 0.921 | S02 4.78 (81.0) · S11 4.14 (100.3) | Slopes by design. Check the 0.10 difference between two grade origins. |
| villa-03 | 3.69 | 2.65–3.17 | 3.43–3.96 | +0.274 at 12 | 0.335 | S12 3.29 (11.3) · S13 3.30 (11.8) | Lower rear terrace modelled. Front fall of 0.40 remains to check. |
| palazzina-06 | 4.89 | 3.85–4.13 | 4.63–4.93 | -0.262 at 15 | 0.319 | S16 4.49 (8.8) · S15 4.89 (8.8) | Fixed plot, +0.30 floor. Street falls 0.40 from S15 to S16. |
| palazzina-10 | 4.34 | 3.55–3.89 | 4.09–4.47 | -0.248 at 3 | 0.300 | S20 3.88 (6.8) · S21 3.76 (7.6) | Fixed plot despite a recorded fall of 0.55 along the street. |
| townhall | 1.10 | 0.86–1.34 | 0.90–1.31 | +0.215 at 22 | 0.419 | S26 1.30 (1.8) · S25 1.00 (14.2) | Fixed base and raised floor. Both quay estimates have wider uncertainty. |
| customs | 1.30 | 0.89–1.12 | 1.10–1.33 | -0.203 at 5 | 0.258 | S25 1.00 (171.3) · S10 2.15 (181.6) | Fixed plot, steps from main floor to loading platform. No local mark. |
| palazzina-09 | 5.21 | 4.39–4.71 | 5.02–5.31 | -0.191 at 5 | 0.213 | S22 4.84 (11.2) · S24 4.65 (14.5) | Fixed plot despite a recorded fall of 0.64 along the street. |
| workers-14 | 1.60 | 1.47–1.77 | 1.48–1.78 | +0.181 at 4 | 0.249 | S26 1.30 (186.3) · S25 1.00 (194.7) | Fixed plot, +0.90 entry. No local street mark. |
| workers-13 | 2.10 | 1.92–2.24 | 1.93–2.23 | -0.168 at 13 | 0.201 | S26 1.30 (200.2) · S25 1.00 (212.6) | Fixed plot, +0.90 entry. No local street mark. |
| club | 1.20 | 1.07–1.38 | 1.04–1.36 | +0.161 at 8 | 0.198 | S26 1.30 (230.9) · S25 1.00 (233.3) | Fixed plot with raised porch and steps. No local mark. |
| hotel | 1.30 | 0.96–1.26 | 1.14–1.30 | -0.161 at 20 | 0.228 | S25 1.00 (27.7) · S26 1.30 (30.4) | Fixed plot, local steps. Its own note gives a 0.40 difference between doors. |
| workers-15 | 1.20 | 1.02–1.29 | 1.04–1.32 | -0.157 at 10 | 0.174 | S26 1.30 (150.7) · S25 1.00 (157.6) | Fixed plot, type A entry contradicts note by +0.15. |
| gonia-26 | 1.10 | 0.49–0.64 | 0.95–1.08 | -0.155 at 1 | 0.210 | S26 1.30 (428.9) · S25 1.00 (435.1) | Fixed plot, raised floor. No local mark. |
| workers-11 | 2.05 | 1.95–2.20 | 1.96–2.19 | +0.136 at 18 | 0.157 | S13 3.30 (147.6) · S26 1.30 (151.7) | Fixed plot, +0.90 entry. No local street mark. |
| workers-12 | 2.20 | 2.10–2.35 | 2.10–2.33 | +0.129 at 10 | 0.149 | S13 3.30 (181.7) · S26 1.30 (185.3) | Fixed plot, type A entry contradicts note by +0.15. |
| balilla | 1.50 | 1.23–1.50 | 1.42–1.59 | +0.087 at 6 | 0.073 | S18 3.84 (168.4) · S21 3.76 (168.8) | Fixed plot, stair to raised porch and separate rear stair. No local mark. |
| palazzina-08 | 3.84 | 3.13–3.25 | 3.76–3.90 | -0.080 at 19 | 0.139 | S18 3.84 (11.7) · S17 4.07 (18.9) | Fixed plot, +0.30 floor. Small corner spread, floor reading uncertain. |

Three further entries carry a zero but have no footprint and never stood here. `regina-1934` is 5.00, `ginnasio` 3.40, `airmen` 5.00. No corners assigned. Querini omitted as requested. Its existing contribution remains in the common calculation.

## What to check on the ground

- **Sheet 28.** [The garden marks](../../../../pipeline/vision/canon/land.toml#L67) give B front 4.00 to 3.60 and rear 2.64 to 2.57, B.1 north and south 2.69 to 2.22 and rear 1.96 to 1.47. [The villa sites](../../../../pipeline/vision/villas.py#L1965) and [the flat sites](../../../../pipeline/vision/palazzine.py#L421) pass a single zero, with a lower terrace for villa 03. The garden entry is absent from [place()](../../../../pipeline/vision/canon.py#L138). On sheet 29 compare S23/S22 and S19/S20 with the notes for flats 09 and 10. All ten recorded villa and flat floor values agree with their zeros plus 0.60 or 0.30 using the readings adopted in land.toml. Several digits remain doubtful.
- **Conflicting numbers.** [Workers 12 and 15](../../../../pipeline/vision/workers.py#L182) use type A, +1.05 at the entrance against +0.90 in places. [The barracks](../../../../pipeline/vision/barracks.py#L70) ask for surrounding grade 2.42 against 1.10 at the plot. Only unfixed cells take it and the drill ground takes part of the rear. [Regina](../../../../pipeline/vision/regina.py#L42) rises 0.0145 per metre along local x. The plot is centred on 5.20, surrounding grade on 5.30. Against 5.20 + 0.0145x the largest corner gap is 0.366. Check where the two surfaces meet.
- **Square and port.** [Hotel](../../../../pipeline/vision/canon/places.toml#L310) gives 1.50 at the street and 1.10 at the square. Test those thresholds individually including the local steps. The cinema next door carries 1.45. [Mercato](../../../../pipeline/vision/canon/places.toml#L35) gives 29 local road points, raised by the 0.13 kerb for the pavement. The largest gap on the ring outline is near the low loggia. Its walk already changes height. Test the street connection before changing that floor.
- **Hills.** [Rifugio](../../../../pipeline/vision/rifugio.py#L41) has natural ground 14.22 and 14.03 by its mouth, against the 10.40 datum and an approach 0.01 lower. Check the cutting there. The far end is underground, so the 11.72 there includes earth above the roof. [Comandante](../../../../pipeline/vision/gonia.py#L64) has an explicit terrace. [Hospital](../../../../pipeline/vision/hospital.py#L52) has a front strip but no comparable treatment of the uphill rear. The [school](../../../../pipeline/vision/school.py#L44) has natural ground 2.36 at corner 34 against its raised main floor at 2.05. Look for excavation evidence, especially behind the building.

## What the calculation can prove

[ground()](../../../../pipeline/vision/canon.py#L160) interpolates four samples of the 10 m grid before construction. On the flat, pavement starts at ground +0.64. It blends all 26 street marks, quay points and, below 6 m, most buildings’ own levels every 8 m at half weight, even where unmeasured. The Mercato uses separate local controls. The recomputation removes only the indicated building’s outline inputs, including its local controls, and rebuilds the near correction. The underlying grid still shares survey sources. No second witness is created.

[Field.paved](../../../../pipeline/vision/town.py#L230) blends towards ground +0.15 on the hills. [Placement](../../../../pipeline/vision/town.py#L2049) uses a low mesh outline and a usually fixed height, including steps in the outline. [Street grading](../../../../pipeline/vision/streets.py#L339) imposes those heights again within 2.6 m, with lip, crossfall and smoothing. The last overlapping target wins before smoothing. These tables diagnose inputs. Actual kerbs and thresholds need their own check after grading.

## Direct test on the street marks

IDs in file order. The first 24 are from the two site sheets. S25 and S26 are estimates from quay photographs. The last column compares at **the mark itself**. This avoids treating a remote difference across a hillside as a local height error. The common uncertainty in the zero relative to sea level is about 0.40 and cancels in relative differences. Plan positions are uncertain by about 2 m. At 11 of 26 marks the absolute difference exceeds 0.15. Even after subtracting the listed vertical margin, six still exceed 0.15 (S02, S03, S05, S12, S19 and S22). All six lie above the written figure.

| ID | Source | Street | E | N | Mark ± reading | P at mark | P − mark |
|---|---|---|---:|---:|---:|---:|---:|
| S01 | incis-28 | pavement E side road NE of A1 | 2703 | -3682 | 4.63 ± 0.03 | 4.659 | +0.029 |
| S02 | incis-28 | pavement corner at main square | 2657 | -3686 | 4.78 ± 0.03 | 5.048 | +0.268 |
| S03 | incis-28 | pavement avenue E side between A1 and B | 2662 | -3720 | 4.10 ± 0.03 | 4.288 | +0.188 |
| S04 | incis-28 | pavement side street N side | 2704 | -3759 | 3.29 ± 0.03 | 3.406 | +0.116 |
| S05 | incis-28 | pavement corner avenue/side street NE | 2671 | -3762 | 3.29 ± 0.03 | 3.572 | +0.282 |
| S06 | incis-28 | pavement side street S side | 2706 | -3768 | 3.30 ± 0.03 | 3.201 | -0.099 |
| S07 | incis-28 | pavement corner avenue/side street SE | 2673 | -3774 | 3.19 ± 0.03 | 3.283 | +0.093 |
| S08 | incis-28 | pavement avenue at B1 | 2677 | -3799 | 2.69 ± 0.03 | 2.713 | +0.023 |
| S09 | incis-28 | pavement corner avenue/second street NE | 2684 | -3824 | 2.22 ± 0.03 | 2.220 | -0.000 |
| S10 | incis-28 | pavement second street N side (2.15 to 2.18) | 2716 | -3821 | 2.15 ± 0.03 | 2.086 | -0.064 |
| S11 | incis-28 | pavement avenue W side | 2650 | -3720 | 4.14 ± 0.03 | 4.232 | +0.092 |
| S12 | incis-28 | pavement corner avenue/side street NW | 2658 | -3764 | 3.29 ± 0.03 | 3.618 | +0.328 |
| S13 | incis-28 | pavement side street W, 2.20 to 3.30 read; 3.30 by comparison of figures | 2620 | -3771 | 3.30 ± 0.30 | 3.337 | +0.037 |
| S14 | incis-29 | pavement E side, N corner | 2922 | -3636 | 5.29 ± 0.03 | 5.325 | +0.035 |
| S15 | incis-29 | pavement E side | 2917 | -3661 | 4.89 ± 0.03 | 5.007 | +0.117 |
| S16 | incis-29 | pavement E side | 2912 | -3687 | 4.49 ± 0.03 | 4.666 | +0.176 |
| S17 | incis-29 | pavement E side, S corner | 2907 | -3717 | 4.07 ± 0.03 | 4.114 | +0.044 |
| S18 | incis-29 | pavement corner N of type 3a | 2905 | -3727 | 3.84 ± 0.03 | 3.949 | +0.109 |
| S19 | incis-29 | pavement W side N of type 1c | 2901 | -3690 | 4.43 ± 0.03 | 4.636 | +0.206 |
| S20 | incis-29 | pavement W side corner (3.885 or 3.985) | 2894 | -3721 | 3.88 ± 0.10 | 4.061 | +0.181 |
| S21 | incis-29 | pavement side street S | 2876 | -3724 | 3.76 ± 0.03 | 3.923 | +0.163 |
| S22 | incis-29 | pavement W side corner at type 1 (4.84 or 4.89) | 2908 | -3647 | 4.84 ± 0.05 | 5.206 | +0.366 |
| S23 | incis-29 | pavement W side N end | 2888 | -3611 | 5.48 ± 0.03 | 5.579 | +0.099 |
| S24 | incis-29 | pavement side street N (4.65 or 4.95) | 2874 | -3656 | 4.65 ± 0.30 | 4.910 | +0.260 |
| S25 | quay-photographs | Town hall, pavement on the quay front | 2690 | -3925 | 1.00 ± 0.35 | 0.946 | -0.054 |
| S26 | quay-photographs | Town hall, pavement at the inner corner | 2675 | -3904 | 1.30 ± 0.40 | 1.115 | -0.185 |

## Pavement at every corner

In source order, starting at 1. At the market 1, 2, 169 and 170 are the ends of the straight runs. The intervening 166 points sample the semicircle. [The ledger](levels-28.csv) carries grid and sheet positions, ground, signed differences, nearest mark to each individual point, its distance and uncertainty. No duplicated closing vertex.

| Building | Corners | Pavement in order |
|---|---:|---|
| rifugio | 1–8 | 14.858 · 15.762 · 16.372 · 22.116 · 21.018 · 15.510 · 15.623 · 14.666 |
| comandante-16 | 1–10 | 8.776 · 8.638 · 7.329 · 7.128 · 7.025 · 5.667 · 6.386 · 6.224 · 7.824 · 8.240 |
| comandante-16 | 11–14 | 9.650 · 9.591 · 8.707 · 10.733 |
| hospital | 1–10 | 10.065 · 9.808 · 10.014 · 10.560 · 10.670 · 11.252 · 11.194 · 14.151 · 13.295 · 11.848 |
| hospital | 11–20 | 11.590 · 12.721 · 12.349 · 11.114 · 10.926 · 12.448 · 11.499 · 10.211 · 10.182 · 11.399 |
| hospital | 21–30 | 11.440 · 11.325 · 10.276 · 10.306 · 11.608 · 11.302 · 10.160 · 10.067 · 10.032 · 9.167 |
| hospital | 31–40 | 9.143 · 9.040 · 9.214 · 9.266 · 9.915 · 9.591 · 9.536 · 9.254 · 9.206 · 9.119 |
| hospital | 41–44 | 9.159 · 9.506 · 9.668 · 9.707 |
| casarossa-27 | 1–10 | 1.425 · 1.244 · 1.281 · 1.223 · 1.577 · 1.595 · 1.736 · 1.529 · 2.225 · 1.596 |
| casarossa-27 | 11–18 | 0.921 · 1.025 · 0.906 · 0.923 · 1.031 · 1.136 · 1.157 · 1.323 |
| school | 1–10 | 0.990 · 0.982 · 0.992 · 1.016 · 1.052 · 1.056 · 1.076 · 1.070 · 1.078 · 1.115 |
| school | 11–20 | 1.115 · 1.124 · 1.120 · 1.130 · 1.145 · 1.159 · 1.167 · 1.176 · 1.178 · 1.447 |
| school | 21–30 | 1.452 · 1.464 · 1.477 · 1.488 · 1.489 · 1.481 · 1.430 · 1.422 · 1.183 · 1.647 |
| school | 31–38 | 1.710 · 1.806 · 1.954 · 2.210 · 1.640 · 1.477 · 1.287 · 1.012 |
| market | 1–10 | 1.232 · 1.407 · 1.409 · 1.412 · 1.415 · 1.417 · 1.419 · 1.422 · 1.424 · 1.426 |
| market | 11–20 | 1.429 · 1.431 · 1.433 · 1.435 · 1.437 · 1.440 · 1.442 · 1.444 · 1.447 · 1.449 |
| market | 21–30 | 1.452 · 1.454 · 1.457 · 1.460 · 1.463 · 1.466 · 1.470 · 1.473 · 1.476 · 1.480 |
| market | 31–40 | 1.484 · 1.487 · 1.491 · 1.495 · 1.498 · 1.502 · 1.505 · 1.509 · 1.512 · 1.515 |
| market | 41–50 | 1.517 · 1.520 · 1.523 · 1.525 · 1.528 · 1.531 · 1.533 · 1.536 · 1.538 · 1.541 |
| market | 51–60 | 1.544 · 1.547 · 1.550 · 1.552 · 1.556 · 1.559 · 1.562 · 1.565 · 1.569 · 1.572 |
| market | 61–70 | 1.576 · 1.580 · 1.584 · 1.588 · 1.591 · 1.595 · 1.599 · 1.604 · 1.608 · 1.612 |
| market | 71–80 | 1.616 · 1.620 · 1.624 · 1.627 · 1.631 · 1.635 · 1.639 · 1.642 · 1.646 · 1.649 |
| market | 81–90 | 1.652 · 1.655 · 1.658 · 1.661 · 1.663 · 1.665 · 1.668 · 1.670 · 1.672 · 1.675 |
| market | 91–100 | 1.677 · 1.679 · 1.681 · 1.682 · 1.684 · 1.686 · 1.687 · 1.689 · 1.691 · 1.692 |
| market | 101–110 | 1.694 · 1.696 · 1.697 · 1.699 · 1.701 · 1.703 · 1.705 · 1.707 · 1.709 · 1.711 |
| market | 111–120 | 1.713 · 1.716 · 1.718 · 1.721 · 1.723 · 1.726 · 1.729 · 1.731 · 1.734 · 1.737 |
| market | 121–130 | 1.739 · 1.742 · 1.744 · 1.747 · 1.749 · 1.751 · 1.752 · 1.754 · 1.755 · 1.755 |
| market | 131–140 | 1.756 · 1.755 · 1.755 · 1.754 · 1.753 · 1.752 · 1.750 · 1.748 · 1.746 · 1.744 |
| market | 141–150 | 1.741 · 1.739 · 1.736 · 1.733 · 1.731 · 1.728 · 1.725 · 1.722 · 1.719 · 1.717 |
| market | 151–160 | 1.714 · 1.711 · 1.709 · 1.706 · 1.704 · 1.702 · 1.699 · 1.697 · 1.695 · 1.693 |
| market | 161–170 | 1.691 · 1.688 · 1.686 · 1.684 · 1.683 · 1.681 · 1.679 · 1.678 · 1.676 · 1.643 |
| villa-02 | 1–10 | 3.778 · 4.212 · 4.206 · 4.187 · 4.167 · 4.126 · 3.977 · 4.029 · 4.002 · 3.978 |
| villa-02 | 11–19 | 3.830 · 3.844 · 3.807 · 3.767 · 3.547 · 3.574 · 3.599 · 3.651 · 3.712 |
| villa-01 | 1–10 | 4.389 · 4.426 · 4.687 · 4.709 · 4.830 · 4.863 · 4.928 · 4.939 · 4.971 · 5.035 |
| villa-01 | 11–20 | 5.040 · 5.057 · 4.998 · 5.002 · 4.855 · 4.810 · 4.766 · 4.762 · 4.777 · 4.658 |
| villa-01 | 21–26 | 4.823 · 4.423 · 4.427 · 4.379 · 4.353 · 4.359 |
| villa-04 | 1–10 | 3.002 · 2.973 · 2.912 · 2.899 · 2.791 · 2.784 · 2.760 · 2.373 · 2.357 · 2.357 |
| villa-04 | 11–20 | 2.274 · 2.294 · 2.269 · 2.274 · 2.301 · 2.332 · 2.431 · 2.450 · 2.461 · 2.534 |
| villa-04 | 21–28 | 2.538 · 2.719 · 2.734 · 2.828 · 2.838 · 2.827 · 2.964 · 2.997 |
| barracks | 1–10 | 0.922 · 0.805 · 0.907 · 0.915 · 1.496 · 1.429 · 1.244 · 1.241 · 1.049 · 1.049 |
| warehouse-25 | 1–6 | 0.866 · 0.934 · 0.945 · 1.487 · 1.137 · 0.789 |
| cinema | 1–10 | 1.241 · 1.230 · 1.215 · 1.191 · 1.164 · 1.152 · 1.120 · 1.099 · 1.083 · 1.074 |
| cinema | 11–20 | 1.081 · 1.079 · 1.081 · 1.086 · 1.094 · 1.063 · 1.231 · 1.249 · 1.271 · 1.294 |
| cinema | 21–21 | 1.336 |
| mattantou-29 | 1–10 | 2.569 · 2.242 · 2.291 · 2.113 · 2.117 · 2.762 · 2.707 · 2.733 · 2.734 · 2.705 |
| mattantou-29 | 11–12 | 2.654 · 2.628 |
| church | 1–10 | 2.740 · 2.751 · 2.727 · 2.745 · 2.736 · 2.874 · 2.881 · 2.899 · 2.910 · 2.925 |
| church | 11–20 | 2.938 · 2.958 · 2.970 · 2.969 · 2.954 · 3.015 · 3.125 · 3.132 · 3.252 · 3.106 |
| church | 21–30 | 3.073 · 3.047 · 3.039 · 2.963 · 2.964 · 2.924 · 2.829 · 2.821 · 2.804 · 2.782 |
| church | 31–31 | 2.770 |
| iceworks-28 | 1–8 | 1.781 · 1.782 · 1.793 · 1.829 · 2.139 · 1.787 · 1.777 · 1.756 |
| palazzina-07 | 1–10 | 4.453 · 4.549 · 4.574 · 4.571 · 4.517 · 4.419 · 4.433 · 4.415 · 4.272 · 4.259 |
| palazzina-07 | 11–16 | 4.160 · 4.197 · 4.231 · 4.264 · 4.311 · 4.316 |
| palazzina-05 | 1–10 | 5.235 · 5.166 · 5.153 · 5.140 · 5.118 · 5.124 · 4.997 · 4.991 · 4.982 · 4.985 |
| palazzina-05 | 11–18 | 4.974 · 4.967 · 5.029 · 5.072 · 5.072 · 5.176 · 5.187 · 5.231 |
| regina | 1–10 | 5.073 · 5.065 · 5.454 · 5.514 · 5.206 · 5.203 · 5.202 · 5.180 · 5.180 · 5.178 |
| villa-03 | 1–10 | 3.438 · 3.432 · 3.442 · 3.460 · 3.497 · 3.514 · 3.617 · 3.709 · 3.721 · 3.757 |
| villa-03 | 11–20 | 3.806 · 3.964 · 3.884 · 3.813 · 3.724 · 3.771 · 3.771 · 3.755 · 3.738 · 3.711 |
| villa-03 | 21–26 | 3.673 · 3.641 · 3.628 · 3.615 · 3.494 · 3.496 |
| palazzina-06 | 1–10 | 4.737 · 4.911 · 4.926 · 4.916 · 4.928 · 4.902 · 4.891 · 4.881 · 4.793 · 4.802 |
| palazzina-06 | 11–19 | 4.753 · 4.743 · 4.632 · 4.642 · 4.628 · 4.654 · 4.670 · 4.691 · 4.718 |
| palazzina-10 | 1–10 | 4.458 · 4.114 · 4.092 · 4.096 · 4.119 · 4.119 · 4.133 · 4.130 · 4.246 · 4.251 |
| palazzina-10 | 11–17 | 4.359 · 4.362 · 4.458 · 4.456 · 4.466 · 4.454 · 4.474 |
| townhall | 1–10 | 0.900 · 0.901 · 0.922 · 0.967 · 0.960 · 1.119 · 1.130 · 1.208 · 1.171 · 1.182 |
| townhall | 11–20 | 1.186 · 1.182 · 1.168 · 1.181 · 1.233 · 1.226 · 1.285 · 1.307 · 1.309 · 1.304 |
| townhall | 21–30 | 1.294 · 1.315 · 1.175 · 1.165 · 1.144 · 1.128 · 1.094 · 0.949 · 0.949 · 0.935 |
| townhall | 31–33 | 0.925 · 0.921 · 0.910 |
| customs | 1–5 | 1.172 · 1.319 · 1.331 · 1.140 · 1.097 |
| palazzina-09 | 1–10 | 5.217 · 5.150 · 5.114 · 5.091 · 5.019 · 5.081 · 5.110 · 5.122 · 5.193 · 5.168 |
| palazzina-09 | 11–16 | 5.236 · 5.309 · 5.315 · 5.305 · 5.281 · 5.285 |
| workers-14 | 1–10 | 1.686 · 1.687 · 1.779 · 1.781 · 1.771 · 1.771 · 1.680 · 1.679 · 1.588 · 1.588 |
| workers-14 | 11–14 | 1.494 · 1.494 · 1.484 · 1.484 |
| workers-13 | 1–10 | 2.144 · 2.144 · 2.233 · 2.208 · 2.199 · 2.189 · 2.107 · 2.112 · 2.026 · 2.018 |
| workers-13 | 11–14 | 1.933 · 1.941 · 1.932 · 1.948 |
| club | 1–10 | 1.074 · 1.055 · 1.040 · 1.135 · 1.147 · 1.269 · 1.291 · 1.361 · 1.155 · 1.149 |
| club | 11–12 | 1.151 · 1.079 |
| hotel | 1–10 | 1.250 · 1.205 · 1.200 · 1.195 · 1.191 · 1.187 · 1.181 · 1.161 · 1.192 · 1.192 |
| hotel | 11–20 | 1.218 · 1.217 · 1.216 · 1.216 · 1.215 · 1.215 · 1.305 · 1.248 · 1.152 · 1.139 |
| hotel | 21–23 | 1.140 · 1.202 · 1.201 |
| workers-15 | 1–10 | 1.208 · 1.319 · 1.316 · 1.323 · 1.278 · 1.269 · 1.212 · 1.220 · 1.176 · 1.043 |
| gonia-26 | 1–5 | 0.945 · 0.957 · 0.966 · 1.056 · 1.078 |
| workers-11 | 1–10 | 2.104 · 2.099 · 2.063 · 1.977 · 1.980 · 1.966 · 1.979 · 1.964 · 1.989 · 2.005 |
| workers-11 | 11–18 | 2.039 · 2.024 · 2.052 · 2.067 · 2.082 · 2.095 · 2.099 · 2.186 |
| workers-12 | 1–10 | 2.235 · 2.104 · 2.105 · 2.096 · 2.122 · 2.131 · 2.167 · 2.158 · 2.192 · 2.329 |
| balilla | 1–10 | 1.419 · 1.434 · 1.527 · 1.536 · 1.567 · 1.587 · 1.585 · 1.509 · 1.524 · 1.439 |
| balilla | 11–11 | 1.434 |
| palazzina-08 | 1–10 | 3.765 · 3.835 · 3.856 · 3.875 · 3.882 · 3.899 · 3.894 · 3.900 · 3.859 · 3.854 |
| palazzina-08 | 11–19 | 3.840 · 3.843 · 3.797 · 3.791 · 3.784 · 3.767 · 3.776 · 3.761 · 3.760 |
