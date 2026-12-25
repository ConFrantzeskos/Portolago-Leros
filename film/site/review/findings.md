# Portolago · Independent review

Reviewed through `ec12ec5`. First pass at `13383e9`. The builder lists three material changes and six open picture problems. No numbered answers yet. The new essay addresses the order in 05 and the skip label in 02 now describes the destination. The map stops remain. The lost buildings no longer sit under a “Never built” navigation link. Numbers stay with issues when their priority changes. All paths are relative to the repository. **Hold publication.**

**Picture register.** No finished batch or render log is mounted here. At `13383e9` the page check found 0 of 498 expected files (229 views in two sizes, 20 films and 20 posters). This is an inventory of the checkout, not a verdict on the render farm. No frames graded, no best or worst selected. Neither the earlier market study nor test media count towards the batch. Picture quality, motion, sound and the final grade remain open.

## Fix before release

### 46 · People and reproduced drawings have entered the public build — high, publication blocker at `ec12ec5`

`film/site/archive/`, `index.html` lines 115, 151, 221, 315–317, 333, 370–371 and 522. The 1912 group, the men in the cinema drawing, the figures in front of San Francesco, the foreground boat and the repair photographs contradict “No people are shown”. The site also includes scans of published drawings. Credits identify sources. They do not establish permission to republish. I found no clearance record here and make no legal finding.

Take the archive binaries out of the public build and out of the public branch under the project’s rules. Ask the repository owner to handle any history decision separately. Keep the references and page numbers, with links out to the sources. Pair a newly drawn diagram or an empty reconstruction with each decisive observation. Do not publish cropped alternatives from those scans. In the meantime use an explicit allowlist in the packer (30). I inspected the archive for this review. No part of it is copied into the review branch.

### 47 · Clicking Next closes the enlarged picture — high, reproduced at `ec12ec5`

`film/site/site.js` → `buildStory`, `show`, viewer click handler. At 1240 × 820 open the first available plate and click the centre of the Next arrow. The target is an SVG inside the button. The button advances, then the bubbling click closes the dialog. Replace the tag-name test with `if (!e.target.closest('button')) viewer.close()`.

On a fresh load press Right four times from the same plate. The fifth slot of 63 is `story-lepida-1600.jpg`, complete with zero natural width. Later lazy images made the list before their errors arrived. Use the pack manifest for the gallery. If both candidates fail at runtime, remove that candidate, keep the direction of travel, try the next once, and close when none remain. Testing those two changes in browser memory kept the dialog open through four centre clicks and a return via Previous. No site files changed.

### 34 · Upgrading can blank out a complete set of pictures — high, reproduced at `6565aa8`

`film/site/pack.py` → `fresh`, `site.js` → `picture`. Keep an existing large and 800 px market photograph newer than its source. Repack. The new 1600 px file is never made. Serve those two sizes at 1920 × 1080 and go to `#buildings`. Chromium requests `market-square-1600.jpg`, reports a complete image of natural width zero and removes the availability message. The large picture is sitting on the server. Test all three paths for freshness (extends 28). Advertise only the widths that actually exist, including on the story plates. Test old output plus an interrupted upgrade.

### 43 · The moving layers have no scene instructions in a fresh clone — high

`pipeline/vision/alive/probes.py:45`, `layer.py:213`, `flag.py:140`. At `6565aa8` list `git ls-tree -r HEAD -- pipeline/vision/alive/scenes` in a checkout of that revision. Empty. The probe glob finds zero moving jobs. Run the input reads alone for 05 and 33 and both raise FileNotFoundError. The separate flag path also fails. Five layers in `make.py` depend on this folder. Two of the new story pictures require completed 05 and 33 clips. A local render machine may have the missing inputs. The clone cannot reconstruct them.

`pipeline/.gitignore` excludes all JSON. Add `!vision/alive/scenes/*.json` below that rule, restore the five **prop-only** manifests and the 33 flag description from the reviewed project data, and check all six before launching any job. If generated, ship the generator and invoke it in the build instructions instead. Reject obsolete human cast entries.

### 21 · The upload instructions lose every film — high

`pipeline/vision/SECOND_MACHINE.md` §7 passes `out/page` to both encoders. Follow the resulting filenames for the first walk. `cut.py` writes `page/walks/market.mp4`, while `site.js` asks for `page/media/walks/market.mp4`. The same extra level is missing for the main film and all posters. Running `pack.py` against an empty input tree creates only `media/stills`, leaving the discrepancy intact. Pass `out/page/media` to **both** encoders, keep `out/page` for the packer, and stage only the web derivatives. Check 20 video URLs and 20 posters from the actual upload root. Keep intermediate WAVs and 4K masters out of the upload.

### 22 · The school disappears on “Here it is” — high, reproduced with a test mesh

`pipeline/vision/lago.py` → `WITHOUT`, `farm.py` → `left_out`, `film/short/cut.py` → `film_frames`. With an identity site transform and a 28.5 × 14.3 × 8.95 m school box, 39 retains the mesh and 39b excludes it. The actual mix takes a white building pixel from 255 at 0 s to 0 at 7 s. The script calls for the reverse. The Ginnasio walk also ends on the empty 39b. Move the `("@ginnasio",)` exclusion from `lago-39b` to `lago-39` and invalidate both takes, the walk and the film. If using existing takes, reverse just this pair in the mix and end the walk on 39 instead. Keep the town hall disappearance in its present direction.

### 23 · All Greek letters become the missing character — high, reproduced

`film/short/cut.py` → `face`, `set_line`, `film_titles`. At 36 px, the size and bytes of `face(36).getmask(ch)` match the missing glyph U+FFFF for **all 55 distinct Greek letters** used in the titles. None of the English or Italian characters failed that test. The burned-in Greek film cannot be released with this face. Use a licensed Greek face covering all the accents, pass it to both measurement and drawing, and reject any missing code point before encoding. The three web VTT files separately match the generator.

### 24 · The film check passes without either transformation — high, reproduced

`cut.py` → `survey`, `film_frames`, `exactly`. Provide just the 42 primary filenames, with a probe returning each expected frame count at 1920 × 1080 and 24 fps. The error list is empty without 36b or 39b. The missing files silently cancel both dissolves. Even `list(exactly(iter([1]), 216, "lago-36b.mp4"))` returns 216 frames, holding one for 215 extra frames despite `HOLD = 12`. Validate every `into[0]` against its owning cut as a required input. Fail the final cut on missing media, bad rate or short reads beyond HOLD. Allow deliberate still cards only for drafts.

