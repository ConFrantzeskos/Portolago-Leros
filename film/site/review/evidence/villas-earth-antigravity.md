# Blind Third-Look Verdict: Earth Behind `villa-01`–`villa-04` and the Two Stair Feet by `villa-02` (`B`)'s South Door

- **Desk:** Antigravity (`antigravity/evidence`)
- **Date:** 29 December 2026
- **Brief:** `film/site/review/briefs/antigravity.md` item 6 (judge Codex 349 / `f47ce7b` build of `bare villas`)
- **Blind status:** **STRICTLY BLIND.** Written from our own independent build of `f47ce7b` (`/tmp/bare_test/villas_f47ce7b.blend`, `2,253` objects), 9 grey-clay Cycles renders (`/tmp/e121_villas/01`–`09`), and direct BVH ray-cast elevation checks against `Town ground`, **before opening** `film/site/review/survey/backs-29.md` or `strips-29.md`.

---

## 1. Verdict Summary

| Subject | Verdict | Key Finding |
|---|---|---|
| **Rear earth behind `villa-01` (`A1`), `villa-02` (`B`), `villa-04` (`B1`)** | **PASS** | All rear boundary wall feet sit `0.10–1.84 m` below `Town ground` on both inside and outside; zero floating feet, zero gaps, zero buried wall tops. (One minor corner earth step/kink at `villa-01` front-north junction.) |
| **Rear earth outside `villa-03` (`A`)** | **PASS ON CONTACT / FLAG FACETED WEDGES** | No floating gap (`foot - TG_out = -1.24 m`, yard inside flat at `Z = 2.36 m`), **but** where `Town ground` outside (`Z = 3.13–3.29 m`) meets the outside of the rear retaining wall, coarse terrain triangulation produces **four sharp triangular sawtooth earth wedges** protruding visibly along the outside foot of the wall (`07_villa03_A_rear.png`). Worth refining along the wall line before final renders. |
| **Two stair feet by `villa-02` (`B`)'s south door** | **PASS** | Both the upper south-door entry flight (5 risers with round cheek pilasters onto the `Z ≈ 3.30–3.48 m` landing) and the lower 5-step garden flight beside the dwarf cheek wall onto the curved-terrace garden apron (`Town ground Z = 2.60–2.62 m`) — plus the east rear service stair — sit solidly with zero daylight gap (`Floors` extends to `Z = 2.10 m`, `Garden walls/paths` to `Z = 1.57 m`). |

---

## 2. Quantitative BVH Ground-Contact Measurements (`f47ce7b` Build)

Direct vertical ray-casts against `Town ground` (`0.8 m` inside vs. `0.8 m` outside each villa's four boundary walls, plus wall-foot minimum Z):

| Villa (`canon.settled`) | Boundary Side | Wall Z Range (m) | `Town ground` Inside (m) | `Town ground` Outside (m) | Max `foot - TG_in` (m) | Max `foot - TG_out` (m) |
|---|---|---:|---:|---:|---:|---:|
| **`villa-01` (`A1`)** (`level=4.78`) | `min_sx / max_sx / min_sy / max_sy` | `2.56 – 6.25` | `3.18 – 4.49` | `2.85 – 4.73` | `-0.623` | `-0.105` |
| **`villa-02` (`B`)** (`level=4.10`) | `min_sx / max_sx / min_sy / max_sy` | `1.71 – 5.50` | `2.56 – 3.47` | `2.67 – 4.06` | `-0.648` | `-0.738` |
| **`villa-03` (`A`)** (`level=3.69`) | `min_sx / max_sx / min_sy / max_sy` | `1.60 – 5.40` | `2.36 – 2.67` | `2.93 – 3.96` | `-0.470` | `-1.042` |
| **`villa-04` (`B1`)** (`level=2.69`) | `min_sx / max_sx / min_sy / max_sy` | `0.50 – 4.43` | `1.62 – 2.27` | `1.79 – 3.00` | `-0.642` | `-0.683` |

- **Negative `foot - TG` everywhere** proves every single boundary wall across all four villas extends cleanly into the earth on both sides (zero air gaps).
- **`villa-02` (`B`) south-door stair zone (`sheet X = 22..31, Y = -4.5..+0.5`):** `Town ground` sits uniformly at `Z = 2.60–2.62 m`; `Floors, steps and roofs.001` reaches down to `Z = 2.10 m` and `Garden walls, gates and paths • inferred.001` reaches down to `Z = 1.57 m`. Visual inspection of `08_B_south_door_SW.png` and `09_B_south_door_SE.png` confirms clean, flush contact at both south-door stair feet and at the rear service stair foot.

---

## 3. Visual Notes from Clay Inspection (`/tmp/e121_villas/01`–`09`)

- `01_outside_A1_B.png` & `03_outside_B1_B.png`: Clean exterior retaining-wall faces and flat sunken yards behind `villa-01`, `villa-02`, and `villa-04`; no exposed wall undersides or floating aprons.
- `02_outside_from_north.png`: Clean overall transition along the northern flank; one minor local triangular step in the outside earth right at the front-north corner transition of `villa-01` (right foreground).
- `07_villa03_A_rear.png`: Rear yard inside `villa-03` is crisp and flat, and the semicircular bay + side stairs sit cleanly; however, **four distinct triangular faceted earth wedges** jut out along the **outside** of the rear retaining wall where `Town ground` bridges the `~0.8 m` elevation step. Recommend adding a denser vertex strip along the wall line in `town.py` so the outside bank meets the plaster cleanly without sawtooth triangles.
- `08_B_south_door_SW.png` & `09_B_south_door_SE.png`: Both south-door stair flights (upper entry flight with round cheek pilasters + lower 5-step garden flight beside the dwarf wall) and the east service stair meet their landings and garden surface cleanly with zero gap.
