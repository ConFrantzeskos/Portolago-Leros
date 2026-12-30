# Blind Shell Judgement: Casa del Balilla (`361`, `pipeline/vision/unbuilt.py`)

- **Desk:** Antigravity (`antigravity/evidence`)
- **Date:** 29 December 2026
- **Brief:** `film/site/review/briefs/antigravity.md` (`7af3b20`, *Then the Balilla, blind, for Codex*)
- **Blind status:** **STRICTLY BLIND.** Built `/tmp/e126_balilla/balilla.blend` (`bench.py build balilla`, commit `c2cf010`), inspected all five required plain prints (`air-1940`, `O0626`, `O0638`, `O0619`, `street-looking-east`) plus `balilla-side` (Fig. 202) at 3×–6× magnification, and recorded the round-room opening counts **before** generating any wireframe overlays or reading `unbuilt.py`. Did **not** open `briefs/codex.md` or any `balilla-*.md`/`.csv` file.

---

## Verdict: **HOLD** (1 definite missing opening on the round room + 1 dating note on Arches 2–3)

Codex's rebuild of the Casa del Balilla is remarkably tight: placement, hall height, east stairwell window, rear low wing (open shutters, doorway, 6-tread stair and landing, 3 small upper + 4 lower basement openings), L-shaped flat porch roof with square columns, north barrel vault, and Bay 1–3 openings all sit within **`1–3 px`** across the prints, and `mesh_audit.py` passes with **zero** floating parts, **zero** topology faults, **zero** thin sheets, and **zero** albedos over `0.80`.

However, **one clear shell fault** prevents a pass:

### HOLD #1 — Round Room (`low`): Missing 3rd (East / North-East) Window & Prematurely Stopped Horizontal Bands
- **Plain-print opening count (recorded before viewing the model):**
  - **`balilla-side` (Fig. 202, from NNW looking SSE):** **2** tall rectangular recessed windows visible on the NW and N arc (`W1` on the right, `W2` on the left), separated by a solid curved pier, with a solid curved flank between `W1` and Arch 1.
  - **`O0619` (`centre-before-the-raids`, from ENE looking WSW):** **2** dark rectangular windows clearly visible on the curved drum — one foreshortened on the right curve (`W2`, N/NNE) and a **wide dark rectangular window on the left/east curve (`W3`)** immediately beside the porch roof, separated by a solid white pier.
  - **`O0626` (`centre-north-east`, from E looking W):** **1** wide recessed multi-pane mullioned window (`W3`) seen straight-on facing east immediately beside the porch roof's north-east corner, with a solid pier curving away to the right and a solid wall returning behind the porch to the left (recessed brow/sill bands terminating cleanly at a crisp vertical seam right above the porch roof).
  - **`O0638` (`centre-east`, from SE looking NW):** Top recessed band, vertical step, and dark upper-right corner of that same east window (`W3`) clearly visible peeking above the porch roof.
  - **`air-1940`:** Confirms the semicircular/horseshoe plan of the drum and its recessed flat roof inside a thick white parapet ring, with the north barrel vault projecting between the drum and the flat main hall roof.
  - **Combined count across all views:** **3 tall rectangular windows** around the round room (`W1` NW, `W2` N, `W3` E/NE) — **not 2**.
- **What `balilla.blend` (`unbuilt.py` lines 920–933) currently builds:**
  - Only **2 openings** (`north = start + 4.18 m`, `bend = start + 6.67 m` on `low`, where `start = low.at[1] = 2.26 m` is the east tangent), matching `balilla-side` (`W2` and `W1`) to ~1 px.
  - The recessed brow and sill bands (`z = 2.29, 4.83`) stop at `start + 2.84 m` (`s = 5.10 m`), leaving the **entire east/north-east arc (`s = 0.0..5.1 m`) blank solid wall** directly over the unmistakable east window in `O0619`, `O0626`, and `O0638`.