### 25 · A named retry can replace the marsh with an ordinary town render — high

`pipeline/vision/farm.py` → `jobs`. Pass `["lago-02"]` with that shot in the table and count 1. The only job is a normal key at 2400 px. It can enter the ordinary clip queue, after which `alive/make.py` skips the existing MP4. Requesting 09 by name gives only a key, which the queue excludes, leaving no composite. In the named branch yield a key only outside SCENES. For SCENES or LAYERS also yield a named alive job, pass the name to `alive/make.py` and check the resulting clip. Test 02 → alive only, 09 → key then alive, 14 → key only. Recheck the marsh for any town planting before accepting it.

### 26 · The new palms evade the pre-town filter — high for visibility flags

`town.py` → `palms` links “Palm 1 of the court” and street palms such as “Palm 3” to Setting. Run the actual `alive/probes.py` LATER pattern on either name and `shoot.BUILT` on Setting. All miss, although the former Phoenix names matched. The marsh probes retain later planting. Add `^Palm [0-9]+\\b` to LATER or tag these objects as post-drainage and exclude by tag. Invalidate both marsh probes when fixed. Red gum names match the current filter. No claim about a visible silhouette without the frame.

### 27 · Loose rocks are still scattered inland — high for placement code

`town.py` → `plant_town`, `Garden.spread`. With one candidate at grid (2650, −3500), height 12 m and seed 1938, a “Rough ground” rock is accepted. The rough-ground and hill loops explicitly request loose rocks and boulders. The bank limits in `stones.py` never reach these paths. Remove free rock and boulder instances from the inland scatter lists, including loose stone and pebble scatters under the strict brief. Keep the continuous hillside surface. Allow loose material only via the surveyed bank and test its two landing gaps.

### 48 · The airmen’s village switches from proposal to fact and back — high

`index.html` lines 124 and 399. “The airmen had a village of their own” turns the plan into evidence of occupation. F59, F101 and F102 put both schemes on paper. “Beyond the hangars the plan shows a village laid out like a park. Neither of Di Fausto’s schemes was built. The base took its name from Rossetti, a pilot who died in 1924.” “Was killed” needs a cause of death. A small plan paired with a contemporary view would show what is absent. Provide a link to the original plan beside the reconstruction.

### 37 · The old camp is made visible after its replacement — high

`film/site/index.html` → `#lakki`. F68 dates the replacement to November 2021. F69 identifies the building visible in 2025. “From the old town hall you can see the closed centre across the bay at Lepida. It replaced the camp for asylum seekers in 2021.” Keep the view. It turns the opening question about the width of the bay into a question about who can cross it.

F39–42 distinguish administration, celebration and an untraced naming act. “Britain handed Leros to Greece in March 1947. The Dodecanese celebrated union on 7 March 1948. The town is now called Lakki.” F43, F15 and F44 support the church, bank and reported fate of the bronze. Leave the bell explicitly in the realm of local memory.

“Greece went on finding uses for them” treats confinement as estate management. The paragraph folds sites into one and returns from the 1980s to 1967. Use 11 and F45, F47–50, F53–55, F73. “In 1949 a technical school for boys opened in the former naval barracks. Many of the boys were captured partisans or young leftists. The first 300 psychiatric patients arrived on Leros in 1958. After the coup of 1967 the junta held political prisoners in barracks at Lakki. In the early 1980s a visiting journalist reported two doctors for thousands of patients.” Give the 1989 headline its date and credit. Cut the implication that the article emptied the wards.

### 38 · The evidence runs out before the best details — high on the register, originals outstanding

`index.html` → `#lire`. The new town needs the land decrees right beside the funding request. Use F07–11, with Hughes and Issaias p. 1251 beside the paragraph. “In 1924 a decree forbade Greek owners in the Dodecanese to cultivate their fields. Four years later another decree transferred land left fallow for **more than** three years to the Italian state.” Give a page or testimony for the farmers hired to carry cement on their own land. Otherwise cut. The Greek rhyme needs the actual transcript, speaker or collection, line reference and translation credit. “Lerians in 2010” does not establish the words.

Keep the request for fifteen million lire and the ministries’ split (F10 names Air, Navy, War and Finance). Lago’s letter is already printed in two languages above. Cut its second appearance, “it explains nearly everything” and “few architects have been so lucky”. Keep the four months between plans and the two buildings that opened in the interval (F13–14, F77). The customs house alt describes a rounded front and shutters. The cut corner in `customs.py` and the building entry suggest “The entrance to the customs house cuts across the corner beneath a tiled canopy.” Confirm it against the plate.

### 39 · Two raids share a first bomb — high

`index.html` → `#war`. The chapter called “September” runs from October 1940 to November 1943. Call it “The war in the bay”. F80 records a British raid, without establishing primacy. The local story in F34 specifies a German bomb. “British aircraft bombed the port in October 1940. The Italian bulletin reported 34 dead in the raid. The church was hit.” Later, “Local tradition has the first German bomb stopping the market clock. We found no contemporary record of it.”

Use “The wireless announced Italy’s armistice on 8 September 1943.” F81–82 separate a mission on the 12th from troops on the 15th. Give the child his own paragraph. “In 2010 a survivor recalled the morning the Vasilissa Olga sank. He was nine. His mother had sent him aboard with basil for the flag. He swam ashore with a burnt hand.” F33 and F83 support that much. Source the dressing, flowers, apple and first sight of the flag directly or lose them. Keep “about seventy” for the dead.

The surrender now comes before the flag on the page. Keep that order in the cut (10). F85–88 give the date without the hour, and the deprivation as testimony. “The garrison surrendered on 16 November. At dawn next morning sailors climbed on to the barracks roof to take down the Italian flag. Italian prisoners recalled going without rations for about five days. Islanders brought them food.” The market control contains three years. “The same view in 1938, twice in 1943 and again in 1948. We imagined the objects on the ground.”

### 10 · The surrender runs backwards — high

`film/short/script.md`, shots 32–35, and the English titles in `pipeline/vision/lago.py`. F85 dates the surrender to 16 November. F86 dates the flag to dawn on the **17th** and cannot identify the precise barracks. “On the last morning” before the dated market shot makes the act a last stand. It was an act after defeat. Cut 32 → 34 → 33 → 35. Over the wire use “16 November 1943. The garrison surrendered.” Over the flag use “At dawn next day, sailors climbed onto a barracks roof to take down the Italian flag.” Carry the veterans’ account into the loaf without converting an estimate into a stopwatch (F88). “Italian prisoners remembered five days without rations. Islanders brought them food.”

