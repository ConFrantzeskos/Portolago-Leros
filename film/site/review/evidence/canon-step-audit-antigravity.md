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

---

## 4. Second-Round Audit of Mended `canon.step` & `canon.against` (`9c45c63`) — YES (PASS)

**Date:** 30 December 2026  
**Target audited:** `pipeline/vision/canon.py` at `9c45c63` (L325–407).

### 4.1 Re-audit verdict: **YES (PASS)**
All three breaks from Section 2 are cleanly closed:
- **Break 1 closed (`L339–340, L344`):** `apart` compares every near neighbour (`d <= CLOSE`) directly against the mean of the far neighbours (`d > CLOSE`) and rejects `apart > 1.0 m`.
- **Break 2 closed (`L341, L344`):** `twice` rejects duplicate neighbour names and any two rows within `10.0 m` of each other.
- **Break 3 closed for stepped pictures (`L400`):** `if (way + doubt if moved else doubt) <= COARSE:` prevents a stepped picture from using its own `edge` doubt to widen the confirming band beyond `COARSE = 1.5 m`.
- **Tests:** `canon.prove()` passes all `66` planted cases. Five further adversarial probes (`3 close + 1 far`, `2 close + 2 far`, cancelling far cluster `±0.99 m`, non-edge `1.5 m` outlier, and empty `read = []`) all behaved cleanly except one non-blocking defensive corner: an empty `read = []` hits `ZeroDivisionError` on `L334` before `L343` checks `n < 3` (an optional 1-line `if not n:` guard prevents a crash on malformed TOML).

### 4.2 Ruling on the three unstepped coarse witnesses (`villa-02`, `hospital`, `workers-14`)

Exact readings from `canon.misses()` / `canon.against()` at `9c45c63`:

| Building | `allowed` | Coarse survey (`root`) | `way` (m) | `doubt` (m) | `way + doubt` (m) | Ruling |
|---|---:|---|---:|---:|---:|---|
| **`villa-02`** | `1.0 m` | `site_sheet` (`incis`, `n = 11`) | **`0.529`** (`e=-0.31, n=-0.43`) | `0.985` | `1.514` | **YES — valid second witness.** Central miss (`0.53 m`) is well inside `allowed = 1.0 m` and `COARSE = 1.5 m`; it crosses `1.5 m` by only `14 mm` because the sheet's conservative `0.98 m` uncertainty is added on top. |
| **`hospital`** | `1.0 m` | `microsoft` (`microsoft`, `n = 16`) | **`1.276`** (`e=+1.07, n=+0.69`) | `0.849` | `2.124` | **YES (coarse confirmation only).** `1.28 m <= COARSE (1.5 m)` confirms the hospital stands where `esri-2024` puts it and not elsewhere, outside the `0.5 m` town centre. |
| **`workers-14`** | `1.5 m` | `microsoft` (`microsoft`, `n = 4`) | **`1.861`** (`e=+1.28, n=+1.35`) | `0.849` | `2.709` | **NO — NOT a valid second witness.** Its central reading (`1.86 m`) already exceeds BOTH `COARSE = 1.5 m` and `workers-14`'s own `allowed = 1.5 m`. It slipped past `L400` only because `L400` tests `doubt <= COARSE` (`0.85 <= 1.5`) without checking `way <= COARSE`. |

**Recommended clean rule for `canon.py` L400:**
```python
if (way + doubt if moved else max(way, doubt)) <= COARSE:
```
- For **stepped pictures (`moved`)**, keeps your stricter `way + doubt <= COARSE`.
- For **unstepped coarse witnesses**, requires **both** `way <= COARSE` and `doubt <= COARSE` — which keeps `villa-02` (`max(0.53, 0.98) = 0.98 <= 1.5`) and `hospital` (`max(1.28, 0.85) = 1.28 <= 1.5`) confirmed, while rightly dropping `workers-14`'s `1.86 m` Microsoft outline so `workers-14` receives either a real second witness (`air-1940` / ground photograph) or an honest `not_known` gap (`C`/`D`).

