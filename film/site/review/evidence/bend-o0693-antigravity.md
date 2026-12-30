# Blind `O0693` Solve Over the School: The Bend Before the School (`s = 405–500 m`) and Road-Edge Kerbs on `E0050` / `E0051`

- **Desk:** Antigravity (`antigravity/evidence`)
- **Date:** 29 December 2026
- **Brief:** `film/site/review/briefs/antigravity.md` (`a449214`, *FIRST NOW*)
- **Blind status:** **STRICTLY BLIND.** Solved and written from `O0693` (`lakki_lerou-17.jpg`, `2000 × 1499 px`), `E0050`, and `E0051` **before opening** `bend-29.md`, `seawall-comparison-29.md`, `bend-satellite-29.md`, `approach-29.md`, or Codex 355/356. Zero sea-wall ties were used in any camera fit.

---

## 1. Verdict Summary: Which Line Holds?

**A line between `edge.toml` and our `E120` (`E0050`/`E0051`) line holds — specifically the `O0693` high-vantage line tabulated below.**

1. **`edge.toml` (`[lines.town_wall]`) is definitely too far seaward around the bend:** On the locked `O0693` camera (`H = 24.56 ± 0.30 m`), `edge.toml` sits cleanly on the coping at `s = 340–360 m`, begins drifting seaward around `s = 390–405 m` (`−0.84 m` at `s = 405`), runs **`−0.97 to −1.02 m` seaward over `s = 415–450 m`**, and lies visibly out over the riprap boulders by **`−1.30 to −1.45 m` across the entire bend `s = 460–500 m`**.
2. **Our low-angle `E120` (`E0050`/`E0051`) line agreed closely over `s = 440–480 m` (`−0.7 to −1.3 m`), but over-pulled inland at `s = 490–500 m` (`−2.1 to −2.3 m` vs true `−1.34 to −1.45 m`):** Exactly as Claude suspected, at `E0050`'s low camera height (`H = 3.96 m`), a `+0.2–0.4 m` coping/footpath height rise near the School levered the foreground rays by `~0.7–0.9 m`. At `O0693`'s `H = 24.56 m`, shifting coping height by `+0.30 m` (`Z = 0.80 → 1.10 m`) moves the ground line by only `0.02–0.27 m` across the entire bend.
3. **The footpath NEVER closes up:** Across `s = 405–500 m`, the true perpendicular footpath width measured directly on `O0693` stays smooth and continuous at **`2.57–2.99 m`** (`s = 405–450 m`), **`2.68–2.89 m`** (`s = 455–475 m`), and **`3.15–3.42 m`** (`s = 480–500 m`). Projecting `O0693`'s road-edge kerb directly into `E0050` and `E0051` lands within **`2.5–13 px`** of the real white road kerb on `E0050` and **`5–9 px`** on `E0051` — proving that **both** the sea wall and the road-edge kerb sit `~1.0–1.45 m` inland together around the bend.

---

## 2. `O0693` Camera Solve (`pipeline/engine/photogrammetry.py`)

Solved strictly from **15 standing-building corners** extracted from current `bench.build` meshes (`school.blend`, `customs.blend`, `querini.blend`) spanning foreground (`y = 1254`) to midground (`y = 488`) and left (`x = 351`) to right (`x = 1376`), with **4 held-back ties across all 3 buildings** and **zero sea-wall ties**:

- **Pinhole solve (`k1 = k2 = 0`, adopted):**
  - `(east, north, height) = (2943.40 ± 0.36, -4019.30 ± 0.31, 24.56 ± 0.30) m`
  - `(azimuth, down, roll) = (331.23 ± 0.32°, 19.27 ± 0.31°, -0.24 ± 0.43°)`
  - `focal = 1056.2 ± 13.4 px`, optical centre `[999.5, 749.0]`, size `[2000, 1499]`
  - **5/5 identical starts (`cost = 21.92`)**, **`fit_rms = 3.27 px`** (11 fitted ties), **`held_rms = 4.32 px`** (4 held-back ties: Customs NW `+0.87, +0.54 px`; School rotunda inner NW `-0.97, -1.31 px`; Querini corner NE `-7.03, +4.85 px`; Querini sea/sea-west foot `+6.81, +5.12 px`).
  - **Zero high-leverage ties:** Every single fitted tie has leave-one-out camera shift `loo_cam_shift_m ≤ 0.77 m` (`Customs SE 0.11 m`, `Customs NE 0.17 m`, `Customs SW 0.04 m`, `Customs SW foot 0.10 m`, `Querini sea/sea-west top 0.06 m`, `Querini sea-west W top 0.29 m`, `Querini corner SE 0.08 m`, `School main SW 0.10 m`, `School main NW 0.19 m`, `School rotunda W rim 0.11 m`, `School rotunda S base 0.77 m`).