### 11 · One corridor is made to stand for three institutions — high

Shot 38. F45 identifies a school in former naval barracks. F48 concerns the island’s asylum. F50 concerns four-storey barracks at Lakki. None of these entries establishes the succession in the corridor shown. The school and asylum dates even overlap. Cut “boys the state wanted to correct”. Hold on the empty passage for the second sentence. “In 1949 these barracks became a technical school. Among the boys were captured partisans.” Give the asylum and political detention separate, dated lines on the page (F45, F47–50, F73). If retaining the headline, name *The Observer* and date it to 1989 (F54).

### 12 · The film invents a naming day — high

Shot 37 and `index.html` → 1948. F39 gives the handover in 1947. F41 distinguishes treaty, legal effect and ceremony. F42 explicitly lacks a renaming act. “7 March 1948. The Dodecanese celebrated union with Greece. Portolago is now called Lakki.” Move the conversion of San Francesco into a separate “After the war” line. F43 has no 1948 date and F44 is hearsay. “A local story says the bronze soldier outside the barracks was melted down for a church bell.”

### 13 · A source key goes nowhere — high

Shot 15. There is no B12 in `film/short/facts.csv`. F30 concerns the chapel, F62 concerns the school today. Neither establishes the classroom language. Cite the local school regulation or replace the line with “Where the school court opens to the sky, the church of Panagia Limniotissa once stood.” On the school page name the disagreement (F30). “Martinoli and Perotti say the church was demolished. Aslanidi says it became part of the upper floor.” Add Aslanidi, p. 71, to the sources. Caption the upper chapel as a reconstruction without implying the original church survived.

### 14 · The account of the design is more certain than the model — high

Cover, Making, film credits and `script.py` treatment. “As it was designed” conflicts with the west arcade added to the market, brick replacing shutters on the customs house, the cinema exits and the town hall’s lost wing. The latter follows three photographs rather than sheet D (`pipeline/vision/townhall.py`, opening notes). To meet the design brief, restore the drawn variants in the design views and identify any separate built variants beside their plates. Until then, use “Portolago, now Lakki. A reconstruction from plans and photographs.” Replace the sweeping architects’ credit and unsupported end year with “Most of the town was designed by Rodolfo Petracco and Armando Bernabiti.” (F77, F59.) Put the invention of street life in the first minute. Delete “Figures may be added later” from the treatment.

### 15 · April 1938 cannot contain this town — high

`index.html` intro and Making, shots 19, 24 and 26. The cinema opened in October, the church was completed in May 1939 (F28) and work on the first workers’ house began in 1939 (Martinoli and Perotti p. 233, summarised in `data/atlas/flats.md`). The kitchen appears before the cut out of the spring day. Also, shot 27 specifies September light. Move the kitchen out of the dated day or explicitly announce the composite. “We borrowed the light of 21 April 1938, the day the hotel opened. Some of the buildings you’ll see were still on paper.” Keep the different years in the market. Its four returns are the film’s best device.

### 16 · A boy, a ship and a sentry compete for seven seconds — high for timing, editorial judgement

Shots 29–30. The second caption runs to 170 characters in 7.5 seconds, nearly 23 a second before the eye can return to the empty bay. F83 is a recollection. F89 is a reading of an inscription too small to check. Give the witness his two shots. “A boy of nine remembered taking basil out to the destroyer Vasilissa Olga for her flag.” Then “26 September 1943. The ship sank in the raid. He swam ashore with a burnt hand.” (F33, F83.) Leave the last seconds bare. Put the casualty estimate with its source on the timeline and save the sentry for a note with a legible transcription.

### 01 · Two films can run on top of one another — high, reproduced

`film/site/site.js`, `buildCover`. With a playable silent test clip, press Play, Shift+Tab, Enter. The covered Play link still works. Chromium showed two playing videos at 0.42 s and 0.20 s. Shift+Tab twice from the first player and press Enter to reach Making while the hidden film runs. Use one native modal dialog, return early if open, and pause and remove the video on close or navigation. Return focus to Play. Repeat both sequences and assert at most one playing video and none after leaving.

### 02 · Seventeen dead stops between the keyboard and the buildings — high, reproduced

`film/site/index.html` skip link and `site.js` → `buildMap`. Tab, Enter on “Skip to the buildings” goes to the introduction. Tab again lands on an unnamed market outline. Enter does nothing. There are 17 such SVG paths before the working list. Point the skip link at the already focusable `#buildings`. Give those paths `tabindex="-1"`, retain their pointer actions and use the named list for keyboard access. Tab from the skip destination should reach the first card.

### 03 · The first available picture can disappear twice — high, reproduced

`site.js` → `buildCards`, `fillReel`, `fillStills`. Serve only the two sizes of `market-oculus` (fourth in the list), no walk or poster. The card says “Pictures coming soon”. The entry shows the picture but has zero enlarge controls and no rendering disclosure. Even a first-choice, large-only `cinema-front.jpg` loses its card. The first three thumbnails are the only candidates. Use the first available size of the first available view in a file manifest. Make the lead open `view(stills, 0)` when used as a still, and keep its caption and reconstruction credit with it.

### 04 · The picture is cropped before it can be read — high for geometry, judgement for composition

`style.css` → `.cover-picture`, `.reel .frame`. At 390 × 844 the full-bleed cover can show only 26% of the width of a 16:9 poster. A clock and its shadow can be on opposite sides of the crop. In a 1920 × 720 frame the entry holds a 1700 × 956 plate in 1700 × 662, cutting away about 31% of its height. Give the cover its own portrait composition or move its type off the image. Keep entry plates whole with automatic height or `object-fit:contain`. Check cornices and pavement together before signing off.

## Other reproducible code faults

### 44 · A half-written clip stops all remaining stills — high, reproduced

`film/site/pack.py` → `moment`, `main`. Put an empty `keys/clips/lago-02.mp4` under an otherwise empty input root. The decoder cannot read the requested frame. `moment` returns None and `save` raises AttributeError at `im.height`. Release the capture in a finally block. Assign `frame = moment(clip, t)`, report the shot and time and continue if it is None. Summarise failures with non-zero status at the end. Publish finished clips by atomic rename.

### 45 · The media check misses the film plate and can change its denominator — high

`site.js` → `check`, `buildCover`, `buildFilms`. At 1920 the empty checkout returned “0 of 838”. With stand-in 800 px and full plates and selected 1600 px views it counted 841. Removing the failed cover before `check()` drops its three paths. In the second case the missing list omitted `media/stills/film-1600.jpg` even though the film section requested it. Count a set of URLs from the delivery specification before any DOM removal. Include the film lead and any enabled comparison pairs. Several margin plates are already in the building list. Count them once and require the same denominator on an empty and a full server.

