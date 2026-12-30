# Blind Readings for `briefs/antigravity.md` Items 7, 8, and 9 (`square` Strip, Layer 1/3/4 Votes, and `air-1940` Balilla Low Wing)

- **Desk:** Antigravity (`antigravity/evidence`)
- **Date:** 29 December 2026
- **Brief:** `film/site/review/briefs/antigravity.md` (`a449214`, items 7, 8, and 9)
- **Blind status:** **STRICTLY BLIND.** Items 7 and 9 were read solely from 4×–6× plain-print crops (`square` and `air-1940`) and vertical pixel luminance profiles **before opening** `square-feet-29.md` or any `balilla-*.md` file.

---

## Item 7 — The Dark Strip on `square` (Native `x = 180..365, y = 345..348`)

- **Is it one continuous line from the left-hand piers?** **YES.** Inspecting the plain `square` print (`832 × 412`) at 4× nearest-neighbour zoom (`x = 90..410, y = 280..390`), one unbroken, ruler-straight horizontal dark grey band (`~2 px` thick) runs from just right of the left parked car under the left-hand piers (`x ≈ 155–180, y = 345–346`), continuously beneath all three narrow portico pier bays (`x = 160–240`), interrupted only in foreground perspective by the dark pedestrian (`x ≈ 230`) and white-uniformed officer (`x ≈ 252`), and continues straight past the palm trunk base (`x ≈ 278, y = 345–346`) and under the dark car (`x ≈ 320–345`) all the way to the right corner of the Town Hall (`x ≈ 368, y = 346–348`).
- **What is it?** **The building-side plinth / low step-riser shadow (and wall-foot joint) along the front edge of the Town Hall's raised portico threshold — NOT the outer edge of the footpath.**
  - **Visual proof on the plain print:** Immediately **below** the dark strip (`y = 348..353`) lies a distinct **`~5–6 px` tall pale, bright sunlit pavement / footpath apron** running right along the Town Hall front, which only meets the coarser, darker speckled gravel/macadam square surface **further forward at `y ≈ 353–355`**.
  - The palm trunk (`x ≈ 278`) rises directly from/behind the dark line (`y = 345`), while the right car's rear wheels rest on the pale footpath right in front of it (`y = 347–349`). With high sun from the left/SE (casting tight dark shadows beneath the white officer's boots at `y ≈ 372` and beneath the left car's bumper at `y ≈ 363`), a low masonry step/plinth edge casts precisely this crisp `~2 px` continuous dark riser shadow along `y = 345–348` at the back of the pale footpath.

---

## Item 8 — Votes on Layers 1, 3, and 4

- **Layer 1 (Land): YES.** All 122 written street and garden levels pass `canon.py` (`0` faults), blind Reading #4 of Sheet 29 converged to `0.00–0.01 m` with Codex (with `lakki_lerou-11.jpg` keeping the flats' gardens level and Sheet 29's lower elevations documented in `not_known`), and blind `E121` verified all four villas' rear boundary wall feet and both south-door stair feet on `villa-02` (`B`) sit solidly in `Town ground` (`−0.10` to `−1.84 m`; the four small exterior triangular terrain facets on `villa-03` are a mesh-subdivision polish item, not a ground-canon error).
- **Layer 3 (Streets): YES.** All 13 street lines pass `canon.py` (`0` faults), the hotel right-wing kerb is resolved and documented as inferred (`3 m` from the facade; `E119` dark band is the paving change), and `square` keeps its height (`cinema` last riser fits within `1 px` and Item 7 confirms the dark strip is the Town Hall step/plinth shadow). *(When Layer 2 Part 6 at the School bend is shifted `1.0–1.45 m` inland onto the `O0693` consensus line, move the adjacent coastal footpath kerb in `streets.toml` with it so the promenade retains its measured `3.15–3.42 m` width.)*
- **Layer 4 (Places): YES.** All 42 building footprints pass `canon.py` (`0` faults) and `adjust.py`, all five central shells (`Town Hall`, `Hotel`, `Mercato`, `Via Querini`, `Customs`) are verified across multiple independent photographs (with `air-1940`'s `0.35–0.45 m` south offset at Customs/Balilla settled as a print-only fault), and outer buildings carry their honest margins and `not_known` notes per `layers.md`.

---

## Item 9 — The Balilla's Low Wing on `air-1940` (`(442, 929)` to `(565, 931)`)

- **Verdict (strictly blind from the plain print):** **The sharp dark-over-bright line at `(442, 929)` to `(565, 931)` is the INSIDE of the parapet, NOT the outside of the wall.**
- **Quantitative photometric & geometric proof:**
  1. `air-1940` stands at `(E 3054.1, N -3914.7, H 136.7 m)` looking west (`azimuth = 280.9°, down = 28.8°`) across the Balilla (`E 2877.7, N -3906.1`), so **downward in the image = east/seaward** and **upward = west/inland**, with bright morning/midday sun from the SE (bottom-right/front) illuminating both horizontal roof copings and east-facing vertical walls equally.
  2. Averaging the plain-print luminance vertically across `x = 455..555` (and `x = 515..555` right of the roof break):
     - **`y = 920–926` (dark mottled flat roof):** `127–137` (`121–134` on the right half).
     - **`y = 927–929` (shaded west-facing inner parapet face & roof gutter seam):** drops to the **local darkest minimum `122.3`** (`109.9` on `x = 515..555`!).
     - **`y = 929.5–930.5` (sharp dark-to-bright step):** jumps steeply `122.3 → 140.0 → 185.6 → 220.7 → 235.4`.
     - **`y = 932–940` (parapet top coping transitioning into sunlit outer seaward facade):** completely flat, saturated bright white **`235.4, 234.4, 235.6, 234.9, 234.3, 233.2, 231.6, 237.0, 235.3`** with **zero tonal drop or corner seam anywhere below `y = 932`!**
  3. On the right (north) return parapet (`x = 562..575, y = 900..932`), the thick white parapet top coping is directly visible turning the corner at `(564, 931)` with its **inner edge** bounding the dark roof and its **outer edge** merging invisibly into the sunlit white facade. Because the sunlit top coping (`lum ~ 235`) and sunlit vertical seaward face (`lum ~ 235`) are both blown-out white, the **only** visible edge at `(442, 929)–(565, 931)` is the **inside** edge of the parapet (placing the true outer seaward wall face `~0.65 m` further seaward/down in the frame).
