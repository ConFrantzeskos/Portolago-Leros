# Roadmap

This page gives the plain order of work for **Portolago-Leros**. It follows [`PLAN.md`](PLAN.md) — which overrules every other list in the repository — and promises nothing outside it. Ideas that are worth keeping but are not on the active plan sit together at the bottom under **Parked, and what would bring it back**.

Publishing the site live, spending money or opening accounts, writing to outside archives, and approving a film's story all wait for the owner ([`AGENTS.md`](AGENTS.md)).

---

## Where the project stands

- **Published (v1.0 – v1.1):** The live GitHub Pages study (`docs/`), the two-minute film *Mercato di Portolago* and *Arc of Light*, the 28-plate Building Atlas, and the 38-site island model (`Leros.blend`).
- **The 1938 town (in progress):** Progress is tracked on [`pipeline/vision/canon/board.md`](pipeline/vision/canon/board.md) — **nineteen buildings, seven stages each** (*place, shell, rooms, light, photographs, words, walk*).
  - **Ground (Layers 0 to 4):** No layer is locked yet. The limit in the centre is half a metre. The school's place is settled and waits to be built, and the last change to the sea wall before it is in hand.
  - **Building shells:** Five of nineteen have passed independent blind review: **market**, **hotel**, **town-hall**, **querini**, and **customs**.
  - **Library and tools:** The shared catalogue (`research/`), mission dossiers, blind reading workflow, supporting engine tools (`pipeline/engine/`), and zero-cost repository checks (`.github/workflows/ci.yml`) are in place and running.

---

## The active plan (`PLAN.md`)

### Step 1 · Lock the ground (Layers 0 to 4)
Settle the frame, natural land, water's edge, streets, and building places before any finished picture is drawn.
- Apply the settled school place (`+1.53 m` east, `+0.58 m` north) and the last hundred metres of sea wall (`s = 405–500 m`) and judge the revised ground blind.
- Seal Layers 0 to 4 in `pipeline/vision/canon/seals.toml` after independent sign-off.
- Lay the bare grey town over four historical photographs with the whole square held back from the fit, confirm a planted 0.9 m shift is caught, and put the result before the owner.

### Step 2 · The Mercato pilot and engine trial
Carry one building — the **Mercato** — all the way from shell to page before scaling to the other eighteen, so every fault in materials, light, and rendering shows up on a small, settled target first.
- Check shell, stone, plaster, terrazzo, joinery, planting, light, two photographs, and its page entry.
- Render the same ten seconds (`market-3-ring` in `moves.py`, 240 frames) in **Blender Cycles** and in **Unreal Engine**, judged side by side at full size against real photographs (`film/site/review/blender-unreal.md`). Choose the engine on measured quality and minutes per frame; the owner approves before moving on.

### Step 3 · The other eighteen buildings, in six waves
Apply the pilot's checklist to the remaining eighteen buildings. Shells are built and blind-judged now (maker and judge alternating between Codex and Antigravity); rooms, light, photographs, words, and grey walks follow wave by wave:
1. **Wave one:** Cinema-theatre, Albergo Roma, Town Hall (with the older two-storey house beside its lost wing — testing both an enclosed room and the sea wall in frame).
2. **Wave two:** Officers' villas (including the north flat of villa 3), petty officers' flats, workers' houses.
3. **Wave three:** Naval hospital and shelter, Caserma Regina, School.
4. **Wave four:** Shops of Via Querini Stampalia, Customs House, Church of San Francesco.
5. **Wave five:** Sailors' barracks, Gonia naval base.
6. **Wave six:** The four lost or never-built works — Officers' club (Villa Apostolidi), Casa del Balilla, Ginnasio, Airmen's quarters — outside and drawings only, with no imagined rooms.

### Step 4 · The trilingual page (`EN`, `IT`, `EL`)
- **4a (beside Steps 1 and 2):** One clean pass through the English story, history, archive captions, and [`facts.csv`](film/short/facts.csv), grading every claim (`A` to `E`) and folding in the twenty myth checks from Dossier 23. Figures that depend on the ground stay marked until Step 1 is locked.
- **4b (ready to open):** Insert the locked measurements, write the Italian and Greek editions from first principles beside the approved English, test on a narrow phone screen, and open with the story, the Mercato, and Wave one (remaining waves marked *coming soon*).

### Step 5 · The walks in full quality
Render each building's short walk at night only once that building and everything visible along the route have passed. Two readers who did not make a walk watch it at full size before it is accepted.

### Step 6 · The main film (five acts)
From the draining of the marsh through the height of Portolago to a future that might still happen (Act V keeping to three places, the Mercato first). Story, script, and a grey cut timed to the spoken words and sound go to the owner during Steps 2 and 3; full-quality shots share render nights with the walks once the grey cut is approved.

### Step 7 · The raid and the Battle of Leros
Built after Act III of the main film from the same verified 1943 damage ledger, following the same approval path (grey cut first, then finished film).

---

## Parked, and what would bring it back

Everything below is deliberately outside the active plan. None of it starts on its own; each waits for its trigger or for the owner.

| Idea | What brings it back |
| --- | --- |
| **Letters to archives** (Padua / Fondo Petracco, GAK Leros, ACS Rome, USMM, Istituto Luce — see [`research/wanted.md`](research/wanted.md)) | Owner decision to write outside |
| **The free real-time walk** (exploring 1938 Lakki freely in Unreal or a browser) | After Step 6; the Step 2 Unreal pilot keeps the path open |
| **Future Lakki beyond Act V's three places** (a conservation overlay kept strictly separate from the 1938 canon) | After Step 6, under owner direction |
| **Moving the whole town to modular OpenUSD** (`pipeline/engine/scene_graph.py`) | If the Step 2 pilot or Wave one shows monolithic rebuilds are the bottleneck |
| **Multi-photograph SfM point cloud** (`pycolmap` over modern street/aerial photos) | Only if surviving facades cannot be settled within tolerance by single-camera solves |
| **Public GIS, CSL JSON, and OpenUSD data releases** (`make gpkg`, `catalogue.py csl`) | After Step 4b, once the ground layers are locked and the owner approves publication |
| **Rented cloud GPU burst rendering** (`gpu_queue.py shard`) | Only if the Step 2 timings show the M5 cannot carry Steps 5–7 and the owner approves spending |
| **Lerian dialect notes** | When the Greek page is ready and a native reader from Leros is found |
| **Thirteen other sites across Leros** | After Step 7; their v1.1 pictures stand as they are |
| **Submarine nets** | With Step 7 (they belong to the war, not to 1938) |
| **Open letter for restoration** | Written; goes to the owner alongside the page |
| **Crowds and people** | Only if the owner asks for a trial |
| **Posters, architectural sheets, and "How do we know?" view** | With Step 4, one at a time, after Wave two closes |
| **A day of physical survey in Lakki** | Whenever the owner visits Leros — still the single best ground tie possible |