### 51 · The uploader also takes four orphan archive files — high

`ec12ec5`, `film/site/pack.py` → `main`. The site has 35 distinct archive figures and 35 corresponding entries in `archive/list.csv`. The directory has **37** full JPEGs plus 32 derivatives (12,113,076 bytes total). Both widths of `market-front` and `lepida-command` are unlisted. With an empty render folder all four still reach the output. Extend 30’s allowlist with a release check that rejects unapproved media and compares the delivery list with the actual folder. Remove the reproductions from publication under 46. Documentation saying the packer supplies every medium also needs the separate film steps in 21.

### 28 · A stopped run cannot repair its own photographs — high

`farm.py` → `main`. Start the view job with only its NPZ present. A stubbed run skipped development and reached “ALL DONE”. The real packer requires JSON as well. Separately, supply `views/market-air.npz`, its JSON and a newer large JPEG but no thumbnail. The packer reported one picture and wrote no thumbnail. Resume from an existing valid NPZ, rebuilding missing JSON and PNG via temporary files and atomic replacement. In `pack.py` regenerate if **either** JPEG is missing or stale. Include metadata and crop changes in the freshness test.

### 29 · Failure still looks like success to automation — high

`shoot.py` → `main` with an empty site catalogue and job `missing:front 1920 64` prints a KeyError, then returns normally. `farm.py` catches job errors and still logs “ALL DONE”. `film/short/buildings.py` with all market inputs present and a stub encoder returning 1 prints FAILED then “ALL CLIPS WERE THERE” and exits successfully. Collect failed jobs, continue independent work, then raise on a non-empty failure list. Check child return codes and output files, including the posters. A newer market MP4 with no poster currently skips the encoder too.

### 30 · The uploader includes review material — high, reproduced

`film/site/pack.py` → `main`. Pack the review checkout to an empty folder. The output includes this file and the layout studies, whose relative image links cannot work in that bundle. The recursive copy will also pick up stray files added under the site. Allow only `index.html`, `style.css`, `site.js`, `places.json`, the licensed font files and captions. Stage media separately. Assert that no review directory enters the upload.

### 31 · A poster cut from a dissolve changes between exports — high

`cut.py` → poster-only start index. Feed constant single-byte frames 16 and 224 for shots 01 and 02. At 11 s (frame 264), the full sequence yields 75 and `--poster-only --poster 11` gives 224. Shot 02 starts at 252 with 36 frames of overlap. When `poster[0] < CUTS[start].start + CUTS[start].mix`, start one cut earlier, bounded at zero, and use that earlier start frame for enumeration.

### 32 · Camera clearance uses the previous film — high for omitted coordinates

`pipeline/vision/moves.py` → `eyes` visits FILM + EXTRA. The live table also includes `lago.shots(shot)`. Test for shot 03’s first grid position (2906.6, −3924.6, 4.2) in `moves.eyes({})`. It is absent despite being inside the town and below 14 m. The planting and furnishing passes cannot protect that camera. Include the current film moves in the surveyed iterator, excluding separately composited scenes. Test each low, in-bounds camera against the clearance list. This demonstrates an omission, not a proven branch in the lens.

### 33 · The written script identifies the wrong barracks — high

`film/short/script.py` → `SEEN["lago-20"]` says “infantry barracks”. The active shot’s site is `barracks`, the sailors’ building, also used by `buildings.py`. The infantry site is `regina`. Change the line to “The sailors’ barracks, seen from the quay.” Regenerate the script. At the same time remove the F-only filter from the facts assertion for ordinary captions. The missing B12 in 13 currently passes unnoticed.

## Reading and navigation

### 35 · A reader can lose a whole chapter on the way down — high on measurements, medium on impact

`index.html` → `#story`, `site.js` → `buildStory`. On a still-empty server, the 390 px document shrank from 40,974 to 29,664 px as I visited the chapters. At 2560 it fell from 67,323 to 27,382. Missing lazy images collapse only when approached. Even landing on “A bay like a lake” left seven chapter links above the heading on the phone. Omit known gaps when packing. Keep the caption and dimensions of a real picture during a transient failure, with a retry button. Check direct links and history return with an incomplete batch.

### 36 · The catalogue runs twice — high on requests, editorial judgement on sequence

`site.js` → `buildFilms`, `index.html` → `#films`. On a cold 390 px cover I counted 78 media HEADs before scrolling. The film list alone asks for nineteen walks and 57 stills. At 2560 the six-minute film is a dark rectangle with “Coming soon” in a corner. The same destinations appear as nineteen film cards, map entries and building cards. “Watch” opens another page with another Play control. Let a single index carry the walk duration next to each building. List available films only. Load the film in a dialog where requested and return focus there. Today the second Play invokes the first, scrolls back to the top and hands focus to the cover on close. See 01 and 08. The new large descriptor is 2880w even for a 1920 px source.

### 05 · First pass, now superseded in part · The essay begins after the catalogue — high for measurements, editorial judgement

`index.html` → cover, introduction, map, history. At 390 × 844, “Portolago” appears three times above the fold. The first card section starts at y=3,556 and history at 11,165. After a map, nineteen names and another nineteen cards, the reader finally learns how land changed hands. Lead with the market roof seen from above, turn the page to look up through it and ask who the town was for. Set Lago’s promise against the land decrees and the two housing streets. Keep the map as an index. While films are missing, give one availability note and one route into the work. Remove the nineteen red apologies.

### 06 · “All buildings” takes the reader back to the map — high, reproduced

`site.js` → `route`. Open the market from the legend and click “All buildings”. The address says `#buildings`, focus is on the legend and the heading is still 1,941 px below the frame top on the phone, 874 px on the laptop. Restore `left.y` only on history return. On an explicit link, scroll to and focus the named section. Label the fourth section “Lost and unbuilt” throughout. Two of the entries under “Never built” once stood here.

### 07 · The frame steals the address and the bottom of the cover — high in simulation, live host unverified

`film/site/README.md` WordPress instructions. A same-origin test parent with a 96 px header and a 100svh iframe put the film link at y=836–910 on a screen ending at 844. Changing to `#market` leaves the parent address pointing at the cover. Size the iframe to the space below the actual header, give it a descriptive title and provide a “Copy building link” action for the direct entry URL. Verify parent reload, Back and fullscreen on staging. The archive’s second link alone opens a different site document inside the reader. Use `target="_top"` consistently for leaving the study.