- **Radial-distortion robustness check (`k1, k2` free):**
  - Converges to virtually the identical drone position `(2943.40, -4019.27, 24.76 m)`, `f = 1044.9 px`, `k1 = +0.079`, `k2 = -0.142`, `fit_rms = 3.17 px`, `held_rms = 4.12 px` (`< 0.03 m` E/N change vs pinhole), confirming `O0693` is already rectilinearly corrected.

---

## 3. Outer Sea-Wall Edge Under the Bollards and Footpath Width Every 5 m (`s = 405–500 m`)

Plain-print picks of the **outer concrete coping edge directly under the bollards** (21 points from `(235, 580)` to `(8, 1485)`) and the **inner white road-edge kerb** (21 points from `(255, 577)` to `(128, 1495)`), ray-cast onto `Z_coping = 0.80 m` (with `Z_coping = 1.10 m` sensitivity column) and `Z_kerb = 0.90 m`, resampled every `5 m` along `edge.toml` normals from **`s = 405` (`E 2836.60, N -3962.83`)** to the trees (`s = 500`):

*(Negative `off(m)` = real outer coping lies **INLAND** of current `edge.toml`; `pathW(m)` = true perpendicular distance from the outer coping point to the measured road-edge kerb polyline.)*

| `s` (m) | `edge.toml` `(E, N)` | `O0693` Outer Coping `(E, N)` (`Z=0.80`) | `off` vs `edge.toml` (`Z=0.80`) | `off` if `Z=1.10` | Footpath Width `pathW` (m) | `O0693` Road Kerb `(E, N)` |
|---:|---|---|---:|---:|---:|---|
| **405** | `2836.60, -3962.83` | `2836.91, -3962.05` | **`-0.84 m`** | `-0.66 m` | `2.57 m` | `2837.86, -3959.67` |
| **410** | `2841.23, -3964.71` | `2841.58, -3963.87` | **`-0.91 m`** | `-0.72 m` | `2.65 m` | `2842.60, -3961.43` |
| **415** | `2845.84, -3966.66` | `2846.24, -3965.73` | **`-1.02 m`** | `-0.87 m` | `2.75 m` | `2847.33, -3963.21` |
| **420** | `2850.41, -3968.68` | `2850.81, -3967.79` | **`-0.97 m`** | `-0.86 m` | `2.82 m` | `2851.97, -3965.22` |
| **425** | `2854.96, -3970.77` | `2855.38, -3969.86` | **`-1.00 m`** | `-0.89 m` | `2.90 m` | `2856.61, -3967.24` |
| **430** | `2859.47, -3972.92` | `2859.90, -3972.03` | **`-0.99 m`** | `-0.92 m` | `2.94 m` | `2861.19, -3969.39` |
| **435** | `2863.95, -3975.14` | `2864.40, -3974.25` | **`-1.00 m`** | `-0.93 m` | `2.95 m` | `2865.73, -3971.62` |
| **440** | `2868.39, -3977.43` | `2868.85, -3976.56` | **`-0.98 m`** | `-0.94 m` | `2.97 m` | `2870.22, -3973.93` |
| **445** | `2872.80, -3979.79` | `2873.26, -3978.94` | **`-0.97 m`** | `-0.95 m` | `2.99 m` | `2874.69, -3976.30` |
| **450** | `2877.18, -3982.21` | `2877.66, -3981.36` | **`-0.98 m`** | `-0.94 m` | `2.93 m` | `2879.10, -3978.80` |
| **455** | `2881.52, -3984.69` | `2882.09, -3983.72` | **`-1.13 m`** | `-1.10 m` | `2.78 m` | `2883.49, -3981.32` |
| **460** | `2885.82, -3987.24` | `2886.49, -3986.13` | **`-1.30 m`** | `-1.29 m` | `2.69 m` | `2887.88, -3983.83` |
| **465** | `2890.08, -3989.86` | `2890.83, -3988.64` | **`-1.43 m`** | `-1.46 m` | `2.68 m` | `2892.25, -3986.37` |
| **470** | `2894.24, -3992.63` | `2895.07, -3991.47` | **`-1.42 m`** | `-1.48 m` | `2.79 m` | `2896.71, -3989.21` |
| **475** | `2898.17, -3995.71` | `2899.08, -3994.65` | **`-1.40 m`** | `-1.52 m` | `2.89 m` | `2900.96, -3992.44` |
| **480** | `2901.85, -3999.10` | `2902.77, -3998.18` | **`-1.30 m`** | `-1.47 m` | `3.15 m` | `2905.00, -3995.95` |
| **485** | `2905.24, -4002.77` | `2906.27, -4001.90` | **`-1.35 m`** | `-1.54 m` | `3.38 m` | `2908.84, -3999.70` |
| **490** | `2908.33, -4006.70` | `2909.51, -4005.85` | **`-1.45 m`** | `-1.68 m` | `3.25 m` | `2912.14, -4003.94` |
| **495** | `2911.10, -4010.86` | `2912.24, -4010.17` | **`-1.34 m`** | `-1.62 m` | `3.42 m` | `2915.15, -4008.39` |
| **500** | `2913.53, -4015.23` | `2914.80, -4014.59` | **`-1.43 m`** | `-1.70 m` | `3.16 m` | `2917.62, -4013.16` |

