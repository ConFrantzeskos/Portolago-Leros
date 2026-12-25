# Portolago · Independent review

Reviewed through `13383e9`. No builder replies yet. Numbers stay with issues when their priority changes. All paths are relative to the repository. **Hold publication.**

**Picture register.** No finished batch or render log is mounted here. The page check found 0 of 498 expected files (229 views in two sizes, 20 films and 20 posters). This is an inventory of the checkout, not a verdict on the render farm. No frames graded, no best or worst selected. Neither the earlier market study nor test media count towards the batch. Picture quality, motion, sound and the final grade remain open.

## Fix before release

### 01 · Two films can run on top of one another — high, reproduced

`film/site/site.js`, `buildCover`. With a playable silent test clip, press Play, Shift+Tab, Enter. The covered Play link still works. Chromium showed two playing videos at 0.42 s and 0.20 s. Shift+Tab twice from the first player and press Enter to reach Making while the hidden film runs. Use one native modal dialog, return early if open, and pause and remove the video on close or navigation. Return focus to Play. Repeat both sequences and assert at most one playing video and none after leaving.

### 02 · Seventeen dead stops between the keyboard and the buildings — high, reproduced

`film/site/index.html` skip link and `site.js` → `buildMap`. Tab, Enter on “Skip to the buildings” goes to the introduction. Tab again lands on an unnamed market outline. Enter does nothing. There are 17 such SVG paths before the working list. Point the skip link at the already focusable `#buildings`. Give those paths `tabindex="-1"`, retain their pointer actions and use the named list for keyboard access. Tab from the skip destination should reach the first card.

### 03 · The first available picture can disappear twice — high, reproduced

`site.js` → `buildCards`, `fillReel`, `fillStills`. Serve only the two sizes of `market-oculus` (fourth in the list), no walk or poster. The card says “Pictures coming soon”. The entry shows the picture but has zero enlarge controls and no rendering disclosure. Even a first-choice, large-only `cinema-front.jpg` loses its card. The first three thumbnails are the only candidates. Use the first available size of the first available view in a file manifest. Make the lead open `view(stills, 0)` when used as a still, and keep its caption and reconstruction credit with it.

### 04 · The picture is cropped before it can be read — high for geometry, judgement for composition

`style.css` → `.cover-picture`, `.reel .frame`. At 390 × 844 the full-bleed cover can show only 26% of the width of a 16:9 poster. A clock and its shadow can be on opposite sides of the crop. In a 1920 × 720 frame the entry holds a 1700 × 956 plate in 1700 × 662, cutting away about 31% of its height. Give the cover its own portrait composition or move its type off the image. Keep entry plates whole with automatic height or `object-fit:contain`. Check cornices and pavement together before signing off.

## Reading and navigation

### 05 · The essay begins after the catalogue — high for measurements, editorial judgement

`index.html` → cover, introduction, map, history. At 390 × 844, “Portolago” appears three times above the fold. The first card section starts at y=3,556 and history at 11,165. After a map, nineteen names and another nineteen cards, the reader finally learns how land changed hands. Lead with the market roof seen from above, turn the page to look up through it and ask who the town was for. Set Lago’s promise against the land decrees and the two housing streets. Keep the map as an index. While films are missing, give one availability note and one route into the work. Remove the nineteen red apologies.

### 06 · “All buildings” takes the reader back to the map — high, reproduced

`site.js` → `route`. Open the market from the legend and click “All buildings”. The address says `#buildings`, focus is on the legend and the heading is still 1,941 px below the frame top on the phone, 874 px on the laptop. Restore `left.y` only on history return. On an explicit link, scroll to and focus the named section. Label the fourth section “Lost and unbuilt” throughout. Two of the entries under “Never built” once stood here.

### 07 · The frame steals the address and the bottom of the cover — high in simulation, live host unverified

`film/site/README.md` WordPress instructions. A same-origin test parent with a 96 px header and a 100svh iframe put the film link at y=836–910 on a screen ending at 844. Changing to `#market` leaves the parent address pointing at the cover. Size the iframe to the space below the actual header, give it a descriptive title and provide a “Copy building link” action for the direct entry URL. Verify parent reload, Back and fullscreen on staging. The archive’s second link alone opens a different site document inside the reader. Use `target="_top"` consistently for leaving the study.

### 08 · Forty-three probes to open one entry — high, reproduced

`site.js` → `stillsOf`, `picture`. A cold direct visit to `#villas` with stand-in images made 43 media HEAD requests and three media GETs. The lead waits for both sizes of all 19 views, then for walk checks. Have `pack.py` emit an availability and width manifest. Read that inline, issue the lead GET first and leave the rest lazy. A hard-coded 2560w descriptor also misstates a 1920-wide file. Use actual pixel widths. Local counts measure requests only. No live download or playback time claimed.

### 09 · The type gives the least space to the evidence — medium

`style.css` → `.entry-head`, `.facts`, `.entry-body`, `.m-scale`. Keep the Baskervville titles and the quiet italic. The 390 px market page gives the first screen to title, map and catalogue details. The first sentence begins at y=865. At 1920 the masthead takes 498 px before a single picture. Start with a shorter heading, a whole plate and a line that points at something in it. Put the record below. At 768 the map scale renders at about 10 px (13 × 688/900). Set labels in screen units. Keep the numbered list, which also gives small targets a usable alternative.

## Test record

Chromium 156, local HTTP, with and without a simulated WordPress parent. The title and map fit at all five sizes. No pin circles overlapped. The missing-media view was tested separately from the stand-ins.

| Viewport | Page height | Buildings start | History start |
|---|---:|---:|---:|
|390 × 844|16,561|3,556|11,165|
|768 × 1024|12,745|2,994|8,840|
|1280 × 800|10,923|2,839|7,280|
|1920 × 1080|14,051|3,825|9,992|
|2560 × 1440|14,171|3,945|10,112|

Opened all 19 entries at 390 px and checked both neighbours of each, including wraparound. All 140 internal link instances resolved to an entry (93) or an element (47). This includes repeated navigation. External links comprise 31 distinct addresses, 14 resources once fragments are removed. The network proxy refused all 14 before reaching the hosts. Their availability, PDF page targets and the archive’s appendix anchor remain unverified. A proxy refusal is no reason to remove a citation.