### 08 · Forty-three probes to open one entry — high, reproduced

`site.js` → `stillsOf`, `picture`. A cold direct visit to `#villas` with stand-in images made 43 media HEAD requests and three media GETs. The lead waits for both sizes of all 19 views, then for walk checks. Have `pack.py` emit an availability and width manifest. Read that inline, issue the lead GET first and leave the rest lazy. A hard-coded 2560w descriptor also misstates a 1920-wide file. Use actual pixel widths. Local counts measure requests only. No live download or playback time claimed.

### 09 · The type gives the least space to the evidence — medium

`style.css` → `.entry-head`, `.facts`, `.entry-body`, `.m-scale`. Keep the Baskervville titles and the quiet italic. The 390 px market page gives the first screen to title, map and catalogue details. The first sentence begins at y=865. At 1920 the masthead takes 498 px before a single picture. Start with a shorter heading, a whole plate and a line that points at something in it. Put the record below. At 768 the map scale renders at about 10 px (13 × 688/900). Set labels in screen units. Keep the numbered list, which also gives small targets a usable alternative.

## Line edits and source checks

### 49 · Where the new sources change the story — high on the register, medium on attribution

`index.html` at `ec12ec5`. The new evidence improves the financial story considerably. Put the reduced programme next to the full one. Let the reader notice which buildings disappear.

- **Lake and lire, 107–172.** F97 supports the houses and missing shore road. Drop “the best”, “waiting for something” and the inference that Lago himself said “wretched”. F98 gives expected profit. “Lago expected the cinema and hotel to turn a profit from the start.” Source his wider social ambitions separately. F99 gives the date and the concrete. “The customs house and the Fascist youth hall opened on 28 November 1933. A bundle of rods in two colours of cement marked the corner of the hall.” Cut the boys. F93–96 support the sequence of plans and the omissions. “In July 1933 Lago sent Rome two budgets. In the cheaper one the market, cinema, hotel, hospital, infantry barracks and some housing had gone.” Put this *before* September’s plan.
- **Curve, 177–235.** The Venetian windows, Gothic proposal and Florentine barracks earn their place (F92, F102). Drop “quick conversion” and “who had the job before them”. Replace “the best single picture” and “yards and sheds that nobody drew” with “Behind the two curves of shops, the aerial photograph shows yards and sheds.” Lose the men at the cinema. “The entrance frame runs straight past the canopy to the roof.” The postcard supports the inscription. Keep it.
- **Rank, 244–272.** Check 191, 217, 244–245 and 397 against the attribution notes in `places.json` and F77. A name in a caption reads as a signature. Use “Market on Via dei Veneziani, 1934. Attributed to Rodolfo Petracco.” And “Four flats for non-commissioned officers. Martinoli and Perotti suggest Armando Bernabiti.” Qualify the villa, secondary school and Lepida designs wherever attribution is uncertain. F95 supports the civilian majority in the *programme*, not a census. Drop “the navy had been here longest”. “On 4 September 1925 a decree expropriated the land for the naval base. A villa on the shore became its headquarters.” (F91.) Introduce the key as what the drawing shows.
- **Day and Lakki.** F103 supplies the new contrast in funding, not the classroom language rules (41). F100 supports room counts and later alterations. The claim about reverting to an old name has gone. Keep the separate dates in 37. F106 and F43 give “British aircraft hit San Francesco in 1940 and German aircraft in 1943. A committee formed in 1950 and the church was repaired in 1951. Today it is the Orthodox church of St Nicholas.” Remove the assumed opening date, “half the neighbourhood” and the claim to recognise the same group inside.
- **Paper.** F104 supports the fortress and the delay in funding. “In 1930 Bernabiti drew a church like a fortress. By the time the money came, five years later, his design had changed.” Verify when it changed or end after “five years later”. F105 establishes the nursery design only. Do not claim that this version and the undated second barracks remained unbuilt without a reference for each. Lose “we think the town did better out of it”. Let the two silhouettes decide.

### 40 · The planting date is a design decision — high on scope, provisional on the ground

`#lake`, `#rank`, `lago.py` shot 03, `town.py` → `plant_town`. F02–03 establish winter water and Italian drainage planting at the base. F06 dates the start of base works to 1923. None gives an island-wide botanical inventory or dates every tree on the northern shore. Cut “nothing grew higher”, “one of the first”, “the island had never seen one” and the claim that camouflage alone made the town green. “In winter water stood behind the bay. The Italians planted eucalyptus at the naval base to dry the ground.” For the caption use “How a drainage planting might have looked before work on the town began.”

**Direction for 1938.** Favour earlier planting on the marsh, before construction in 1933, as a working hypothesis. Give the surviving grove the taller, wider trees. Break its regular eight-by-seven rhythm with unequal gaps, including a few where building work intervened. Keep smaller replacements at the road edge. Do not date a present crown from its size. A pre-Italian marsh, Italian drainage works and a finished street need three distinct planting states. The first must have no gums. In the second show the new planting before any town façades. Ground the third in the dated aerial wherever a crown can be located.

Distinguish a high pine canopy on dark fissured poles, a dense broadleaf canopy and the more open gum with pale branching limbs and hanging sprays. In a distant view, look for small bright windows within each mass of shade and much larger openings between boughs. A flat frill round an opaque green centre fails. Avoid applying limewash to every trunk or copying modern tree girths without period evidence.

### 41 · The photographic day is impossible even as a lighting claim — high

`#day`, `#paper` and the technical note. F27 describes a starting point. `pictures.py` uses the school’s sea view dated 21 March 1939 and shot 27 dated 8 September 1943. Shots 11 and 12 move from 16:24 back to 10:18. “We calculated the light for most of the film from the sun’s path over Leros on 21 April 1938. We have brought together buildings that never stood complete at the same time.” Say this above the first picture. F26 and F28–29 support “The hotel opened in April 1938 with nineteen rooms, six baths and a billiard room. In October the governor spoke from its balcony to open the cinema. San Francesco was finished the following May.” Lose “After that came the films.”

F20–21 and F76 give names, trades, ownership and memories. Retain the eight trades in order, name Kafentzis and link his account at the first shop. Check the tailoring relationship, opposite shops and language of every sign against it. Mark reconstructed lettering. Neither the classroom ban nor the alternative account is sourced in the register (13). “The school court occupies the site of Panagia Limniotissa.” Give the language question a named witness or leave it out.

### 42 · Give the last word to Lakki — editorial judgement, high on dates

