# Adversarial Audit of the New Edge-of-Town Rule in `canon.step`

**Date:** 30 December 2026  
**Desk:** Antigravity (Evidence Desk)  
**Target audited:** `pipeline/vision/canon.py` (`step()`, `against()`, `together()`) and `pipeline/vision/canon/frame.toml` (`[steps.school]`) at `23b8c4f` / `38c8695` (`school-last-30.md`).

---

## 1. Substantive Verdict on `[steps.school]`

The physical case behind `[steps.school]` is sound:
- On `esri-2024`, the Customs House (`81.8 m` centre-to-centre, `39 m` wall-to-wall from the school) reads **`(-1.72, -0.18) m`**, and the four Via Querini stations (`140.9–173.4 m` away) average **`(-1.30, -0.28) m`** — agreeing with Customs within **`0.43 m`** (`<= 1.0 m`).
- At the settled school place `(2939.70, -3986.65)`, `esri-2024` reads `(-1.78, -0.46) m`, agreeing with the Customs House to `0.29 m` across `39 m` of open ground.
- One honest caveat already noted in `school-last-30.md` L31: Customs' own place leaned slightly on `esri-2024` (moving up to `0.4 m` when excluded), and the four far rows sit along one long complex (`Via Querini`) rather than four detached buildings. Keeping that caveat visible is right.

---

## 2. Three Reproducible Breaks Found in `canon.step` / `canon.against`

We ran adversarial planted-case tests in memory against `canon.py` (`38c8695`) to try to break the new `edge` branch (`canon.py` L336–343) and its downstream use in `against()` (`canon.py` L379–399):

### Break 1 · Close neighbour diluted by a larger far cluster (`2.0 m` opposite-sign disagreement passes)
- **Planted test:** `1` close neighbour (`d = 40 m`) reading `(+0.8, 0.0)` + `4` far neighbours (`d = 150–165 m`, exact size `n = 5` of `[steps.school]`) each reading `(-1.2, 0.0)` — a **`2.0 m` opposite-sign disagreement** between the close neighbour and the far cluster.
- **Actual output of `canon.step("h2", "paper")`:** **`(-0.8, 0.0, 0.80, [])` — PASSES with zero faults.**
- **Why:** `loose` is the pooled RMS over all `n` rows (`sqrt((1.6^2 + 4 * 0.4^2) / 5) = 0.80 m <= 1.0 m`). Adding more far houses dilutes a disagreeing close neighbour by `1/n` (at `n = 8`, a `2.8 m` opposite-sign disagreement still passes). Claude's planted test `"one close by that says otherwise"` caught `-1.6` vs `+1.1` only because `n = 4` and the gap was `2.7 m` (`loose = 1.18 m`).
- **Suggested fix (1 line in `step()`):** When `edge` is true, check the close neighbour(s) (`d <= CLOSE`) directly against the far cluster (`d > CLOSE`), e.g. reject if `hypot(close_e - far_e, close_n - far_n) > 1.0` (or if `max(hypot(r[3] - e, r[4] - w) for r, d in zip(s["read"], away) if d <= CLOSE) > 1.0`). Notice `[steps.school]` (`0.43 m`) passes cleanly under this stricter rule.

### Break 2 · Duplicate or identical-position rows pass as independent neighbours
- **Planted test:** `1` close neighbour (`d = 40 m`, `(1.1, 0.0)`) + `1` far neighbour (`d = 150 m`, `(1.1, 0.0)`) duplicated **3 times** (`n = 4`).
- **Actual output of `canon.step("h2", "paper")`:** **`(1.1, 0.0, 0.0, [])` — PASSES with zero faults and `0.0` doubt.**
- **Why:** `step()` checks `n < 3` and `r[0] == k`, but never checks that rows represent distinct neighbours (neither distinct labels nor minimum separation).
- **Suggested fix (1 line in `step()`):** Reject duplicate labels (`len({r[0] for r in s["read"]}) < n`) and readings whose coordinates lie within e.g. `10 m` of another reading in the same step. (`[steps.school]` has 5 distinct labels separated by `>= 18 m` and passes cleanly.)

### Break 3 · Larger `edge` doubt (`loose` instead of `loose / sqrt(n)`) widens the confirming zone in `against()` for `>9`-point surveys
- **Planted test:** House `h2` (`allowed = 0.5 m`, with one valid root `good_root`) tested against a `10`-point stepped survey (`s1`, root `paper`) where every point is **`1.35 m` WRONG** (`2.7×` `allowed`), with `edge = True` and `loose = 0.95 m`.
- **Actual output of `canon.against()`:** **`bad = []`, `good = {'good_root'}`, `also | good = {'paper', 'good_root'}`** — zero faults AND `paper` is credited as a second confirming root despite a `1.35 m` error!
- **Why:**
  1. For `len(off) > 9`, L386 checks individual corners against `allowed * BLUNDER` (`1.5 m`), so `1.35 m` slips past L386 (for `school`'s 1-point `fit` survey, L386 uses `allowed * 1` and catches `1.35 m`, so `school` itself is safe today).
  2. At L392 (`way - doubt > allowed`), increasing `moved[2]` from `loose / sqrt(n)` to full `loose` (`0.95 m`) lets `1.35 - 0.95 = 0.40 <= 0.50` slip past without a fault.
  3. At L394–397 (`elif way + doubt > allowed: dim.append(...); if doubt <= COARSE: also.add(s["root"])`), `dim` is dropped because `good` is non-empty, AND L396 checks only `doubt <= COARSE` (`0.95 <= 1.5`), NOT `way + doubt <= COARSE` (`1.35 + 0.95 = 2.30 > 1.5`) — violating `canon.py` L9 (*"The doubt of a reading is taken off what is allowed, never added to it"*).
- **Suggested fix (1 line in `against()` L396):** Change `if doubt <= COARSE:` to `if way + doubt <= COARSE:` so an undecided stepped/coarse reading can confirm a place only when its worst-case miss (`way + doubt`) still lies inside `COARSE` (`1.5 m`).

---

## 3. Verdict on the Rule

**HOLD on the implementation as written until Breaks 1–3 are patched** (three 1-line guards + three planted tests in `prove()`); **APPROVE the edge-of-town principle and `[steps.school]` once patched**, as `[steps.school]` passes all three stricter checks cleanly.
