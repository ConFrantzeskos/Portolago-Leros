# Blind Verdict on San Francesco and Canonica (`373`) — **PASS**

**Date:** 30 December 2026  
**Desk:** Antigravity (Evidence Desk)  
**Target reviewed:** `pipeline/vision/church.py` at `23a6709` (merged Codex `373`, `ee1377b`)  
**Blind procedure:** Plain prints (`W0126`, `O0616`, `W0123`, `O0624`, `O0638`) were inspected and magnified (`3×–4×`) first, independent camera solves were fit from church masonry via `pipeline/engine/photogrammetry.py` (holding out the cross, shoulders, and Canonica openings), and 3D overlays plus clay views of `church_373.blend` were audited before opening [`church-front-30.md`](../survey/church-front-30.md).

---

## 1. Plain-Print Readings & Model Verification

### 1.1 Cross and two shoulders under the cross (`W0126`, `O0624`)
- **Plain print (`W0126`, `3×` crop):** The cross stands near the front edge of the bell-tower head on a symmetrical two-stepped plinth (shoe) showing two crisp shoulders above the top ashlar course: a wider lower base step resting on the tower crown and a narrower upper collar directly under the vertical shaft.
- **Model check (`church.py` L473–478, `cross_y = 0.44 m`, lower step `±0.22` to `16.57 m`, upper step `±0.16` to `16.74 m`, tip `19.15 m`, arms `±0.74` at `18.52–18.64 m`):**
  - Independent `W0126` fit (cross held out): horizontal cross alignment is **`dx = +1.2 to +2.4 px`** (`~0.02–0.03 m`), cross tip **`dy = -2.6 px`**, arms **`dy = -4.9 to -6.4 px`** (with church-only + Canonica fit, `fit_rms = 4.51 px`, `held_rms = 3.69 px`; post-blind comparison with Codex's crop-free `W0126` camera gives `-0.01, +1.13 px` relative to the five masonry marks).
  - Visually on the 3D mesh overlay (`sbs_W0126_cross.jpg`), the front faces of **both stepped shoulders** (`y = 0.22` and `y = 0.28`) rise cleanly above the front tower coping and match the silhouette of the plain print (note: projecting only the axis plane `y = 0.44` makes the lower step appear hidden behind the coping at the `+11°` upward angle, whereas the true 3D cube front at `y = 0.22` clears the skyline as photographed).
  - On `O0624` (`avenue-north-1950s`), the church tower carries the known distant-camera offset (`~+29 px` right, `~+15 px` down), while the cross stands cleanly centred and properly scaled relative to the tower head (`-1.6, -0.7 px`).

### 1.2 Canonica opening count and bend (`O0616`, `W0126`)
- **Blind plain-print count on `O0616` (`4×` crop, left to right from the church's three-slit flank):**
  1. **1 high horizontal window** next to the church flank (`u ≈ 862..878`, hidden behind the nave in `W0126`),
  2. **1 tall door** (`u ≈ 896..907`; on `W0126`, right jamb and transom bar align cleanly after Codex's `+0.11 m` shift, and the four marble steps bond back cleanly to the wall),
  3. **2 straight-front windows** (`W1` at `u ≈ 932..943`, `W2` at `u ≈ 968..979`; matching `W0126` to `dx = -1.3 to +2.0 px`),
  4. **2 windows on the curved bend** (`Bend #1` at `u ≈ 991..1000`, `Bend #2` at `u ≈ 1009..1020`, with completely pale, blank masonry further round the curve where a third window would fall),
  5. **2 windows on the straight east flank** (`Side #1` at `u ≈ 1083..1094`, `Side #2` at `u ≈ 1116..1127`).
  - **Total = 8 openings.** Exact match with `church.py`.
- **Spacing note on `O0616`:** Relative to `W1`, `W2`, and `Bend #1`, model `B2` (`at[3] + 2.43`) sits `~5–6 px` (`~0.5–0.7 m`) left of Photo Bend #2 (`u = 1009..1020`) — fully matching Codex's candid caveat in `church.py` and `church-front-30.md` that *the count is better supported than the arc spacing*.

### 1.3 Far opening on the bombed flank (`W0123`, 1950)
- **Independent church-only eye-height camera (`H = level + 1.60 m`, `f = 1130 px`, `fit_rms = 2.01 px`, zero Canonica ties):**
  - Confirms the three tall nave slit windows (`1–3 px`), places `DOOR` on the doorway behind the standing men (`-7 px`), places `W1` `24 px` left of the clear window right of the left eucalyptus trunk (`u = 711..732`), places `W2` `25 px` left of the obscured window behind the right trunk, puts narrow foreshortened `B1` (`u = 805..814`) behind the dark foliage/stone pier, and puts `B2` (`u = 824..849`, `25 px` wide) `~29 px` left of the wide far opening (`u = 853..893`, `~40 px` wide).
  - Forcing `W1` onto `711..732` (`f = 792 px`, `fit_rms = 3.73 px`, tower top blowing up to `-12.2 px`) pushes `B1` onto the far opening and leaves `B2` on **completely solid, sunlit, intact stone ashlar** (`u = 893..945`) — which rules out any extra bend opening to the right of `u = 893`.
- **Conclusion on the far opening:** The unobstructed blank masonry to the right of `u = 893` confirms independently that **no third opening exists on the eastern half of the bend**. The far opening (`u = 853..893`) corresponds to opening 6 (`B2`, likely visually widened on its left by tree shadow or sitting slightly further round the arc). Both our blind solve and Codex's `church-front-30.md` (`23–25 px` lever shift without Canonica controls) independently confirm `W0123` cannot lock the exact arc stations alone; keeping the spacing provisionally marked until a direct side photograph or as-built plan surfaces is the right call.

---

## 2. Geometry & Mesh Audit (`church_373.blend`)

- Built `church_373.blend` (`15` objects) via `bench.py build church` and checked four clay views (`clay_front_quarter`, `clay_cross_shoulders`, `clay_canonica_bend`, `clay_canonica_steps`): plinth returns are clean, Canonica stair backs are closed solid to the wall, cross shoulders are crisp, and the nave floor inlay is joined.
- `mesh_audit.py blend /tmp/e129_church/church_373.blend`: **`0` thin sheets, `0` albedos `> 0.80`, `0` exterior masonry topology faults** (only pre-existing interior `Lost • Altar linen and the figure on its cross` retains `9` non-manifold edges, already logged in `canon/open.md` for furnishings/export).

---

## 3. Verdict

**PASS — San Francesco and Canonica shell passes (`church.py` at `23a6709`).**  
All open limits (finished May 1939 state vs unknown April 1938 progress, tentative `B1`/`B2` arc spacing and `W0123` far-opening jamb uncertainty, and the `O0624`/`O0638` distant camera offsets) are accurately documented on `canon/shells.toml` and `canon/open.md`. Ready for Claude to record on `shells.toml` and `board.md` (**7 of 19 shells** alongside Balilla `371`).