`index.html`, introduction to `#paper`. The strongest hinge is the word **court**. It changes from a hole in the market roof to the site of a church and finally to a place where children dance.

- **Opening and lake.** Drop “one of the best” and the repeated summary of the whole film. “The customs house opened in November 1933. Ten Novembers later German troops took the town. Today it is called Lakki.” (F14, F85, F42.) Keep the hidden harbour mouth. F01 has rival explanations and a possible earlier use of the name. “The enclosed bay looks like a lake. The governor’s surname was also Lago.” Delete “Both may be right.” F05–06 support the occupation and base dates. Identify the newspaper, issue and page before giving the treaty interval and requisition counts.
- **Curve.** Cut the mainland stereotype and “the sun does the decorating”. Put the school interior after the façade and let it answer “How deep is an arch? Here there is room to walk between the arcade and the classroom wall.” Check continuous shade all the way to the cinema before promising it. Replace “the town’s water” with “a water tank” (F22). Lose the market’s imagined minimum shopping list and the verdict “handsome”. Give the actual column and opening diameters from F25 and the party inscription with the drawing reference in 17.
- **Rank.** F16–18 give two households, four, camouflage and the regiment. “The upper flats have their own outside stairs. At the turn, a landing becomes a balcony.” Cite the workers’ detail sheet before ascribing a choice of handrail to cost. Replace the guessed proportion in uniform with the arrival figure from F07. End on the three bays under one lintel, before “tries so hard”.
- **Paper.** F36, F58–59 distinguish a lost wing from two projects that never opened. Label them individually. The 2009 restoration date conflicts with 2006 in F67. “The cinema shows films again.” Credit the 2026 hotel report (F63), date the clamps to 2025 (F65), and name the proposed archive (F66). Cut “the only way”, “less far off” and the return to Lago’s promise after the wards. If needed, “The 2021 census counted 2,093 people in Lakki” (F71). End instead with “Where the church of Our Lady of the Lake once stood, children learn Greek dances in the school court.” (F30, F62.)
- **Film 41.** The revised “It is still there” leaves the antecedent floating between Italy and the town. Use the school line in 17. Let the last shot answer whether the town remains.

### 17 · Film titles, in projection order — high on citations, medium on cuts

Change the English at source in `lago.py`, reconcile `titles.json`, then regenerate the script, subtitles and embedded copy. The lines below also apply to the site captions. Recheck the translations with native readers. Evidence numbers refer to `film/short/facts.csv`. A register entry supports only what it actually says.

| Shot | Problem and proposed line |
|---|---|
|01–03|F01 supports the lake comparison. Keep it. F02 establishes winter flooding. F03 establishes planting at the base, not the absence of every earlier tree on the island. Keep the early frame free of eucalyptus. “In winter, water stood behind the bay.” Then “In the 1920s the Italians planted eucalyptus to dry the ground at the naval base.”|
|05–07|Opening with aeroplanes erases the preceding marsh and the occupation (F05–06). “In 1923 Italy began work on a seaplane base across the bay at Lepida.” Keep the sum and the extraordinary “pleasant and smiling” (F10–11). F77 does not assign the sea wall and shop glazing personally to both men. “Rodolfo Petracco and Armando Bernabiti designed most of Portolago.”|
|08–11|F26 records a room. “The hotel opened on 21 April 1938, Rome’s official birthday under Fascism. Nineteen rooms, six baths and a billiard room.” F21 identifies ownership of buildings, not businesses. F20 cannot certify every sign. “Greeks owned all but one of the seven buildings on the shopping street. The exception was the Fascist club.” Leave the curved window wordless.|
|12–14|F22 gives a tank, not the entire water supply. F25 gives dimensions, not produce. “The market opened” would also go beyond the evidence. Use “The market was finished in 1936. The clock tower holds a water tank.” Then “Sixteen columns surround a circle of sky twelve metres across.” Keep the isolated year.|
|16–18|“A handsome town” instructs the eye. F36 is about the lost wing. Cite the Municipio sheets in Raspollini, figs 33–36. “The town hall and the Fascist Party shared a roof.” F16–17 give the sharper cut. “Two families to an officers’ villa. Four to a block on Viale Impero.” Then “Military rules kept the houses small and far enough apart for trees to hide them.”|
|20–25|F07 cannot support “Most of the people you passed”. F23 is a disputed plan with a civilian majority. “In the summer of 1933 some eight hundred airmen arrived with their families.” Keep the saws and serenades explicitly as memories (F76). Cut “After that came the films.” “In October 1938 the governor opened the cinema from the hotel balcony.” (F29.)|
|26–28|F80 reports deaths in a raid, not necessarily inside the church. “British bombs hit the church in October 1940. The Italian war bulletin reported 34 dead in the raid.” F81 names an armistice. “On 8 September 1943 the wireless announced Italy’s armistice. The church bells rang until late.” F82 supports the two-month defence.|
|31–32|F84 has a detail worth more than “as well”. “When bombs hit the hospital, the wounded went into a tunnel 150 metres long.” Keep the mixed nationalities if a second cue fits. F85 separates landings. “12 November. German troops landed at dawn. The parachutists came later that day.”|
|34–36|See 10. Use F87’s May 1945 in the timeline. F36 supports the missing wing. “The seaward wing of the town hall was never rebuilt.” Let the change on screen do the rest.|
|39–40|“Some of it” has the asylum for its nearest antecedent. “The secondary school stayed on paper. Its classes met above the market.” (F58.) F63 and F67 are reports. “In 2026 the local press reported the hotel’s handover to the municipality. The cinema was showing films again.”|
|41–42|F62 gives a fine last human action without a figure. End the words with “In the school court children learn Greek dances.” Lose the second ending about the empire and the third about unchanging light. F71 counts 2,093 in 2021, not today. Leave that figure on the page and let the last view of the bay run without words.|

The other shots have no spoken or written historical assertion to clear. Check the images separately. In the treatment, “ends in the round court” overlooks shot 42. Write “We rise above the school, then return to the bay after dark.” Use UK “towards” and “shopfronts”. Remove the formula “a love story, and the loved one is a town” and start with the marsh.

### 18 · The public timeline blurs dates that the register separates — high

`film/site/index.html`. F05–06 support 1912 and 1923 at year precision. Name Hughes and Issaias (p. 1251, F08–09) in place of “one scholarly article”. “In 1924 the authorities barred Greek owners from cultivating their land. Four years later the state laid claim to land left fallow for more than three years.” Retain the 1932 letter, 1933–34 plan revision and qualification on population (F10–14, F23), market completion and hotel, cinema and church dates (F22, F26, F28). Put the separate 1940 raid before 1943.

