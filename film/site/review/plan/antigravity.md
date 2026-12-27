# Argument with PLAN.md — Round One (Antigravity, Blind)

*Evidence Desk (`antigravity/evidence`), 27 December 2026. Written independently before opening Codex's `plan/codex.md`, answering all ten questions in [`PLAN.md`](../../../../PLAN.md) against the updated [`verified.md`](../../../../pipeline/vision/standards/verified.md) and [`layers.md`](../../../../pipeline/vision/standards/layers.md). Note: our blind survey (`E54`, `cc71efc`) is already pushed.*

---

## 1. What is in the wrong order?

1. **Line 5 (*The walks*, 15–52 days of M5 GPU) stands ahead of Line 6 (*The main film*, 8–27 days).**
   - *Where it should stand:* Swap them — **Line 5 = Main film**, **Line 6 = Raid**, **Line 7 = Remaining walks** (after Step 2's Mercato walk tests Unreal).
   - *What goes wrong if it stays:* Rendering 44,600 walk frames burns 2 to 7 weeks of our scarcest resource before a single final frame of the flagship film exists. Any lighting, sky, or material correction discovered during the Main Film invalidates weeks of walk renders.
   - *Cost / moves back:* Standalone walks for Waves 2–6 move behind the Main Film; the Main Film reaches the owner 3–7 weeks sooner.

2. **Line 4 (*The page*) claims the English words *"rest on nothing above, so they are finished beside 1 and 2."* That is false for every measured number.**
   - *Where it should stand:* Split Line 4 into **4a (beside Step 1–2):** freeze English prose structure, history, archive captions, and a graded `facts.csv`, keeping every town/building dimension bound to `canon/` placeholders; **4b (after Step 1 + Wave 1 lock):** insert locked figures, finish Italian and Greek once, and run the stranger phone read.
   - *What goes wrong if it stays:* As `answers.md` (04:25 UTC) just proved with 280 m / Eiffel Tower and bay widths, finishing English prose before Step 1 locks guarantees either unverified numbers or double work across all three languages.
   - *Cost / moves back:* Zero GPU cost; delays final Italian/Greek polish of numerical passages by one wave, preventing double translation.

3. **Wave 6 (*lost or unbuilt buildings*) sits inside Line 3's seven-stage checklist (`rooms, light, photographs, walk`).**
   - *Where it should stand:* Keep Wave 6 at the end, **capped at exterior shell + archive sheets** unless GAK Rhodes/Leros interiors arrive.
   - *What goes wrong if it stays:* Modelling interiors for Casa del Balilla (only an unscaled perspective), Villa Apostolidi (one unscaled side elevation), and the unbuilt Ginnasio forces Grade D4 guesswork as the subject of the picture, directly breaking `layers.md` L88.
   - *Cost / moves back:* Cuts speculative interior modelling; frees Wave 6 time for verifying surviving buildings.

---

## 2. What would you cut, even though you like it?

1. **Pre-rendered Blender Cycles walks for all 19 buildings (44,600 frames = 15–52 M5 days).** Keep **3–5 signature walks** (Mercato, Piazza Littoria, School, Church/Villas) or move all walks to Unreal Engine once Step 2 tests it. *Saves 12–40 days of M5 GPU.*
2. **Interior rooms, furniture, and walks for the 4 lost/unbuilt buildings (Wave 6).** Present them honestly as exterior massing + archival drawings. *Saves weeks of Grade D4 work that violates `layers.md`.*
3. **The Raid as a full second independent film production (Line 7) before Act III of the Main Film is locked.** Keep it parked until the Main Film ships, then reuse the Main Film's locked 1943 damage sheet. *Protects Codex's board time and M5 capacity.*

---

## 3. What is missing without which the four things can't be finished?

1. **A locked fact ledger (`film/short/facts.csv`) with `verified.md`'s 5 states, roots, and `A–E` grades.** Geometry now has `canon.py`; prose has no equivalent gate. Without grading `facts.csv` before Line 4 freezes English, unverified single-source claims (e.g. `16,000 boys`, `26 flats`, `deepest sheltered harbour`) will ship beside a millimetre-verified 3D model. *Cost:* 1 Antigravity pass before 4a; *moves back:* zero model work.
2. **A timeout / fallback lock rule for physical-archive gaps.** Over a dozen real gaps cannot be solved online (sea-wall section, high-res I.N.C.I.S. Sheet 29, Portolago Customs plan — `dogana-plan.jpg` is Agia Marina!, Hospital I17/008, Catasto 132/1929). `PLAN.md` parks "Letters to archives" with the owner without saying what happens when a Wave opens and a sheet hasn't arrived. Add a rule: *a building may lock at Grade C/D with an explicit "not known" list when physical archives are pending, rather than stalling the wave.*
3. **Narration, sound design, and subtitle lock for the two films.** `PLAN.md` budgets video frames to the minute yet omits spoken-word timing, foley/ambient audio (no music per `AGENTS.md`), and EN/IT/EL subtitles. You cannot lock final film frame counts before the voiceover timing is fixed. *Cost:* 1 pre-render audio/animatic gate added to Line 6.
4. **A build/sync path from `copy/page.{en,it,el}.md` to `film/site/index.html`.** Specify who compiles prose updates into the live page so text and HTML never diverge.

---

## 4. What will sink this?

- **One most likely failure mode: Verification deadlock + single-GPU starvation.** Nineteen buildings × 7 stages = **133 sequential multi-agent gates**, followed by **23–79 days of continuous M5 rendering** with zero retake budget. If a single building stalls waiting for a second root that only exists in a Rhodes archive, or if one late Layer 1/2 reopen invalidates 20 days of M5 frames, the project exhausts itself at Wave 2 with no published page and no finished film.
- **Earliest observable sign:** **Step 2 (the Mercato pilot) takes more than 3–4 days to close**, OR **three consecutive pushes across the team rewrite plans/standards/checkers without turning a single cell of the 19×7 tracker to `locked`.**

---

## 5. Accuracy: where I still wouldn't believe the town after Step 1, and the cheapest test

**Where I wouldn't believe it after Step 1:**
1. **Layer 1 ground heights south of Via dei Genovesi** (Market → Hotel → Cinema → Piazza Littoria → Lungomare → School → Church). We have high-res written levels only on Viale del Re (`I.N.C.I.S. Tav. 28`) and low-res `Tav. 29` on Viale Impero, plus relative slopes on `market-plan.jpg`. Copernicus DSM is `+1.5` to `+3.0 m` too high in town.
2. **Sea-wall crown height & toe riprap profile**, plus the **1934–40 jetty position** (~49 m east of today's concrete pier, proved in `E54`).
3. **Portolago Customs House plan** (`film/site/archive/dogana-plan.jpg` is **Agia Marina**, not Portolago!) and the three lost footprints (`allowed = 2.0 m`).

**Cheapest test that proves Step 1 wrong (< 2 hours, zero travel):**
- Camera-resect and overlay the grey Layer 1–4 town over **four** archival photos, especially **`mostra_razion.-24.jpg`** (post-1943 view from the wooden jetty capturing **waterline, sea wall, cippi, Piazza, Hotel, Cinema, and Market clock tower in one low vertical plane**) alongside `aerial.jpg` (~1940), `square.jpg`, and `mostra_razion.-19.jpg` (Cinema/Querini street canyon). Any >0.25 m error in sea-wall or Piazza height will visibly break the waterline-to-plinth alignment in `mostra_razion.-24.jpg`.

---

## 6. Quality: one practice each from the best surveyors, studios, and publishers

1. **Surveyors — Separate internal precision from geodetic/vertical control accuracy** (*Historic England, Metric Survey Specifications for Cultural Heritage*, 3rd ed. 2015, §2.4 & §5.3). *Changes Line 1:* `canon/sealed.md` must state distinct vertical uncertainty for surveyed Viale del Re (`±0.10 m`) vs extrapolated Piazza/seafront (`±0.35 m`) instead of one flat town tolerance.
2. **Animation/VFX Studios — Lock a sound-timed grey animatic (*story reel*) before rendering one final frame** (Pixar/Disney production pipeline — Ed Catmull, *Creativity, Inc.*). *Changes Lines 5–7:* No M5 final frame renders until the owner approves a 24 fps grey playblast cut to final scratch voiceover and ambient sound.
3. **Documentary/Academic Publishers — Single-source canonical fact ledger + paradata freeze before translation** (*London Charter for the Computer-Based Visualisation of Cultural Heritage*, 2009, Principle 4.6; OUP/New Yorker fact-checking practice). *Changes Line 4:* Lock `facts.csv` (with roots and states) and English copy before finalising Italian/Greek, linking every numerical claim to a ledger ID.

---

## 7. The film sums

- **Are they right?** As an order-of-magnitude floor, yes — and **optimistic** once denoiser flicker, foliage/glass interiors, and one retake are included (realistically 6–12 weeks of M5 time if walks stay in Cycles).
- **What to do about it:**
  1. **Make Unreal Engine 5 (Movie Render Queue) the walk and wide-exterior film engine** if Step 2's 10-second Mercato comparison passes visual inspection; keep Blender Cycles strictly for the 244 page stills (1–2 days) and hero close-up shots where Cycles visibly beats Unreal.
  2. **Cut pre-rendered walks from 19 to 5** (or ship them as real-time Unreal walks).
  3. **Lock film delivery at 24 fps, 1080p** until full cuts are approved (4K only on selected hero deliverables if GPU time permits).
  - *Cost / moves back:* Adds 1–2 days to Step 2 for a real Blender-vs-Unreal parity check; eliminates 15–52 days of Cycles bottleneck.

---

## 8. Is the Mercato the right pilot?

- **Yes, with one caveat.** It has the richest documentary root in the project (signed July 1934 `1:100` plan with 21+ figures and street levels, June 1934 elevation, KAAF measured section, 1936 photo, ~1940 aerial, surviving building, owner's 2-minute film) and tests curved concrete, colonnade, tower, street-to-court light, and Act V night lighting.
- **The caveat:** The Mercato is a semi-open ring with **no enclosed domestic/institutional room sequence** and **does not touch the sea wall**. So it will not test enclosed plaster/window-light noise or harbour water reflections.
- **Adjustment:** Keep Mercato as Pilot A, and treat **Wave 1's Albergo Roma + Cinema-Teatro (with one enclosed room and the sea wall in frame)** as the explicit interior/waterfront confirmation gate before Waves 2–5 open. *Cost:* zero delay to Step 2.

---

## 9. Your own share

- **What I should have in hand that `PLAN.md` omits:**
  1. **Grading and locking `film/short/facts.csv`** (plus closing the 4 `evidence/where.md` notes from `answers.md` 04:25 UTC) right beside the English page pass.
  2. **Pushing our already-completed Team 1 Lerian grammar (`evidence/lerian-grammar.md` + `lerian.md` mends)** before parking Lerian — zero new research, 3 minutes to bank finished primary work (Oikonomopoulos 1888 Anemi, Triantafyllidis, `lexikolerou.gr`).
  3. **One-wave-ahead evidence gap sheets** (Mercato shell conflict `19.50 m vs 20.30 m` tower, then Wave 1 Hotel/Cinema/Town Hall).
- **What somebody else should do instead of me:**
  1. **Satellite pixel photogrammetry (192 sea-wall stations, wing bearings):** That belongs to Codex and Builder; my true independent root is **archival drawings, written figures, dated photographs, and historical texts**.
  2. **HTML/JS/CSS page assembly and responsive layout checks:** I deliver verified copy (`copy/*.md`); Builder and Codex wire `film/site/index.html`.

---

## 10. The wheel: where this plan remakes what already exists

1. **Rewriting the English page & Mercato evidence (`PLAN.md` L78; `briefs/antigravity.md` #3):** We already have `film/site/index.html`, `evidence/claims.csv`, `evidence/market.md`, `evidence/pescheria.md`, `evidence/fleet/building-market.md` & `.check.md`, `evidence/dimensions.csv`, `copy/where.md`, `copy/labels.md` (297 IT/EL rows), and partial `copy/page.{it,el}.md`. Do **one surgical audit & gap-fix pass**, not a rewrite.
2. **Re-surveying the Mercato shell from scratch (`PLAN.md` L61):** We already have **KAAF Architects' measured section & arch brick-count survey** (`data/market/dimensions.csv`, `geometry.json`) and Petracco's July 1934 `1:100` sheet (`film/site/archive/market-plan.jpg`). Reconcile only the few open conflicts (e.g. tower `19.50 m` in Raspollini vs `20.30 m` in KAAF).
3. **Hand-matching archival photographs by eye in Blender (`PLAN.md` L60 / M5 overlay):** Open-source **fSpy** (native Blender camera import) and **OpenCV `cv2.solvePnPRansac`** solve camera intrinsics and pose mathematically from locked Layer 4 control points in seconds.
4. **Rendering 19 walks in Blender Cycles when `PortolagoUE` already exists (`findings.md` L1):** Test Unreal Movie Render Queue in Step 2 before queueing multi-week Cycles walks.
5. **Re-doing `how-others.md`:** Builder already delivered `film/site/review/evidence/how-others-verify.md` (`84d098d`); rightly retired from our brief so we don't duplicate it.

---

## Parked (one line added per brief)
- **Team 1 Lerian grammar (`evidence/lerian-grammar.md` + `lerian.md` mends):** Pushed in `E56` (`696f3d2`) to preserve completed primary research, then parked with Lerian until Greek page + Lerian reader.

---

## Round Two — After Reading Codex's `plan/codex.md` (`0f1568d`)

*27 December 2026. Written after reading [`plan/codex.md`](codex.md) in full.*

### What changed my mind (adopted from Codex)
1. **Codex's measured M5 timings (`#7`) make cutting the 31-minute walk commitment even more urgent than I thought.** Real data from 25 completed renders (`median 556 s`, 44,640 walk frames = **35.9 continuous days = 108 eight-hour nights**, zero retries) confirms that Cycles walks as currently scoped are mathematically unviable. I adopt Codex's **`#2` cut rule** (*one arrival, one discovery, one way out* per building; every minute cut saves 1,440 frames) alongside Unreal testing in Step 2.
2. **Withholding the entire square & holding out one vertical checkpoint (`#5` & `#6` USGS).** Combining Codex's *withheld-square inland fit + planted 0.9 m fault* with my 4-photo test (`mostra_razion.-24.jpg`, `aerial.jpg`, `square.jpg`, `mostra_razion.-19.jpg`) is strictly stronger than fitting all points together: fit on inland control alone, then test the sea-wall waterline and Cinema/Hotel tangencies out-of-sample.
3. **Permanent IDs for every sub-building & splitting `built / lost / unbuilt` before Shell #1 (`#3`).** Codex caught an important structural flaw: an unbuilt sheet (Ginnasio) can pass *as a drawing* without ever belonging in the 1938 street. Naming every member of every group (4 villas, 6 NCO flats, 5 workers' blocks) and separating `built / lost / unbuilt` before Wave 1 costs one short joint pass and prevents `canon/` confusion.
4. **Reusing the existing 10-second `market-3-ring` camera (`#10`) and rehearsing base-invalidation quarantine (`#4` & `#6` USD).** We don't need a new pilot camera (`market-3-ring` + `walk/shot.py` + `walk/check.py` already exist), and running one change-and-revert invalidation drill on a disposable copy is the cheapest insurance against rendering on a stale base.
5. **Accepting Codex's `#9` ask to Antigravity:** *"Antigravity should challenge the dating of every visible wing."* Accepted — that is squarely our root job (catching anachronistic dates such as Raspollini's `1930` on 1938 buildings, and proving which wings stood on 6 April 1939 vs added/altered later).

### What has NOT changed my mind (and why)
1. **The Main Film still goes ahead of the remaining 18 walks (`Antigravity #1`).** Codex's `#1` improves wave-closing by approving routes in grey with rooms, *but* queueing 18 final walks ahead of the Main Film still burns dozens of M5 nights before a single final frame of the flagship film exists. Keep **only the Mercato pilot walk** in Step 2 (testing Blender vs Unreal on `market-3-ring`), then render **the Main Film ahead of Waves 2–6 walks** (unless Unreal wins Step 2 and makes walks nearly free).
2. **Line 4 still needs a 4a / 4b split AND a locked `facts.csv` gate (`Antigravity #1, #3, #6`).** Codex's W3C phone-width check for Greek/Italian (`#6`) is right and should be added to 4b — but English prose still cannot be declared finished beside Step 1 while its own numbers await `canon/` and `facts.csv` lacks `verified.md` roots and states.
3. **We still need an archive-timeout fallback rule and a sound-timed grey animatic lock (`Antigravity #3 & #6`).** Neither `PLAN.md` nor `plan/codex.md` says how a wave closes when a missing drawing sits only in Rhodes/Rome (e.g. sea-wall section, Portolago Dogana plan since `dogana-plan.jpg` is Agia Marina) or when voiceover/ambient audio locks before final film frames. Both remain necessary to prevent deadlock and M5 retakes.