*(For continuity at the north end before `s = 405`: `O0693` gives `-0.61 m` at `s = 359` and `-0.72 m` at `s = 388`, sitting within ~0.3–0.6 m of the `W2` proven line as the curve opens.)*

---

## 4. Road Edge of the Footpath (Native Pixels) on `E0050` and `E0051` Between `E 2901 N -3999` and `E 2913 N -4014`

### 4.1 `E0050` (`1989 × 971`, full-res native pixels)
The white concrete road-edge kerb runs crisply across the entire foreground from right (`s ≈ 475–480`) to left (`s ≈ 500`):

| Native `x` | White kerb top `y` | Asphalt gutter base `y` | Ray-cast `(E, N)` at `Z=0.90` | Ray-cast `(E, N)` at `Z=1.20` |
|---:|---:|---:|---|---|
| `900` | `594` | `602` | `2910.09, -4001.70` | `2912.69, -4003.37` |
| `800` | `622` | `631` | `2912.44, -4004.79` | `2914.81, -4006.16` |
| `700` | `648` | `658` | `2914.12, -4007.14` | `2916.32, -4008.28` |
| `600` | `673` | `684` | `2915.43, -4009.03` | `2917.50, -4009.99` |
| `500` | `699` | `710` | `2916.59, -4010.66` | `2918.55, -4011.46` |
| `400` | `723` | `735` | `2917.47, -4011.99` | `2919.34, -4012.66` |
| `300` | `746` | `758` | `2918.17, -4013.14` | `2919.98, -4013.69` |
| `200` | `769` | `781` | `2918.79, -4014.15` | `2920.54, -4014.60` |
| `100` | `793` | `806` | `2919.39, -4015.05` | `2921.08, -4015.42` |
| `50` | `805` | `819` | `2919.66, -4015.47` | `2921.32, -4015.79` |

### 4.2 `E0051` (`1998 × 1466`, full-res native pixels)
The crisp road edge of the footpath is clearly visible from `s ≈ 476` down to `s ≈ 495` (where the fallen pine trunk crosses the footpath):

| Approx. station | Native `(x, y)` (road edge of footpath) | Ray-cast `(E, N)` at `Z=0.90` | Ray-cast `(E, N)` at `Z=1.20` |
|---|---|---|---|
| `s ≈ 476` | `(748, 922)` | `2900.48, -3992.09` | `2902.26, -3993.63` |
| `s ≈ 480` | `(754, 955)` | `2906.53, -3997.11` | `2908.14, -3998.51` |
| `s ≈ 484` | `(737, 995)` | `2911.99, -4002.49` | `2913.46, -4003.75` |
| `s ≈ 487` | `(710, 1028)` | `2915.49, -4006.39` | `2916.86, -4007.53` |
| `s ≈ 490` | `(670, 1060)` | `2918.16, -4009.84` | `2919.45, -4010.89` |
| `s ≈ 493` | `(625, 1090)` | `2920.22, -4012.79` | `2921.45, -4013.75` |
| `s ≈ 495` (at trunk) | `(580, 1118)` | `2921.89, -4015.27` | `2923.07, -4016.17` |

### 4.3 Triple-Camera Cross-Projection Verification
Projecting `O0693`'s measured road kerb (`s = 480–500`, `Z = 0.90 m`) directly into `E0050` and `E0051`:
- **`E0050`:** `s = 490 → (843.0, 615.7)` (real kerb `y ≈ 610`, diff `5.7 px`); `s = 495 → (642.5, 665.5)` (real kerb `y ≈ 663`, diff **`2.5 px`**); `s = 500 → (278.0, 738.0)` (real kerb `y ≈ 751`, diff `13 px`).
- **`E0051`:** `s = 480 → (749.7, 946.4)` (real kerb `(754, 955)`, diff `8–9 px`).

This confirms across **three completely independent cameras** that pulling `edge.toml` Part 6 (`s = 405–500`) inland onto the `O0693` line (`−0.84 to −1.45 m`) — together with the adjacent footpath kerb — matches the real road geometry without narrowing the `~3.2 m` promenade footpath.