* **1943.** The present wording can put the landing on 8 September. “Italy announced the armistice on 8 September. A British mission arrived on the 12th and troops followed from the night of the 15th.” (F31, F81–82.) Keep the sinking and label the clock tale local (F33–35). F39–40 support the British administration and the qualified salvage story.
* **1948–67.** See 11–12. F45 supports the school dates. F47 does not securely date the first arrival. “By 1958 a psychiatric colony had opened on Leros. In time it held thousands of patients.” (F47–48.) For the 1,200 prisoners cite the Museum of Democracy directly and check its text before retaining the estimate. F50 is based on a search summary.
* **1989 onwards.** Keep the exposures, the 1998 count, the camp and its replacement, and the census (F54–55, F68, F71). Attribute the 2026 notices as in 17. Replace the rolling “more than seventy-five” with “The first buildings opened in 1933. A decade later the garrison surrendered.” (F14, F35.)

The map’s distances are defensible as straight lines. Its own metre coordinates give 34–62 m between the three centre pins and 523 m from market to hospital. The opening quote is an extract from F11. Keep the Italian alongside it. Drop “the pages below go round it building by building” and “because somebody meant them”. “Two buildings have gone. Two never left the drawing board.”

### 19 · Building records give old measurements the last word — high on discrepancies, medium on attribution

`film/site/places.json` and the copy in `index.html`. The survey, source notes in the relevant building modules and the bibliography permit the checks below. Add the precise references to the entries. Internal modelling notes establish what the team did. They cannot authenticate an archive photograph. External originals still need opening. The 229 alt texts describe intended shots. Match them to delivered files before use.

| Entry | Evidence and edit |
|---|---|
|Market|F22, F25, F65, F70. Name the archaeological register and Elfallah (2025) for listing and clamps. Replace “names nobody” with “Attributed to Rodolfo Petracco. The local record leaves the architect unnamed.” Lead with “Four passages take you from the shops to the court. Look up. The opening is twelve metres across.”|
|Cinema|F29, F67 and `cinema.py` disagree or refer to different works in 2006 and 2009. Drop the restoration year pending a works record. “On the early postcard the portal rises about 70 cm higher than it does today.” Credit the estimate. Delete “Every dimension indoors”. “The plan gives the staircases, stage and seating blocks. We supplied the seats, curtains and lamps.”|
|Hotel|F26, F63 and Raspollini figs 17–19. “It opened” appears to refer to a door. “When the hotel opened on 21 April 1938 it had 19 rooms, 29 beds and six baths.” Cut “The press counted” unless citing that report. Replace “carry about 0.3 m of doubt” with “The heights may be out by about 30 cm.”|
|School|F30, F62. Keep “make a room out of the shade”. It tells the reader where to stand. Identify the competing accounts as in 13. For the drawings give Tav. 1, 2 and 6 as in `school.py`.|
|Town hall|F36 and `data/italian-buildings/survey.md` supersede the old estimate of the lost wing. “The drawings give the tower as 13 metres. Our survey puts it nearer 12½. A postcard shows CASA LITTORIA across the seaward wing.” Give the west face and rooms as inference, the length as measured from the aerial view.|
|Church|F28, F43 and Raspollini pp. 38–40. “A period photograph suggests the tower rose about 45 cm higher than drawn.” Name the photograph as in `church.py` and date the six-bell view or drop the count. “Render” here means plaster. “We have left out the later plaster and entrance block.”|
|Customs|F14, Martinoli and Perotti p. 253. Replace “this was the first” with “The customs house and the Casa del Balilla opened in November 1933.” The unfolded drawing is an excellent explanation of the uncertain angle. State beside the view “The drawing shows shutters. The photograph shows brick panels.” See 14.|
|Sailors’ barracks|F45, F72, Gazette D 433 (2023), `barracks.py`. Cut “Nothing here is Rationalist.” Try “Two stone balls flank the door. Look up at the pointed hoods over the windows.” Replace “as the drawing does” with “The drawing gives the extra storey. We repeated the windows of the floor below.” Check the alt text “under one sill” against the frame.|
|Hospital|F72, F73, F84. “It was damaged” seems to describe the glazed storey. “After the bombing, the staff treated the wounded in a tunnel beside the hospital.” Give the base plan (Martinoli and Perotti, PDF p. 257) alongside the west view. Label interior colours as later evidence.|
|Regina|F18–19. Credit the local account for the regiment and bronze identification. “Three bays of dark stone share a single lintel.” Cut “gathers itself”. “The plan adds two wings round a football pitch. We have left them out.” This avoids a claim that they were never built.|
|Gonia|See `data/atlas/townnames.md`, diocesan history and Ministry of Culture. “The ice works had one storey. By the time the Isidoreio home moved in, in October 1978, it had three.” The move dates the conversion only approximately. Add the Ministry for the 1939 warehouse and Dellas fig. 10 for Mattantou.|
|Villas|F16–17. “Each villa housed two families, each with its own front door.” Cite the contract clause for the list of forbidden finishes or keep only what the INCIS sheets show. Identify the fence pattern shown in the sheets separately from the planting imagined in the model.|
|Flats|F16 and `palazzine.py` opening notes. Keep the stair becoming the balcony. “For types 1 and 1.1 we borrowed heights and rooms from type 1.3. Photographs give the paired front window and the round windows by the stair. We based 3.1 on type 3.” Cite Spanos (2021) and Elfallah (2025), fig. 25.|
|Workers|See 15 and Dellas pp. 895–96. “Work began in 1939. Solid parapets replace the tubular rails of the officers’ housing.” Cite the cost decision directly or leave the motive out.|
|Querini|F20–21. Keep the trade sequence as a walk, attributed to the witness. “Kafentzis remembers a wine shop first, then a cobbler and a greengrocer.” Link the project survey for the metre estimate. Distinguish the recorded signs from invented lettering. Prefer “seafront” throughout.|
|Balilla|F14–15, `survey.md` and `unbuilt.py`. Replace the outdated bank-plot guess. “The perspective gives the three arches. An aerial view gives the rear loggia and a hall about 17 metres long.” Keep the porch depth, rooms and colours uncertain. Supply a reference for the 1939 alteration or omit the year.|
|Club|F60–61, `data/atlas/drawings.md` X4. “We place the club near the round landing. Its exact position is uncertain.” Keep the two accounts of the hall. Mark its five doors as a proposal on the picture itself.|
|Ginnasio|F58 and Martinoli and Perotti pp. 256–57. “The 1938 design put three classrooms in a row. The pupils had their lessons above the market.” Keep “Site unknown” beside the wide view. A convincing horizon can turn an invented plot into apparent evidence.|
|Airmen|F06, F14, F59. “In 1923, a decade before Portolago’s first buildings opened, two schemes were drawn for the airmen at Lepida. Both are attributed to Florestano Di Fausto.” Avoid turning attribution into certainty in the next sentence.|

