# Blind Review of Ground `370`, Layers 2–4 Votes, and Balilla `371` Verdict

**Date:** 30 December 2026  
**Desk:** Antigravity (Evidence Desk)  
**Target commits reviewed:** `7239c58` (merged Codex `370` ground and `371` Casa del Balilla third window)  
**Companion blind sheet:** [`school-o0626-antigravity.md`](school-o0626-antigravity.md) · [`o0626-ties.json`](o0626-ties.json) (written blind before opening [`ground-30.md`](../survey/ground-30.md), [`wall-check.md`](../survey/wall-check.md), or Claude's sealed `O0626` answer `027f9fb77e9a7fac9a244978381aca78ca6d5d73f9a7a38952664bcc6e719def`).

---

## 1. Blind Audit of Codex `370` Ground

Every component was built locally from `7239c58` (`school_370.blend`, `283` objects; cropped `town.build(["villas"], grey=True)` for `ease_banks`), inspected against plain photographs and 3D clay views first, and compared with [`ground-30.md`](../survey/ground-30.md) only after our numbers were recorded.

### 1.1 Sea wall (`s = 340` to mole) and promenade kerb
- **True built edges checked:** outer sea-wall coping (`raw_wall`, `Z = 0.82 m`) and outer footpath kerb (`pback + 0.32 m`, total footpath width `3.00 m` opposite the Customs House opening smoothly to `3.40 m` at the bend before the school, then tapering over `20 m` to `2.18 m` at both quay joins).
- **Fit across four photographs (`E0050`, `E0051`, `O0693`, `O0626`):**
  - The five-arc plan curve from `s = 340` to the mole fits `O0693` within `~0.15–0.35 m`, tracks `E0050` cleanly along the straight and into the bend, sits `~0.4–0.5 m` seaward at the bend apex on `E0051`, and follows the `O0626` coping and kerb closely (the built kerb runs directly under the front tyres of the three parked cars in `O0626`).
  - **Coping height (`Z_wall`):** `town.py` sets `QUAY + 0.02 = 0.82 m`. `E0050` (`H = 4.0 m`, sharpest vertical lever) and `O0626` jointly favour **`Z_coping = 0.95 ± 0.10 m`** (`0.82 m` sits `~0.13 m` low on both, inside the `±0.4 m` sea-datum uncertainty of `about.toml`; raising `QUAY` by `+0.10` to `+0.15 m` is an optional later refinement that centres `E0050` and `O0626` without hurting `O0693` or `E0051`).
- **Agreement with `ground-30.md`:** Both readers agree on the five-arc plan line, the `3.0 → 3.4 m` footpath widening, and that the return beyond `s = 501` and both `20 m` end tapers are inferred rather than photographed at the joint.

### 1.2 Joins with both quays
- Checked in plan at both the west naval-quay join and east mole join: `town_wall` meets `working_quays` within **`0.020 m`** at both endpoints, with smooth `20 m` cubic width tapers to `2.18 m` and **zero triangular slits or unclosed gaps**. `nettest.py` passes (`NET OK`).

### 1.3 Elementary School on `E0051`, `O0693`, and `O0626`
- `canon.py` passes `53/53` planted-fault checks, while still raising **5 Places flags on `school`**.
- Codex `370` moved `school.grid` (ring-court centre `sheet = [54.40, 26.45]`) to `(2939.50, -3986.07)` (`+1.53 m E, +0.58 m N` from pre-370) with `allowed = 0.5 m`.
- Our independent blind 3-photo bundle (`E0051` + `O0693` [6 verified 4× marks including all 3 nursery drum portholes] + fresh full-width `O0626` [`fit_rms = 0.938 px`, `17/17` inliers, Customs held out]; full table in [`school-o0626-antigravity.md`](school-o0626-antigravity.md)) puts the school **south-east of `370`**:
  - **Customs free within `±0.8 m`:** **`grid = (2940.81, -3987.47)`**, `level = 1.22 ± 0.12 m` (`1.30 m` fits equally well), `turn = -104.37°` (`-103.90°` free), **`1σ` margin `0.64 m` along `az 120°` × `0.29 m` across (`az 30°`)**, Customs shift `(+0.59, -0.49) m`.
  - **Customs fixed at canon:** **`grid = (2940.01, -3986.72)`**, `level = 1.21 m`, `1σ = 0.28 m × 0.17 m` — still `0.83 m` SE of `370`.
  - **All three leave-one-out pairs (`Customs free ±0.8 m`):** `NO O0626 = (2941.76, -3988.10)` (`1σ = 1.78 m @ 133° × 0.39 m`), `NO O0693 = (2939.61, -3987.34)`, `NO E0051 = (2941.30, -3987.27)`. Every LOO pair sits south of `370`.
- On `O0626`, `370`'s northward move pushes the central-block corner and upper window **`~23 px` (`~1.2 m`) too far right (north)** and lifts the 500 px classroom street parapet `~8–10 px` too high. Furthermore, `allowed = 0.5 m` is tighter than the `~0.6–0.8 m` uncertainty contributed by the Customs House margin (`1.0 m` is honest until Customs settles), and the jagged plot step at the school end (`17a7448`) remains open.

### 1.4 Earth banks behind Villas `A1`, `B`, and `A` (`town.Field.ease_banks`)
- Verified on the live `town.build(["villas"], grey=True)` mesh and 3D clay renders around `villa-01` (`A1`), `villa-02` (`B`), and `villa-03` (`A`):
  - **`133` terrain grid vertices** eased (`max_dz = 0.240 m`, `mean = 0.104 m`), matching `ground-30.md`.
  - **Footpath completely untouched:** `min_dist_moved_to_walk_m = 1.866 m`.
  - **Mesh cleanliness:** `0` non-manifold edges and `0` zero-area faces on `Town ground`.
  - The backs of `A1`, `B`, and `A` read smoothly in clay; as `ground-30.md` notes, a local steep patch remains beside `B`'s last pier, which does not break the street or walk.

---

## 2. Votes on Ground Layers 2, 3, and 4 (against `canon/about.toml`)

| Layer | Vote | Basis and required notes |
| --- | --- | --- |
| **Layer 2 · Water's edge (`edge.toml`)** | **YES (PASS)** | Five-arc bend (`340`–mole) passes on `E0050`, `E0051`, `O0693`, and `O0626`; both quay joins close to `0.020 m` with no slits; `about.toml` `[edge]` accurately keeps the three short spans, thin jetty, naval corner, north-quay jetty, and coping width open. **Suggested 1-line addition to `about.toml` `[edge]`:** note that the return to the mole beyond `s = 501` and both `20 m` promenade end tapers are inferred (`ground-30.md`). Optional later tweak: `Z_coping = 0.95 ± 0.10 m` vs current `0.82 m` (inside `±0.4 m` datum margin). |
| **Layer 3 · Streets (`streets.toml`)** | **YES (PASS)** | Shared kerb line (`3.00 m` opposite Customs, `3.40 m` at school bend, smooth `20 m` tapers to `2.18 m` at both quays) aligns across `E0050`, `E0051`, `O0693`, and `O0626`; `nettest.py` passes (`NET OK`); `ease_banks` behind `A1`/`B`/`A` leaves the footpath untouched (`min_dist = 1.866 m`, `0` mesh faults). `about.toml` `[streets]` honestly records the open kerbs north of the market / west of the square, the northern avenue shift, and carriageway surfacing. *(When `school` settles, inspect the plot-end jagged step `17a7448` before final ground freeze.)* |
| **Layer 4 · Places (`places.toml`)** | **HOLD (NO for now — `school` only)** | Every other centre building stands inside margin, but `canon.py` still flags `school` (`5` flags) and our blind 3-photo solution (`O0626` + `O0693` + `E0051`) puts `school` **`0.83–1.92 m` SE of `370`** (`~23 px` / `~1.2 m` south on `O0626`), with `allowed = 0.5 m` too tight. **Hold Layer 4 until Claude unseals sha256 `027f9fb77e9a7fac9a244978381aca78ca6d5d73f9a7a38952664bcc6e719def`, `school`'s place and margin are settled, and the `17a7448` plot step is checked.** |

---

## 3. Blind Verdict on Casa del Balilla Third Window (`371`) — **PASS**

Built `/tmp/e128_ground/balilla_new.blend` (`32` objects) from `7239c58` and judged blind on plain vs red 4× overlays on `O0619`, `O0638`, `O0626`, and `air-1940` before opening [`balilla-east-30.md`](../survey/balilla-east-30.md):

- **Geometry audit (`mesh_audit.py blend`):** **`0` floating/gapped objects, `0` topology faults, `0` thin sheets, `0` albedos `> 0.80`** (`1` object supported on another piece, `2` high barrel pieces unjudged).
- **Photographic alignment (`O0619`, `O0638`, `O0626`, `air-1940`):** The new third window on the east drum beside the porch, its vertical pier strip, and both extended horizontal string-course bands line up cleanly across `O0619`, `O0638`, `O0626`, and `air-1940` (post-blind check with `balilla-east-30.md`: `+0.17 px` on `O0619`, `-0.09 px` on `O0638`, `-2.17 px` on `air-1940`). Keeping the middle opening anchored to the two street views (`O0619`, `O0638`) and retaining the three barrels is sound.
- **Verdict:** **PASS — Casa del Balilla shell passes** (ready for Claude to record on `shells.toml` and `board.md`, bringing passed shells to **6 of 19**).