- **Measured location of missing 3rd window (`W3`) along `low` (`s_path` ticks projected onto `O0626`, `O0638`, `O0619`, and `balilla-side`):**
  - On **`O0626`** and **`O0638`** (locked to `1–2 px` on the Balilla's own walls), the east window runs from **`s = 2.30 m` to `s = 3.65 m`** along `low` (`start + 0.04` to `start + 1.39 m`, centred near **`start + 0.72 m`**, width **`~1.35 m`**), matching **`O0619`** (`s = 2.25..3.60 m`) and staying cleanly tucked around the left tangent out of view in **`balilla-side`** (whose left silhouette tangent lies at `s ≈ 4.7 m`).
  - The upper brow and lower sill bands (`z = 2.29, 4.83`) wrap around `W3` and end cleanly at **`s ≈ 2.00 m`** (`start - 0.26 m`, matching the vertical seam visible above the porch roof on both `O0626` and `O0638`), with an east flanking pilaster strip matching `m = (3.17, 5.38, 7.91)`.

### Note #2 — Front Parapet over Arches 2–3 (`street-looking-east` vs. 1933 Fig. 202)
- In **`balilla-side` (Fig. 202, 1933)**, all three front arches (`Arch 1, 2, 3`) carry exposed, protruding scalloped barrel vaults in front of a set-back main hall parapet — which is what `balilla.blend` (`unbuilt.py` lines 1034–1048) currently models.
- In **`street-looking-east` (`lw_19.jpg`)**, **Arch 1** (leftmost, beside the round room) still shows its exposed curved barrel rim, while **Arches 2 and 3** appear flush inside a **flat rectangular front facade wall** rising continuously up to the main hall parapet (no protruding curved barrel rims above Arches 2 and 3; note also the altered/erased emblem patch on the right).
- Because our target state is **~1938**, this is flagged as a dating/phase check rather than a standalone hold: if `street-looking-east` is post-1938 (wartime/1940s alteration, consistent with the erased Fascist emblem), the three 1933 barrels stay for 1938; if the wall over Arches 2–3 was squared off before 1938, the porch barrels over Bays 2–3 would need updating to match `street-looking-east`.

---

## Element-by-Element Check Summary

| Element | Prints checked | Fit / Audit | Status |
|---|---|---|---|
| Placement, footprint & turn (`places.toml`) | `air-1940`, `O0626`, `O0638`, `O0619`, `street-looking-east`, `balilla-side` | `1–3 px` across all 6 prints | **PASS** |
| Main hall massing, height (`H = 8.90 m`), east stairwell window | `air-1940`, `O0626`, `O0638` | `1–2 px` | **PASS** |
| Rear low wing (`REAR_ = 5.21 m`): shuttered window, door + 6-tread side stair/landing, 3 upper + 4 basement openings, downpipes | `air-1940`, `O0626`, `O0638` | `1–3 px` | **PASS** |
| East flat L-shaped porch roof (`TER = 4.21 m`) & 3 square columns | `air-1940`, `O0626`, `O0638`, `O0619` | `1–3 px` | **PASS** |
| North barrel vault (`Lost • Balilla north barrel`) | `air-1940`, `O0626`, `O0638`, `O0619`, `street-looking-east`, `balilla-side` | `1–2 px` | **PASS** |
| Front Arches 1–3 openings, Bay 1 gridded screen, inner arched doors & 4-bar rails | `street-looking-east`, `balilla-side` | `1–3 px` (see Note #2 on Bay 2–3 spandrel/barrels dating) | **PASS (with Note #2)** |
| **Round room (`low`) openings & horizontal bands** | `balilla-side`, `O0619`, `O0626`, `O0638`, `air-1940` | Missing 3rd (east) window at `s ≈ 2.30–3.65 m` (`start + 0.04..1.39 m`); bands stop too early at `start + 2.84 m` instead of `start - 0.26 m` | **HOLD** |
| Deterministic `mesh_audit.py blend` | `/tmp/e126_balilla/balilla.blend` (`31` objects) | `0` floating, `0` topology issues, `0` thin sheets, `0` albedos `> 0.80` | **PASS** |