### 20 · Try the same opening twice, first from above and then from below — editorial proposal

Open [the opening study](ideas/opening.html), then follow “Step inside the market” to [the entry study](ideas/market.html). Both use earlier public reconstructions already in the repository as stand-ins, without copying media. Serve from the repository root so the relative paths work. Both passed the same five Chromium widths with the whole picture visible and no horizontal overflow.

Move from the roof to the court on the reader’s first click. The palms and the clock orient the eye as the point of view reverses. The roof’s three-metre projection is the difference between the two radii in F25. The next spread uses the two households and four households of F16 to explain the street plan. This is the rhythm to aim for across the collection. Give each pair of plates a question that the second can answer. When the film is ready, offer Play beside the first plate and reserve the screen for the film once it starts.

### 50 · Compare crowns at the scale of a street — high on dimensions, provisional on age and finish

[Two shores](ideas/grove.html) is an alternative to another full-width illustration in `#lake`. Display the two forms at one scale. The stems and spray positions are projected from the seed-one meshes. The pen marks are schematic. Both, Base and Town isolate the silhouettes by keyboard or touch. Tested in Chromium at all six widths.

**Reply to the planting note at `ec12ec5`.** I agree with the distinction between shores. F91 dates acquisition, F03 gives a purpose and F94 dates a plan. None dates planting. A row drawn on a plan is an intention. The aerial shows open streets with small crowns and several large palms. The hotel photograph is good evidence of a full crown by then, poor evidence for its age at transplant. San Francesco in 1939 has a thin sapling to the right of the tower. Keep the façade open. The much larger crowns in the repair view belong to 1950. Do not give a newly opened church eleven extra seasons of growth.

Prefer the **older form for drainage planting**. Start at the naval base. Test a small group of earlier survivors on the marsh behind the town as a hypothesis (40), allowing gaps where building work intervened. Reserve the younger form for streets and replacement planting. In `town.py` the existing 0.45–0.80 avenue multiplier would reduce this 6.42 m street specimen to 2.89–5.14 m. Choose the target height first and divide by the returned object's `tall` value when instancing. Do not scale every age down twice.

**Entries** in `pipeline/vision/bakeoff/codex/`. Blender 4.5.18 LTS, one CPU view at a time, two threads, 640 × 360, 16 samples. All meshes unlinked, valid, within budget. Times below are for construction alone in a separate check. The preview used the stage lenses, sun positions and development, with plain surroundings and a synthetic sky because the Poly Haven files were inaccessible. I moved the camera back for the additional tall specimen. No colour match, blind verdict or production approval is implied.

|Entry|Faces|Build|What to judge next|
|---|---:|---:|---|
|`stone.py`|966,196|3.30 s|7.20 × 0.40 × 5.40 m. Look at the left return and at the change in porosity across a vertical joint. At long range a few pale blocks still stand out. Compare their contrast with the 1939 façade before reducing it.|
|`cement.py`|284,732|0.66 s|18 m wide, road level zero, kerb and walk at 140 mm. Check the long grazing view. If the recesses still read as ruled lines, pack parts of the cuts with pale fines. Do not add loose rocks.|
|`gum.py`|222,704|0.83 s|Seed 1, 6.42 m. Check the lower right fork against sky and the repetition of bent tips. Seed 17 gave a different mesh, and repeating seed 1 returned identical coordinates.|
|`gum.py` with `older=True`|259,286|0.80 s|Seed 1, 13.50 m. Judge the silhouette against an avenue, especially the visible sky above the first fork. A single crown against sky is a weak test of shade on a road.|

The standard tree is the contest entry. The older form is an option in the same file. Both use the existing Red gum object prefix and the wind pass names for limbs and leaves. I checked the other folder after submitting. At this revision only `gum_old.py`, the existing baseline, is there. Its separate random streams for growth and leaf detail are worth keeping when revising a planted street. Its offset from twig to petiole risks a visible gap in close-up. There is no rival result to score yet.

**Next build I would take** is a short stretch of the naval avenue, including the gaps between trees and the junction of trunk, soil and pavement. Judge once at eye level and once from the water. It would test whether the tree ages survive the change of scale.

## Third pass at `ec12ec5`

The builder added a planting estimate, 16 register entries and 35 illustrated items. No numbered answers. No finished batches mounted. In Chromium the story fits horizontally at 390, 768, 1280, 1440, 1920 and 2560 px. On the phone the film section began 32,043 px down after visiting each chapter. At 2560 px the total height fell from 96,560 to 59,194 px as the missing media resolved. Keep a short link to the film and map at chapter ends. At 390 all 169 internal links resolved again. I tried the 50 external addresses as 19 distinct resources with fragments removed. The proxy rejected every connection before it reached the host.

## Second pass at `6565aa8`

Chromium revisited the story and all eight sections at 390, 768, 1280, 1440, 1920 and 2560 px. No horizontal overflow on the story. At 390 all 19 entries, their two neighbours and 169 internal link instances resolved (112 entry links, 57 element links). The same 31 external addresses remain unverified. The four date buttons could select 1948 with temporary stand-ins. No inference about the quality of the actual plates follows from that test.

## First pass at `13383e9`

Chromium 156, local HTTP, with and without a simulated WordPress parent. The title and map fit at all five sizes. No pin circles overlapped. The missing-media view was tested separately from the stand-ins.

| Viewport | Page height | Buildings start | History start |
|---|---:|---:|---:|
|390 × 844|16,561|3,556|11,165|
|768 × 1024|12,745|2,994|8,840|
|1280 × 800|10,923|2,839|7,280|
|1920 × 1080|14,051|3,825|9,992|
|2560 × 1440|14,171|3,945|10,112|

Opened all 19 entries at 390 px and checked both neighbours of each, including wraparound. All 140 internal link instances resolved to an entry (93) or an element (47). This includes repeated navigation. External links comprise 31 distinct addresses, 14 resources once fragments are removed. The network proxy refused all 14 before reaching the hosts. Their availability, PDF page targets and the archive’s appendix anchor remain unverified. A proxy refusal is no reason to remove a citation.
