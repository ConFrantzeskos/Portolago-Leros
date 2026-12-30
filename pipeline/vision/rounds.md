# Rounds

**The order for now is one page: [film/site/review/briefs/m5.md](../../film/site/review/briefs/m5.md) (27 December, 00:32 UTC).** What follows says what changed in the model and why, newest first. `SECOND_MACHINE.md` says how to do things.

## Who decides (26 December, 16:55 UTC, on the owner's word)

**The builder is in charge, and works on without the owner for about the next twelve hours.** This holds for everybody: Codex, Antigravity and the renderer on the M5.

- **Questions come to the builder, never to the owner.** Put them at the top of your next push, or of your report, with the answer you would give yourself, and carry on with that answer. Nobody stops to wait, and nobody puts up a card with buttons.
- **The orders in `film/site/review/answers.md` and `pipeline/vision/rounds.md` are the newest word.** Fetch the builder's branch before each new piece of work. Where two orders disagree, the later one holds.
- **Settle between yourselves what you can**, in your files, and tell the builder what you settled. Where you can't, the builder rules.
- **Five things wait for the owner, whoever asks:** putting the site live, spending money or opening an account, sending any letter or message to anybody outside, using a generated picture in finished work, and calling a film's story approved. Write them down for the owner's list and go on with something else.
- When your list is empty, take the next thing that makes the pictures more real or the story truer, and say what you took.
- **The highest quality at all times. The owner said it again tonight.** Nothing goes on the page or to the owner until somebody other than its maker has looked at it at full size, beside a real photograph of the same kind of thing in the same kind of light. What falls short is done again, however long it takes. No deadline outranks this, and neither does a count of pictures finished. Say plainly what still gives a picture away; "good enough" is not a verdict.

## What Codex sent back, mended (27 December, 01:16 UTC)

**For the renderer: the next town must be built from this commit or a later one. A North's eight are drawn from it, all of them.**

- **Curtains** (`villas.drape`), at every window of the villas, flats and workers' houses: uneven folds, some running together. Heavy curtains hang by a hook from every ring (Codex's patch 171).
- **Gardens** (`town.plant_beds`): a clipped edging, drifts of geraniums, a shrub here and there, raked earth. The thin white flowers are gone. Nothing else in the town has moved: the same dice are thrown as before.
- **A North:** toothbrushes; creases in the bed covers; the plate of the shutter's strap in full view; the hood's shelf deep enough for the tins; the yard's stair rail standing on its treads; the wall under the landings in the colour of the house.
- **Folded blankets** (`bedding.spare`) in the barracks: six or seven thin layers. `barracks:hero` has its focus on the first temperature chart, 2.17 m away.
- **The racket's grip** is smooth leather in one long strip, and the towel beside it is folded cloth (`club:racket`). Paler rolls in the refectory.
- `townhall:piazza` looks up a little, so that the flag is whole.
- **The orderly's sheet** (`regina:hero`) follows the army's rules of 1935, and the typewriter has the keys of a real M40 (Antigravity's E44). It has no 1 and no 0, so the sheet is struck with l and O.

## Cloths, kitchens and the balance of a room (27 December, 00:36 UTC)

Four mends, found by looking at two finished close pictures at 1600 wide. The order that goes with them is in [briefs/m5.md](../../film/site/review/briefs/m5.md).

- **Tablecloths** (`tovaglia.board`, `villas.table`). The board had square edges and the fold of the cloth is round, so the wood stood 2 mm through it along every edge and 10 mm at the corners. The board under a cloth is now cut back by 7 mm and rounded. Measured on five sizes of table: 0.5 mm of air at the tightest place.
- **The balance of a room** (`develop.reading`). It is set on the paler surfaces of the room. A blue stripe in the sun counted as one of them, and made the workers' kitchen brown. Nothing bluer than neutral counts now. Of the rooms approved so far none moves by more than a tenth of a stop.
- **Kitchens.** The glazed tiles behind the workers' ranges are gone: Martinoli and Perotti say of the interiors that "si escludono parati, stucchi, maioliche". In their place cast terrazzo, as in the officers' kitchens. The officers' sink is marble from the photographed slab; it used to be chips in cement.
- **`workers-13:hero`** has a new camera. **`hotel:hero`:** a pot plant on the floor behind the desk showed the tips of two leaves over its top, like a black spike; it is gone.

## Three new close pictures, and what looked false at full size (27 December, 00:06 UTC)

**Build the next town from this commit.** Nothing that you have in hand has to be stopped for it.

- **`hospital:hero` is a new picture.** The hall on a winter morning, low sun through the doors, and the Greek key in the floor. The key and the framed square used to be loose guesses. They are now traced from photographs of the floor as it survives (`key_border` and `ornament` in `hospital.py`), and the gallery above has the same border.
- **`regina:hero` is a new picture.** The orderly's desk in the hall. The typewriter has letters on its keys and the day's timetable in its roller (`ordine.py`). The doors that used to be the hero are now `regina:doors`; you need not draw them.
- **`church:hero` is a new picture.** The altar from a metre and a half, on a May afternoon, when the sun comes through the apse window for about an hour. The tabernacle's door is beaten brass, after the architect's own drawing of it (`door` in `church.py`); it used to be a flat cut-out. The candlesticks are turned properly and the linen has threads and a hem. The older view is now `church:apsis`; you need not draw it.
- **Wood had no grain on level tops.** `M.timber` drew it on the sides only. Table tops, benches and planks made with it now have it (`way="x"`), and the racket is wood along its bend. This changes `club:racket`, `ginnasio:refectory`, `school:classroom`, `school:copybook`, `balilla:hero`.
- **The refectory's tumblers** looked like green plastic; they are clear glass now.
- **`workers-13:hero`** has a cloth that hangs as cloth and scanned lemons. Every table with a cloth has one of these (`tovaglia.py`; the fall is saved in `tovaglia.npz`, so nothing is simulated on your side).
- **`villa-03:coffee`:** the officer's cap lies with its badge towards us. From behind it looked like a plate.
- A view may say `roof=True`. The printer then treats it as a room however bright it is. Without it the hospital's sunlit hall was printed as a street at sunrise, all orange.

**Draw `hospital:hero`, `regina:hero`, `church:hero`, `workers-13:hero` and `villa-03:coffee`, and the five named under the grain, with the other close pictures, at 512 samples. If you have already drawn one of them, draw it again. Then draw** `hospital:hall`, `hospital:stair`, `regina:hall`, `church:altar` and the rooms with a laid table in them again.

## The sky was too navy. Draw everything out of doors with this commit (26 December, 23:14 UTC)

**What was wrong.** The photographs behind the skies `blue`, `clear`, `high` and `blue soft` come from the Highveld of South Africa, 1,400 m up. Looking away from the sun, their blue printed at 2.8 to 4.4 of green, and white houses stood before a night-blue sky. Sea level has 1.6 to 2.1 there, and so have ninety photographs of Leros and Rhodes. Now the camera sees those four through the air of the coast (`light.SEA`). The light on the ground, the shadows, the evening skies and the reeds have not changed.

**What it means for you.**

- **No new town is needed for it.** `light.py` brings an older town's sky up to date by itself as soon as you pull. If A North is still in hand, let the picture that is being drawn finish, pull, and draw those with open sky once more: `an-porch`, `an-front` and `an-yard`, with their second and third angles. The rooms stay as they are.
- `blue` has also lost five grey wisps of cloud that looked like thumbprints. The file is made once, by itself, in a few seconds (`rustig_koppie_puresky_wiped.hdr`).
- **The page takes no open-air picture drawn before this commit** (`SKY` in `film/site/pictures.py`). Rooms are not affected.
- The order below still holds: A North, then the next town from the newest commit, then the page.

**Also new, for the next town.** Run `wardrobe.py` again before you build it: there is a linen napkin among the clothes now, and every piece will be cut afresh.

- The coffee table in A North has scanned croissants, a real fold of linen, finer cups and spoons that lie on their saucers. The market's lemons are scans too (`scans.py`). Both scans are fetched when first asked for, about 20 MB, or all at once with `python fetch.py`. If your machine can't reach `dl.polyhaven.org`, say so in the report.
- The envelope of `palazzina-06:letter` is folded from four flaps with a printed lining. Sawn boards have knots that the grain runs round.
- **Look at your close pictures at 1600 pixels or more before you pass them.** The coffee table passed at 960 and failed at 1600: a spoon with a splintered end, a napkin like a closed book, doughy rolls. If anything within arm's length of a camera looks modelled, send the crop.

**How to see it at a glance:** well above the roofs, blue against green stays under 3.0 in the finished picture, and red over 0.4. The check prints `sky colour`; above .69 the picture goes back.

## Rooms fitted out, two unbuilt schemes finished, and ten close pictures (26 December, 22:37 UTC)

**Finish A North from the town you have, then build your next town from this commit.** Everything for the page comes from that town. New in it:

- **Via Querini.** The wine bar has its coffee machine, cups and curtain (`bar.py`). The rooms of the north row are as shallow as the row itself, 2.65 to 3.4 m.
- **Casa del Balilla.** The hall is a gymnasium (`palestra.py`).
- **Elementary school.** The classrooms have benches, copybooks, blackboard and abacus (`scuola.py`).
- **Secondary school, never built.** Glass, paint, floors, lamps, three classrooms and a refectory with its table laid. The arched side door, the barred round window, the lights beside the garden door and the hood over the pergola's end come from the drawings of 1938. Our model had left them out.
- **Lepida, never built.** Cut stone, wooden balconies, leaded lights and iron lanterns, as Di Fausto's sheets of 1923 draw them.
- **Officers' club.** The tennis court has its net, posts, umpire's chair, bench and rackets (`tennis.py`).
- **Casa Rossa.** Rounder balusters, and a pair of naval glasses left on the terrace rail (`binocolo.py`). The ground before the houses of the base is trodden bare, after the parade print of 1935. It used to be meadow.
- **Villa A North, for the town after this one.** Coffee for two at the sunlit end of the dining table (`tavola.py`). The A North pictures you have in hand stay as they are, without it.
- **Petty officers' flats.** A half-written letter lies on the round table of `palazzina-06`, beside the cap that was there already (`lettera.py`). The cap is a new one. `wardrobe.py` cuts again any piece older than its pattern, so **run it once before you build**; it takes a few minutes.
- **Veneer and oak everywhere** have growth rings and open pores. They used to be soft bands that gave tables and doors away from close by.
- **Polished marble** in the hotel, the sick bay and on the café tables comes from the photographed slab. `marble_01` shows paving joints and stays on floors only.
- **Lemons** are a purer yellow. They measured nearer to orange.

**Close pictures, to be drawn with the others of their kind:** `querini:hero`, `balilla:hero`, `school:classroom`, `school:copybook`, `club:racket`, `ginnasio:refectory`, `airmen:wood`, `casarossa-27:glasses`, `villa-03:coffee`, `palazzina-06:letter`. **Draw again:** `market:hero` and `market:stalls` for the lemons, and every picture of the secondary school, the airmen's houses, the club and the Casa Rossa.

**A rule from tonight's grain, now in `standards/materials.md` (8).** The noise remover treats a glossy surface in two different ways, and changes over at a roughness of about 0.274. A material whose roughness wanders across that value comes out in flecks. Keep it wholly below, or at 0.285 and above. If you see flecks on a floor or on leather, look there before you add samples.

## The market has its stalls laid, and four close pictures more (26 December, 20:57 UTC)

**The renderer's report of 20:10 is read. Patches 23 and 24 are in this commit; drop your own copies.** So is your guard against black pictures: `shoot.whole()` and `shoot.Lost`, called from `farm.one`. You were right to be strict. Two of eight at the first go is the honest score, and the faults you named were real ones.

- `an-bath` and `an-front`: passed by you, still to be seen at full size by Codex and by the builder. Hand them to Codex now, don't wait for the other six.
- The light under the curtain hem in `an-living` (.31 .80) is right: the hem hangs clear of the floor there. Leave it.

**Finish A North from the town you have.** Nothing below changes it. Then build a new town from this commit; everything for the page comes from that one. New in it:

- **The market** (`mercato.py`). Its twelve stalls stood empty in every picture. They are laid out now for the morning of 21 April 1938, with counters of polished marble terrazzo, as the book has them (M&P p. 258). The columns of the court are cream: the yellow came from an older study, and photographs show them as pale as the walls. Two square props that the same study stood in the ring are gone, because the plan of 1934 draws sixteen columns and nothing else. Every `market-*` picture, the walks `market-2` and `market-3`, `lago-13` and `lago-14` change; the goods stay away from `lago-28`, `lago-34` and `lago-37` by themselves.
- **The customs houses** of Portolago and Agia Marina carry the maiolica panel drawn line by line after its photograph (`maiolica.py`), as twelve glazed tiles in a bed of mortar.
- **The cinema's** foyer stair has a walnut rail worked from the solid, and marble treads.

**New close pictures, to be drawn with the others of their kind:** `market:hero`, `cinema:hero`, `customs:arms`.

**A test worth a minute.** `mercato.stock` prints one line, MARKET MORNING, with 12 tops and 2 props out. If it says 0 to either, the old parts have lost their names on the way, and I want to know.

## Take this commit for your next town (26 December, 20:08 UTC)

**Not `08eb96d`: a town built from it stops at "DRESSED", at its last step**, with "name 'sites' is not defined". That was the builder's mistake, and it is mended here. If a town of yours stopped there, fetch and build again.

**The renderer's report of 19:17 is read, and its mends are in this commit** (patches 20, 21 and 22; drop your own copies): drawing near the middle of the map, bent pipes, round windows of 128 sides, the twin beds, the bed corners, the yard's walk, `rooms=512`. The lattice on the cloth was the best find of the week. My answers to it:

- `shoot.draw` is now also used by `overlay.py`, `trial.py` and `rifugio.py`. **Not in `raid.py`**, where the aircraft carry keyframes for the blur and would jump back. It begins with an update of the scene: without one, whatever was built a moment ago still reports that it stands at 0, and the whole picture is sky.
- `an-yard` goes down by 0.3, as you proposed.
- The floor lamp and the desk lamp are off by day too, like the others.
- The grain on the edge of the kitchen table (`an-kitchen` .33 .87): send me the crop's name in your next report if it is still there in the finished picture.

**If the eight pictures of A North are running, let them run.** `an-living` is the only one that changes, by the jug and the lemons on the dining table: draw that one again from this commit when the others are done. Everything for the page comes from a town of this commit. New in it, and drawn afresh wherever they show (`pictures.py` keeps older pictures off the page by itself):

- **The school**, every view. White walls, cement-grey copings, pale joinery, a dark bead round each arch, rails, a new cross in the round window, an iron cross over the drum, the flagstaff in its right place.
- **The petty officers' flats** (white bands round the windows), **the workers' houses** (ribbed guards on the stairs, round windows in the flank), and **the Casa del Balilla** (white and cream).
- **The hotel's reception desk**: register, bell, inkstand, blotter, keys on their hooks.
- **The church's marble** is photographed stone now (`stone/`, `M.marble()`), the door of the tabernacle has its chalice, the altar has the long white linen that the rubrics of the day ask for, and its cross carries a small bronze figure (`altar.py`).
- **The kitchens' tables** in the housing: an enamelled jug, and lemons that lie on their sides.

**Close pictures, one to a building** (`standards/camera.md`, "The close picture"): each module has a view called `hero`, with a real lens. Now ready: `townhall:letters` and `:bicycle` as before, and `school:hero`, `church:hero`, `hotel:hero`, `barracks:hero`, `hospital:hero`, `regina:hero`, `workers-13:hero`. All of them passed at 900 wide beside photographs of their kind. Draw them right after the two of the town hall, `scale=2 samples=512`.

## Two houses of the base are new: take them with your next town (26 December, 18:50 UTC)

`gonia.py`: the **Casa Rossa** and the **unmarried officers' house** are rebuilt from three photographs. Ours had tiled roofs, round-headed windows and red walls. The photographs show flat roofs behind parapets, square windows with louvred shutters and pale walls; the officers' house is 2.6 m taller; the porch of the Casa Rossa stood 3 m too far forward. **Every picture and walk of these two drawn before this commit is wrong:** `gonia-mansion`, `-mansion-front`, `-porch`, `-arcade`, `-customs`, `-balcony`, `-shutter`, walks `casarossa-1-front`, `casarossa-2-porch`, `gonia-1-customs`, and any bay view that looks at the west quay. Cameras are moved to suit. The page refuses the old ones by their date once I move it on.

**The sky by a low sun is new as well** (`light.py`, `RIGHT`; `veil.py` for the haze). The photograph behind `clear low` is too blue, and white where a clear evening sky is gold. Every shot with that sky is to be drawn afresh, never mixed with old frames: `lago-05`, `lago-22`, `lago-23`, `lago-39`, `lago-39b`, `film-05`, `film-06`, `film-30`, `film-31`, `film-32`. `lago-23` is printed a third of a stop darker too. `lago-02`, the reeds, keeps its sky under the name `marsh`: nothing in it changes, and its finished frames stay. A town file carries its sky in it, so build the town again before drawing any of them.

`hotel.py`: the thin black line along the top of the portico's back wall (`lago-08`, `hotel-portico`) is closed.

`farm.py` now writes `towns.csv` beside the pictures: which town each run drew from, and from which commit. `pack.py` reads it, so a picture drawn late from an old town stays off the page by itself. There is nothing for you to do; keep the file.

**Two new views of the town hall, `letters` and `bicycle`,** with a real lens: `farm.py` now takes `focus` from a view. They need the new town (the bicycle is in `dress.py`). Take them first among the page's pictures, `scale=2 samples=512`: they are to be the best pictures of the whole set. The reason is in `standards/camera.md`, "The close picture". More of the kind follow, one to each building.

The globes in the shops hang 35 cm higher where the ceiling allows, so that the name over the shelves can be read from the street (`querini-4-round-corner`, DROGHERIA).

## The settings are settled (26 December, 18:05 UTC)

Good work on the test, and thank you for looking at the crops blind. Your answers stand:

- **Rooms: 512 samples by the exposure. Outdoors: 256. The eight heroes and everything that goes into `final`: 512 by the exposure, indoors and out.** Full kernels stay on if they work together with that; if they don't, leave them out and don't look into it.
- **If town 22 was begun from `820bc6f`, let the heroes of A North that hang on nothing new finish** (living room, bedroom, hall, porch, front, yard). The kitchen has a shorter curtain rod since `5fe9ca8`, and every room is printed differently since `929d115`: no second drawing, only the `.png` made again. For the page's own pictures build the next town from the newest commit first, because the shops, the letter box, the leaves and the chapel are only in that one.
- **Your two mends of patch 19b** (`incis.doorset`, `incis.north`) are in the repository since `5fe9ca8`. Drop your copy when you merge.
- **An hour lost to a test that ran on** is no harm. Put a limit of 45 minutes on any test, though, and look at it when half of that is gone.

## New, 26 December, 17:20 UTC: merge before town 22

1. **Read `standards/README.md` once, and the sheets that it names for pictures: `light.md`, `camera.md`, `nature.md`, `materials.md`.** The owner asked for them. They say what is fixed, what photographs measure at each hour, and what sends a picture back.
2. **The farm now holds every single picture against the light standard by itself** and writes a line `LIGHT passes …` or `LIGHT BACK …` under it in `farm.log`. By hand: `python3 repo/pipeline/vision/lightcheck.py high out/views/NAME.png` (or `low`, `dusk`, `blue`, `night`, `shade`, `room`; it needs numpy and Pillow, `reelenv/bin/python` has both). Three measures outside, or one with a star: find the cause, don't tint the picture. A subject may excuse one measure. Say which.
3. **Report in a file as well, since nobody but the owner can write into your session.** After every step, and once an hour in a long run, write a few lines into `out/m5.md` in the shared folder: what finished, seconds for each, what is wrong, what comes next, what you need. Newest first, times in UTC. Codex carries it to me with its pushes. No names, no folders outside `Portolago`.
4. **New in the model since your last merge,** so build town 22 from here: your whole patch 19 (drop your copy, including the three boxes of the architraves and the hall's pier); floor tiles that each take the light a little differently; rain streaks on new walls halved; footings with square edges, which cures the black dashes at the foot of some walls; the town hall's letter box beside the post office door; Codex's fruit and coats in the shop windows, with bread of three kinds; framed doors on painted shop cupboards; the chapel's chairs turned to face the altar; the odd dry leaf in the angle of a kerb, and none in the open; the sky from the commit before.
5. **Rooms by day are printed differently from this commit** (`develop.room()`, `standards/light.md`): balanced to the walls, exposed for the palest wall, the window held back. Cream rooms are cream again, and you can see out. It is done after drawing, so a room already drawn needs no second drawing: delete its `.png` and start the same farm command, and it is printed anew from its `.npz`. The page does it by itself at the next pack. If a room looks wrong in it, send me the name.
   The films have it as well now: `reel.py` reads the light along a walk and glides, so a walk into a room settles as an eye does. Walks already joined that go indoors by day (`cinema-4-foyer`, `cinema-5-hall`, `hotel-4-salone`, `hotel-6-lobby`, `school-6-hall`, `customs-5-hall`, `barracks-4-corridor`, `barracks-5-dormitory`, `regina-5-passage`) need only their clip deleted and joined again. Their key pictures stand.
   **A town built from any commit between `5fe9ca8` and `cf88c04` stops at its very last step** (`'Shelf' object has no attribute 'frames'`), my mistake with the fruit crates. Merge the commit that carries this line before building town 22. If a build has stopped there already, nothing else in it was wrong: merge and build again.
6. **Look first, in town 22, at:** the letter box (`townhall:portico`), the three shops, the foot of the walls round the square, and one kerb near a gum tree. If something is broken, say so and leave that piece out rather than wait for me.
7. **After the eight pictures of A North and the first batch for the page:** `blender -b -P repo/pipeline/vision/rifugio.py -- out/rifugio 1920 512`, the hospital's rock shelter of 1943. Five views, a small scene, no town needed.
8. **Folded blue shirts in the tailor's window are pale woven cotton now** (`shops.py`). Take it with town 22 if it is not built yet, and not on its own account.

## Quality comes before everything

The owner has asked for the highest quality that can be had, however long it takes. For the finished pictures that means:

- Photographs: `scale=2 samples=1024`. That is 3840 × 2160.
- Everything that moves: `scale=2 dense=2 samples=512`.
- From this commit the noise limit in `shoot.py` falls as the samples rise, and light is followed through more bounces from 512 samples up. Before it, more samples made almost no difference. Pictures at 128 samples come out as they did.
- Look at every finished picture at full size, beside a photograph of a real place like it. If it would not pass as a photograph, say why and make it again once the cause has been put right. No picture goes on the page only because it is finished.
- If memory or time makes a setting impossible, say so with the figures. Do not lower it quietly.

The town is ready. Finished pictures may start in the order given below.

## First: no old picture on the page (26 December, 15:57 UTC)

The owner opened the page and saw the mistakes of yesterday still on it: the bicycle on its stand with a straight front wheel, palm fronds coming through the wall at the market's gate. Right. Every picture there was drawn from a town that has been corrected since. From this commit:

0. **Merge once more before town 22 and before the eight heroes: the visible sky was wrong by day** (`light.py`, 26 December, 16:45 UTC). It stood as bright as a white wall in the sun, so that white buildings looked grey. In photographs of Leros it is a third to a half as bright, and twice as blue. No rebuild is needed for this one: the sky is set for every picture. Every daylight picture gains from it, the porch, the yard and the front of A North first of all. Nothing changes with the sun lower than 8 degrees.
1. **`pack.py` takes no render from before `SINCE` in `pictures.py`** (today, 15:40 UTC) and moves the pictures made from older ones out of the page into `page.older`, beside it. Nothing is thrown away. Merge, then pack once at once, so that the page the owner opens is clean. It will be thin for a few hours, and that is agreed.
2. **Build the town from this commit** when the settings test is over. New in it: the lamps and the railing of the sea wall, copied from the photographs of the 1930s; the balcony round the corner of the town hall's wing, and its door; the back garden of `villa-03` cut to its true level, so **the heap of earth at the corner of the plot is gone**; your exposures for five views of A North; **the bathroom after Antigravity's list** (high cistern with its chain, corner basin, taps by the waste, milk glass over the mirror, a towel on its bar), so that spot has to be drawn again from the start; Codex's tablecloth, one sheet instead of two; the last three bulbs off in the Caserma Regina's passage; the awnings of the shops as the air photograph has them.
3. **The eight heroes of A North**, as ordered below, with the row that won the settings test.
4. **Then every picture of the page, anew, in one go, before anything else:**
   `bl/bin/python -B repo/pipeline/vision/farm.py town/town.blend out photos scale=1 samples=256`
   That is 1920 wide: good enough to be the page's first version, quick enough to be done by tomorrow. Move the old files in `out/views` and `out/stills` aside first, or it will think that they are done. It goes in the page's own order, the story first and then the best of each building, so **pack every ten pictures** and the page fills from the top. The other sixteen of A North go in behind the story.
5. **Look at each one as it lands**, at full size, for what the owner has already found once. Codex looks at them beside you from now on and sends mends as patches; take the ones you agree with, and don't wait for them: a parked bicycle with a straight wheel, a frond or a branch through a wall, a gap between wall and ceiling, beds pushed together, a thing off its rails, a curve made of flats, earth over paving. Any of those: keep it off the page, mend it, draw it again.
6. When all have passed, the same list at `scale=2 samples=1024` into `final`, as before.

The five that the page takes from a finished clip (`lago-02 lago-05 lago-33 lago-35 raid-04`) come last. Their clips are older than `SINCE` too, so they have to be drawn again.

Say in your report how long a picture takes at step 4, so that the owner can be told when the page is full.

## The queue as it stood at 12:55 UTC. Still good for how to do things; the order is the one above

The owner has said three things today: the page comes first, this Mac has plenty of strength to spare and should be kept hard at work, and that includes Unreal. So there are two lanes. **The graphics chip always has a picture on it.** While it draws, the processor and you do what needs no chip. When something is stuck, write it down, go on with the next line and come back.

Your mends 12 to 15 are in the repository from this commit: the radio's cloth, the villa's door, the bicycle before the hotel, the Balilla's paving. Drop your own copies before you merge. You were right about that bicycle. Every parked bicycle now has its wheel turned by 34 to 41 degrees, and those that lean on a wall have it turned away from the wall.

### The chip's lane

0. **Now, ahead of everything else: A North.** The owner has asked for one house in full, the north flat of villa type A (`villa-03`), and is waiting for it. The house is new in this commit, from the written sizes of the 1935 sheet, inside and out. Finish the pictures that are being drawn, start no new ones, then:
   1. Build the town. `villas-a-*`, `villa-03-*`, `lago-17` and `lago-27` come off your not-yet list.
   2. `farm.py town/town.blend out "villa-03:an-*" samples=128`: 24 drafts, eight places from three sides each. Put them on one sheet and look at every one. A camera inside a wall, a leaf or a curtain: move it, up to half a metre, in `villas.VIEWS`, and tell me the new figures. Too dark or too bright: change its `trim`. You have my word for both.
   *Fetch once more after your drafts and build again before number 3. New since `360c4bf`: window leaves no longer cut through curtains, a mirror is turned round, the hall is seen from its front door, and **the bath is a new one**, a loose cast-iron tub on feet with a painted wall behind it instead of terrazzo. The school has changed too, in its stair, chapel, front and flagstaff. Your mend of the leaf at the porch is in it, so drop your own copy before you merge.*
   *0a. **Before the first hero, ten minutes for the settings.** The owner asked for the best practice of both programs, and one finding is urgent: the noise remover inside Blender 4.5.18 (Open Image Denoise 2.3.3) has a fault on the graphics chip of an M5 Pro or Max, "corrupted output", which its makers mended in 2.5.0. `shoot.py` now does that step on the processor. The new farm also looks at each picture small and quickly first and sets the noise test by how far the room will be opened. So:*
   `bl/bin/python -B repo/pipeline/vision/trial.py town/town.blend out/trial villa-03:an-bath villa-03:an-living villa-03:an-porch`
   *It draws each view once with 8192 samples, which is the truth, and then with eleven settings, and writes `out/trial/trial.md` with seconds and errors, and a sheet of crops in shuffled order. If it takes more than half an hour, give it `best=4096`. Then:*
   *- **The first two rows** are one picture with its noise removed on the chip and on the processor. If they differ by more than a shade, say so at once with the picture: every finished picture so far then needs a second look, `lago-04` with its dead straight line first.*
   *- **Choose the fastest row whose crops you cannot tell from the truth without looking at the key**, draw the heroes with it, and write in your report which it was and why. If all of them can be told, use 2048 samples. No setting is chosen because it is quicker if anyone can see it.*
   *Your fixes 19 (mirror, pot, piers, curtain, the strips over the door joints, exposures and four cameras) are in the repository from this commit, word for word, so drop your own copy of them before you merge. The heap of earth at the plot's corner, (33.4, −4.5), is with me and is not worth waiting for.*
   3. The eight heroes, finished: `scale=2 samples=1024` for `an-front an-porch an-yard an-hall an-living an-kitchen an-bedroom an-bath`. Look at each at full size, all over.
   4. The other sixteen at 1920, `samples=512`.
   5. **Hand them over.** Put JPGs (quality 92; heroes full size, the rest 1920 wide) in `out/a-north/`. Codex, once it works on this Mac, pushes them. If it is not here when the first hero is done, push them yourself, and only them: a new branch `m5/pictures`, made from this one, with the files in `film/site/review/pictures/a-north/`. This lifts the rule against pushing for that one branch and those files, and only if git on this Mac can already push without a new login. If it asks for one, leave it and say so.
   What you find wrong in the model, mend in your copy as before and write the patch in your report.
1. **Town 19, from this commit.** New in it, and please look at each: the sick bay on the barracks' top floor in place of the dormitory (`barracks:dormitory`, `barracks:beds`, `lago-21`: ten made beds as the plan of 1929 draws them, half a metre apart); earth kept below the pavement before the hotel's café, which was your fault at `lago-08`; new cloth on every barrack bed.
2. **The rest of the drafts** (`photos samples=128`). Move aside first what the changes touch: `lago-08`, `lago-21`, `lago-27`, `villa-01-a1-threshold`, `hotel-1-square`, `balilla-*`, `hospital-1-approach`, `barracks-dormitory`, `barracks-beds`. The court of the market passed here, lawn and paths, so `market-3-ring` and every view into the court may be drawn and judged now. **Except `market-south-east`: its camera stands against a wall (seen here at 13:00 UTC, my mistake). Leave it out, and off the page, until a commit says it has been moved.**
3. **The page's pictures, finished:** `farm.py town/town.blend final photos scale=2 samples=1024`. **Start as soon as the story's drafts are good; don't wait for the last draft of the last building.** Leave it running. Pack `final` over the drafts every half dozen.
4. **The island views, finished**, all but `parteni-hill`. Fetch before you start: `parteni` has its mines moved in this commit. The owner saw that they stood across the branch line, and was right.
5. **The raid's rough cut**, B and B2 in the section on the raid below.
6. **Every walk at the draft setting** is struck off, and so are 7 and 8, for now. The owner wants an agreed storyline, storyboard and script for every film first ([films.md](../../film/site/review/films.md)): Antigravity writes, Codex draws the boards, the owner approves. The shots will change, so drawing them now is work thrown away. **What takes their place on the chip:** more of the page's photographs, then Codex's boards and rough cuts when it asks for them. It may use this machine for them after A North.
7. *On hold:* **the raid in full**, step C. Only the five shots that the page takes a still from are wanted, finished: `lago-02 lago-05 lago-33 lago-35 raid-04` (`ALIVE` in `film/site/pictures.py`). If one picture of each is quicker than the clip, make the one picture.
8. *On hold:* the finished walks and the film, `scale=2 dense=2 samples=512`, by night and by day, until a commit says otherwise.

### The other lane: Unreal, and whatever needs no chip

Codex and Antigravity are out of credits until about 01:15 on this Mac's clock. **You need not wait for them.** Do the first two steps yourself, leave notes in `out/walk/notes.md`, and hand over when they are back. The rules are in [two-makers.md](../../film/site/review/two-makers.md) and the set-up in [unreal.md](../../film/site/review/unreal.md). Importing, scripting and measuring go beside a picture that is being drawn. A picture out of the engine goes between two of Blender's. While you work in the editor, keep `walk/BUSY` beside the project.

U1. **The bombing, handed over.** Run `bl/bin/python repo/pipeline/vision/walk/shot.py -- raid-04 out/walk/raid-04`, then the same for `raid-06`. Import both into `PortolagoUE` with a Python script from the command line, not by hand: every mesh once, the camera with its lens and its keys, the ships, the aircraft on their paths. Draw the first and the last picture and compare them with `check_the_camera` in `shot.json`. Two pixels is the limit. **Does the path tracer work on this Mac?** Epic says both yes and no. One picture settles it.
U2. **One aircraft, properly.** The Ju 88 in its dive, at full size, lit by the sun in `shot.json`, beside Blender's. Which looks more like film, and why?
U3. When Codex is back it takes over the water, the steam and the explosion. You go on with the lorry of contest 4 as soon as its files are here.
U4. The market as the start of the free walk, when `walk/parcel.py` is in the repository. It is next on the builder's list.

What needs no chip either: packing the page, contact sheets, `raidsound.py`, the light in the clouds, reading each new picture at full size against a photograph of a real place like it.

### Small things

- `tools/again.py` failed at `lago-21` because it looked in the wrong table. The shots are in `town/town.shots.json`.
- `lago-13` and `lago-14`: the street outside the gate is burnt white. Try them at `trim` 0.4 lower and keep the better one. Say which, and it goes into the code.
- `hospital-1-approach`: say with your ray tool what the twig that hangs to the ground belongs to.
- `out/page/index.html` opens straight from its folder. The owner will be told that the newest page is there, so keep it whole at all times.

What you will meet for the first time:

- **Streets.** Bays are cast to a line, kerbs are single stones with worn noses and their own small differences in height, dust lies along them, limewash has dropped below the walls (`paving.py`).
- **Trees.** The scans of trees came with loose leaves and twigs, and those had been sown as trees. Seven olives in eight were a twig, and four of the six young trees before the barracks were a leaf three metres long. Olives are made leaf by leaf now (`olive.py`), the eucalyptus is half Codex's (`gum.py`), and the barracks have clipped trees after the colour slide of 1944 (`clipped.py`). The faint twig above the roof in `villa-01-corner` was one of the old ones.
- **The market is the building as it was built.** Its street side is that of the 1930s and no longer today's (`fronts.py`): plain walls by the gate, tall bays between round columns, one long bay round each corner and a single long window in the tower. The round court is nearly six per cent wider than the plan of 1934 has it, and its lower roofs a little lower (`asbuilt.py`). Every curve at street level is a curve now, not a row of flats. Three old photographs, an air photograph of 1940, the plan and the modern survey agree on it. The cameras inside have moved out with the walls. **Any picture of the market made before this commit is out of date, `film-14`, `lago-12`, `lago-13`, `lago-14`, `lago-28`, `lago-34` and `lago-37` included.**
- `market-north-east` and `market-south-east` stand where two of those photographers stood. `market-print-1936` and `regina-card` lie over two old photographs line for line. `photos` makes both early on, and `pack.py` cuts them to fit and sets them into the page's sliders.
- **Open ground** has stones of every size, up to a metre and a half where it is poor.
- **The commander's terrace** shows its wall. A skirt of earth had hidden it.
- **Soil.** The scan under every bit of open ground had splinters of wood in it. You saw it at the cemetery; it was everywhere.
- **`hotel-1-square`** has a new move: the palm slides aside and uncovers door, balcony and flag.

**The island, once more: 17 of the 18 views.** Your seven faults:

| You saw | What it was | Now |
| --- | --- | --- |
| The upturned boat stood on its stem | It was laid down by hand | It settles by its weight: 33 degrees over, on its rail and its stem |
| A pale slab through its bottom | The floorboards ran straight on where the hull closes in | They end inside the hull. Every boat in the bay had this |
| Two nets of joints at `sangiorgio` | The quay's bays follow the water, the yard's follow the building, and nothing parted them | A flush course of stone lies between them |
| Flat patches with dark rims on the far hill at `parteni-hill` | The invented crags on the far slopes had hard feet | Being looked at here. Leave this one view for the present |
| Tufts in the corner stones of `merikia-tunnel` | Grass sown on the slope behind the wall came through it | Nothing is sown inside the wing walls |
| A poppy without a stalk; mounds like wood chips | Stalks were flat and vanished edge-on; the soil was the splintery scan | Stalks have three sides; the soil is dug earth |
| A smooth yellow lump at `lepida` | Bare ground under the end of the terrace | Thorn, mastic and stones, as on the photograph of 1933 |
| (Codex, 145) The near truck at `parteni` on neither rail, the branch running through the main line | Trucks stood by the drawn points, rails run on the curve between them | Both axles find the rails, here and at Merikia (`merikia.pose`, after Codex). The branch leaves the main line on a curve of 18 m, and one row of sleepers carries both until they part |
| Sleepers like a ladder at `merikia` | Ballast 25 mm too low, by my last mend | Level with their tops less a finger, and loose stones on it |

**Your 85 walks and 83 views on the old town.** Every fault you named was real:

| Walk | What it was | Now |
| --- | --- | --- |
| `customs-5-hall` | The balusters followed the handrail and took no notice of the steps | Each one finds its own tread, with a small collar at its foot |
| `casarossa-2-porch`, saw teeth | Band and arch had different numbers of sides | Mended since town 15 |
| `hotel-4-salone` | The firebox had the polished marble of the hearth, and the wood was three brown rods | Soot, ash, two iron firedogs and three crooked logs with bark |
| `townhall-5-court` | The yard wall ended ten centimetres short of the store | It runs into the corner |
| `market-2-loggia`, first 2.5 s | It began inside a pier's shadow, too near the wall | It starts further out |
| `barracks-2-door`, black line | A stay of the signal mast, thick as an arm and without an anchor | Thin wire with bottle screws, clear of the door |
| `hospital-2-doors`, egg-shaped globes | Too short a lens, at the edge of the picture | 28 mm already; please confirm |
| `palazzina-06-bay`, `cinema-2-steps`, `querini-2-under-the-canopy`, `casarossa-2-porch`, `cinema-3-portico`, `villa-03-gate` | Fine rails, spokes and edges moving faster than the key pictures allow | They ask for `dense=2` themselves now (`moves.DENSE`), as `lago-08` and `lago-13` do |
| The café's outer row, sunk or half on the road | The tables were set by a drawing of the kerb, not by the kerb | They look for level pavement. The log of the build has to say `CAFE 22 tables on level pavement` |
| `barracks-back`, `barracks-parade` | Taken at 15:30, with the sun behind the building | Half past five on a June evening: the sun comes round to that side |
| `store-2-inside`, `warehouse-25-nave`: crates of one grain, the upper ones afloat | One scan for every board, and nothing under a crate but its corner battens, which stood outside the one below | Every board has its own grain, some of the deal has weathered, and each crate stands on two runners |
| `church-entrance` burnt out, `hospital-stair` and `school-ring` too dark | Exposure | 1.3 stops less for the first, about one more for the others. Please check them once more |
| `market-3-ring`, first 5 s | Clipped shrubs in the shade, right before the camera | Being looked at here. Leave it for the present |

## The ground of the town, its roofs and its shelves

**The island: please make all 18 views once more, at the same size.** Your list of eight was right in every line, and most of it touched every place:

| You saw | What it was | Now |
| --- | --- | --- |
| Cushions hanging over their downhill side | They stood upright on any slope | They lie on the ground as it falls. Stones too. Bushes lean a third of the way |
| Turquoise hills beyond `ascolto` | The air took light as pure gas does. Sea air is mostly haze, which is greyer | New figures in `veil.py`, for the same fifty kilometres of sight |
| Turf standing up in flaps | Humps meant for a far hillside, half a metre high, drawn at the camera's feet | Within a hundred metres they fade into real soil and straw |
| Corner stones like loose blocks at `merikia-tunnel` | 18 mm proud, open joints | 8 mm, and bedded in mortar |
| Sleepers ending in points | Ballast as high as the sleepers | Ballast 25 mm lower, and the rails have clips and bolts |
| Boards over the keel, holes in the planking | It was still lying on the chocks it has when upright, and its inner skin came through | The better boat from `boats.py`, bottom up. The customs house has two of them as well |
| Terraces like planks | Paler than the hill, and nothing growing in them | Weathered, fallen in places, thorn and mastic along them |
| An angled seam in the paving at `sangiorgio` | Two cements that met in a blank yard | Every bay of the yard has its own tone, as the squares in town now have |

`sangiorgio` also had a bare hill behind it, 500 to 1,400 m off, which is now sown. You were right about `lago-17` too: a white pier before a white wall. That is on the list.

`dense=2` for `lago-08` and `lago-13` it is. Thank you for proving it both ways.

## In the test town

- **The carriageways are cast in bays.** Each bay has a tone of its own, with faint wheel tracks, drips of oil and a hairline crack here and there. The squares, which had no joints at all, are laid out in bays of five metres. This is for the "empty road" you noted at the town hall and at `villa-03`.
- **Flat roofs** are darker, laid in strips, with a stain or a patch, as the air photograph of 1940 shows them. No two are alike.
- **Goods in the shops have printed labels** (`labels.py`): forty of them, drawn for this, with no maker's name.
- **Young eucalyptus are grown small** and tied to a stake. They used to be big trees shrunk to half, which left them thin.
- **Soil and meadow follow one rule**, so a slope with nothing growing on it is earth and stones. It used to be plain green.
- **The parade ground** behind the sailors' barracks is bare, level earth, with a covered drain (`drill.py`).
- **A new house: `comandante-16`**, the villa of the commander of the base, read from a photograph of 1935. Views: `commander`, `commander-terrace`, `commander-east`.
- **Villa fences** are cast cement with a tone of their own, a shade darker than the houses. That cures the white pier in `lago-17`.
- **Six small trees stand before the sailors' barracks**, as on the navy's plan and the slide of 1944.
- **`lago-36` and `lago-36b` are now in the morning**, when the town hall's front is lit.
- **The hills reshape themselves.** `town.py` makes `hills.npz` beside the town file when it is missing or was made for ground that has changed since, so that step in section 5 of `SECOND_MACHINE.md` can no longer be forgotten.

## New: air, and hills that carry what really grows on them

Measured against photographs of Leros, the bushes on our hills were four times too dark for the rock beside them, twice too big, and of the wrong kind. Real slopes are a close carpet of low thorn and thyme, grey-brown and olive, with stones all through it and only a little dark mastic. There was also no air between the camera and a hill two kilometres off. Both are put right:

- `phrygana.py` makes the thorn, thyme and spurge leaf by leaf. `stage.carpet` sows them on the island, `hills.py` round the bay.
- `veil.py` puts air in front of every material, bluer and paler with distance, in the colour of the sky that is set. It costs no memory and almost no time. The raid switches it off, because `layers.py` lays its own between the clouds.
- Bare limestone has cracks, broken faces and lichen.
- Rubble on a curved wall now follows the curve. That was the comb you found in the cemetery's wall, and you had the cause right.
- The free ends of the walls at Merikia have corner stones.
- The two smudges on Lepida's stair are the shadows of the lamp's own globes. They stay.
- The town hall has a scar where its seaward wing was lost. It shows in `lago-36b` and nowhere else.
- Sandbags are wrapped in a scan of real jute, so **fetch once more** with the command in section 4 of `SECOND_MACHINE.md`.

- **Your patch 10 is in, as you wrote it, with thanks.** `weed_floors` runs after `weed`. The edge between earth and paving under the hotel's tables was mended here too: the tables now stand only where the ground is level and paved.
- The church is built of single blocks of sawn stone, laid in the courses that can be counted on the photograph of its opening. Make all its pictures again.

**Every outside picture made before this is out of date, on the island and in the town.** Do the thirteen island places again first, all views, at the settings you used for the last set. They need no new town.

## The town has been dressed and furnished

This arrived after the build you may be working from. Pull, and build the town again as in section 5 of `SECOND_MACHINE.md`, before any more walks. What is new:

- **Flags.** They hang on their staffs in every photograph. In every shot that moves, `farm.py` finds the ones in view by itself, takes the still cloth away, flies a moving one in its place and gives it a shadow on the wall. It prints `alive <shot> … s` for each. Nothing needs to be asked for. Look at each at full size: the staff should stay whole, the cloth should not flicker, and it should not leave the top of the picture. Its working files are in `out/alive/scenes`. The market's flag has lost its crown.
- **The naval hospital** has the front that was photographed in 1936, with its garden. Everything of `hospital` from before is out of date.
- **Your patch 07** is in, with thanks. The same slip had also left the chairs, lamps and posters of the hotel, the cinema and the council chamber 9 to 10 m from their rooms. `survey.py` now moves them with the walls.
- **The sailors' barracks have changed all over.** The walls are pale rose, as in a colour slide of 1944, and nothing on them is ochre. The back is now built from a photograph: a flat wall, five pairs of windows on each floor and six doors. The upper windows have no hoods. The staff on the roof is taller and its flag larger. All views, walks and film shots of `barracks` must be made again, and `back` and `parade` are new. The signal mast carries no national flag.
- **The naval base has a mooring pier.** It runs parallel to the west quay, 4.6 m wide, with three links to the shore and basins behind. The bollards are mushroom-shaped and pale, and low walls of rough stone stand behind the quay. Everything that shows the west quay, the barracks from the sea or the base from the air must be made again.
- **The Caserma Regina is new.** The earlier model followed the drawing of 1934. A postcard of about 1936 shows what was built, and the model now follows that. The hold on `regina` is lifted. Delete every old view and walk of it. The new views are `front card frontal portal pier corner ribbon niche end hall passage back`. The new walks are `regina-1-approach`, `regina-2-portal`, `regina-3-ribbon`, `regina-4-corner` and `regina-5-passage`. `card` stands where the photographer stood, so do not move it. The design of 1934 is kept in `regina34.py` and is not part of the town.
- **The market tower** flies a small flag, as the postcard of the tower shows. The camera of `market-1-tower` looks higher, so that the top of the staff stays in the picture.
- Throw away `OUT/alive/scenes` and any saved probes before the first walk. The flags have moved. From this commit that is the last time: each flag is named after its own staff, and when a staff, a cloth or a camera changes, the old work for that shot moves to `OUT/set aside` by itself.
- **Rooms** at the hotel, cinema, customs house, council chamber, school, Caserma Regina and hospital are furnished. Watch for a camera that runs into a chair.
- **Kerbs** bend smoothly round corners and by the hotel's tower, and every joint in the roads runs from edge to edge.
- **These shots of the film have changed**: `lago-15`, `lago-23`, `lago-24`, `lago-26`, `lago-28` to `lago-35`, and `lago-38`, which now goes down the tiled passage of the Caserma Regina. The shots of the war have their own dates and light. In `lago-33` the flag comes down on the roof staff of the barracks: look at the cord, the foot of the staff and the last second.
- **These walks have new cameras**: `market-1-tower`, `townhall-1-piazza`, `customs-1-approach`, `customs-2-sea-front`, `cinema-1-approach`, `school-1-street`, `hospital-1-approach`, `hospital-2-doors` and `hospital-3-stair`. Move the old keys and clips of these to `old/`.

- **New on 26 December.** The pier now springs from the corner of the quay. The ground between the customs house and the street is cement. The young trees by the hospital have proper forks. The kerbs no longer cross the islands in the road. The officers' villa, the dormitory of the barracks and the dining room of the hotel are furnished, and the tube chairs, the settee and the standing lamps have been made again everywhere.
- **The hold is lifted: these cameras are settled.** `council`, `salone`, `foyer`, `hall`, Regina's `front`, and the shots `lago-23`, `lago-24` and `lago-38`. Make them now.
- **There is no wall round the barracks' parade ground.** An earlier note here said one was still to be built. What the photograph of 1935 shows is the side of the great store beside the barracks, half built. The store now follows it, so every view of `warehouse-25`, and every view of the barracks with the store in it, must be made again.
- **The garden of the hospital is new**: dry stony earth, rows of standing stones, agaves. Make all the outside views of `hospital` again.
- **The rooms along the passage of the Caserma Regina** have a green painted dado, pegs, benches and notices, and show through the open doors.
- **Two new views for the page's story**, a matched pair, so give both the same settings: `villa-01:a1-threshold` and `workers-13:2-threshold`. The view `school:ring` is used there too.
- **The film has 43 shots, still 6:31.** New: `lago-43`, a close-up of cement on the drained marsh, made by `alive/make.py` like the other close-ups. It comes between 06 and 07. Changed in length, hour or picture, so throw the old clips away: `lago-18`, `lago-20`, `lago-21`, `lago-29`, `lago-30` and `lago-31`.
- **All natural ground has changed, everywhere.** Two faults ran through every picture taken out of doors. The noise under the ground tore along one line through the middle of each scene, and grey pebbles in brown gravel came out blue. Both are put right in `shore.py` and `materials.py`, and small loose stones are paler and warmer. So **every outside view, walk and film shot must be made again** from a town built after this commit. Rooms with no ground in the window can stay.
- **Smaller things that show close up:** the gates of the market have hinges, locks and bolts; the plinth of the sailors' barracks is split stone; one bicycle has left the market's gate; and the shops of Via Querini put goods on the pavement in the morning. In `querini` walks and the film shots of that street, watch for a camera that passes closer than 0.9 m to a crate, and say which shot and second if one does.
- **On the island**, every view has changed again since the last round, if only in its ground. Lepida's stair has been measured afresh on the print of 1933: its outer walls are longer and higher, and the lamps are of another pattern.

Then make again, at first round settings: all views of `regina`, `hospital`, `hotel`, `cinema`, `customs`, `townhall`, `querini` and `school`, and every walk of the town that shows a flag.

## New: stone walls are real masonry

Every rubble wall was a drawn pattern, and at full size it looked like cracked mud. `materials.rubble` now uses two scanned walls, and `quilt.py` widens each so that it does not repeat. **Fetch once more** before the next picture, with the command in section 4 of `SECOND_MACHINE.md`. It brings two scans and makes the wide sheets by itself, in under a minute. Then take these island places again, because their old pictures show the old stone: `merikia` (both), `cimitero` (both), `lepida`, `cazzuni`, `centrale`, `carabinieri`.

## New: the raid of 26 September 1943

The film shows it from the quay and from the water: two destroyers, aircraft, bombs, steam, smoke. `film/site/review/raid.md` has the plan, `raidplan.py` the clock and the cameras. It is asked of this machine because the moving clouds are heavy work and this is the only fast one. After the thirteen places, in this order.

**A. The clouds.** Fluid worked out on the processor, no Blender. Give it most of the cores and keep the screen's chip for pictures. About a minute for each `column`, a few for `steam` and `blast`, the longest for `pall`, perhaps an hour. It goes on where it stopped, cloud by cloud.

```bash
NUMBA_NUM_THREADS=12 reelenv/bin/python repo/pipeline/vision/plume.py finished out/raid/clouds
```

**Changed on 26 December: the clouds are now a layer of their own.** If a picture of `raid-04` or `raid-06` has been taking you a long time, stop, fetch this commit and start step B again. Blender followed light through the water and smoke at four to seven seconds a sample. Now it takes only ships, sea and hills, and a small program of our own lays the clouds over the picture in a second or two. The clouds you worked out in step A stay as they are.

This needs one package more:

```bash
bl/bin/python -m pip install numba
```

**A2. The light in the clouds**, worked out once for each cloud picture and kept in its file. About five to ten seconds a picture on two cores. It goes on where it stopped.

```bash
NUMBA_NUM_THREADS=12 reelenv/bin/python repo/pipeline/vision/cloudlight.py all out/raid/clouds
```

**B. A rough cut of all seven shots**, every sixth picture, to be looked at before anything is made in full. Build the town first if yours is older than this commit.

```bash
bl/bin/python repo/pipeline/vision/raid.py -- town/town.blend out/raid/rough width=960 samples=32 step=6 clouds=out/raid/clouds
```

Each shot's folder now holds `plate` (without clouds) and `deep` (how far everything is), beside the joined pictures. **Keep both.** With them the clouds can be changed and laid again without Blender:

```bash
bl/bin/python repo/pipeline/vision/raid.py -- join out/raid/rough raid-06 clouds=out/raid/clouds
```

**B2. A parcel for another maker's explosion.** After the rough cut, make this, put its folder `for others` into a zip, and say where it is. `film/site/review/explosion.md` explains it.

```bash
bl/bin/python repo/pipeline/vision/raid.py -- pack out/raid/rough raid-06 clouds=out/raid/clouds
```

Say, shot by shot: does anything on the quay stand in front of the ships, do the ships sit in the water, does the smoke look like burning oil or like a balloon, does any cloud jump from one picture to the next. Give the time and memory for a picture of `raid-04` and one of `raid-06`. Put a sheet of each shot in your report.

**C. The seven shots in full**, only when a line here says so: `width=2880 samples=256 step=1`. Allow some 45 GB of disk for the plates. With `step=1` each shot is also joined into a clip.

`raid.py` also cuts the two pieces that the short film uses, `lago-44.mp4` and `lago-45.mp4`. Put them with the other clips, in `keys/clips`. Put `raid-04.mp4` there as well: the page takes its still from it. The film now has 45 shots and is 6:51.

**D. The raid as one film for the page.** After C, or on the rough cut with `--draft` and `--size 960`. `film/short/raidsound.py` makes the sound of each shot, `raidcut.py` joins picture, sound and titles into `raid.mp4`, 89 seconds. The page has a place for it in the chapter on the war.

```bash
reelenv/bin/python repo/film/short/raidsound.py out/raid/sound
```

```bash
reelenv/bin/python repo/film/short/raidcut.py out/raid out/raid/sound out/media
```

**Your list of 26 December, 15:20, was the most useful yet. What became of it:**
- `regina-1-approach`: it was no wall. The surveyed hill stood over the graded street at the edge of the town's grid. It now follows the street down. Mended.
- `workers-15-a-square`: the two kerb islands were scraps between two street outlines. Now road. Mended.
- `casarossa-2-porch`: moulding and arch were cut with a different number of sides. Mended.
- `customs-rear`: the pipe over the brick panel stays. The air photograph of 1938 shows three pipes and the panel.
- `villa-02-b-door`: the cap of the gate pier, close to the lens. The camera moves.
- `film-33`: the new mastic should cure it. To be looked at again in the next town.
- `hospital-2-doors`: tips of the potted palms came through the wall behind the door. All potted plants now lean back into their rooms. Mended.
- `warehouse-25-flank`: a bush stood against the lens. No bush grows within nine metres of a building now. Mended in the next town.
- `casarossa-2-porch`, the pink block that came after the first repair: it is the foot of the arch, close to the lens, and right.
- New: the far shore is no longer empty. Lepida's hangars and San Giorgio's barracks stand there, and the raid is filmed without the holiday flags of 1938.

**The far hills need one step of their own.** If your build says "The far hills are still smooth", run the line it prints and build the town again. Their bushes are now the leaf-built mastic. In my own test towns that step was missing, and the two outer hills looked bald behind the harbour.

## 1. First: thirteen places elsewhere on Leros

**Changed again on 26 December, twice.** Make all thirteen again. `merikia` has a new turnout, new walls to the tunnel and no loose herbs on the ridge. `parteni` has floats on the ground and an end to its rails. `carabinieri` has level ground and a rail of slender bars. `lepida` has a new stair, lamps and hangings. `ascolto` has square ends to its trenches and paint with two kinds of edge. `cazzuni` has a bedded foot to its wall. `cimitero` has basins under the trees and both cameras moved. `dogana` has one unbroken edge to its quay. `mercato` has streets held up by field stone. `centrale` is seen from a little higher. `sangiorgio` has submarines in almost black over green.

**Changed on the evening of 25 December, so make all of them again and throw the old ones away.** The mastic bushes are built leaf by leaf now, where they were scans on bare stems. They stand in the ground on a slope. The far shores are broken rock with a dark wet line. The ground round the listening wall is bare red earth up to the trench, as a photograph from above shows. The tunnel at Merikia, the chain and floats at Partheni, the rocks beside the stair at Lepida, the quay at San Giorgio, the paving at the customs house and the sill of the chapel have been mended. Look hardest at the bushes in the foreground of `ascolto`, `cazzuni` and `parteni-hill`.

These are ready for you at 256 samples, which the page can use at once and which will show their faults. The finished ones at 1024 follow when those are mended. Each is a small scene of its own in `pipeline/vision/isole/`, built from its own plan or photographs, and none of them needs the town. They fill "The rest of Leros" on the page, which already works with small trial pictures.

```bash
bl/bin/python repo/pipeline/vision/fetch.py
```

```bash
bl/bin/python repo/pipeline/vision/isole/make.py all out/isole wide=2400 samples=256
```

```bash
bl/bin/python repo/pipeline/vision/isole/make.py sangiorgio out/isole wide=2400 samples=256 only=quay
```

Then the same command with `dogana only=post`, `merikia only=tunnel`, `parteni only=hill`, `cimitero only=chapel` and `ascolto only=within`. The first command fetches one new scan of gravel. If your copies live elsewhere, change the paths and nothing else.

- The log gives the time taken and the share of perfectly black points. Anything over 0.1 per cent is a fault: say which picture and where.
- Three of them, `carabinieri`, `lepida` and `sangiorgio`, stand exactly where an old photographer stood, and the page lays one over the other. Do not move those cameras.
- Look at each one at full size beside a photograph of an Aegean island in spring. Say what gives it away. The trial pictures are in `film/site/review/pictures/island/`.
- Put 1600 wide copies on your own branch or in your report, as you did for the first round. If a scene runs out of memory, say what it needed.

## 2. Then: level ground, the headland, the hedges and the bicycles

Your notes on the first 78 pictures were right, and most of them are answered here. Pull and build the town again as in section 5 of `SECOND_MACHINE.md`. The ground itself has changed, so the far hills must be shaped again too: build, run the `hills.py` command that the first build names, then build a second time. What has changed:

- **The ground meets the buildings.** The Caserma Regina and its block are level with the street, as the town plan of 1934 shows. The naval store comes down to its yard. The barracks forecourt is level behind as well as in front. Every outer wall and forecourt now goes down to the pavement or the earth beside it, so nothing should hang. Steep banks are laid back to about 29 degrees, which ends the stretched earth in front of the Casa Rossa.
- **The headland by the school** is a sheer quay with a square end, and the shore beyond it is natural rock and sand, as three Italian plans draw it. The modern marina, breakwater and boatyard are gone. The green sheet on the water, the slabs along the far shore and the trees standing in the sea should have gone with them.
- **Hedges** are leaves over a dark heart, clipped round at the corners, where they were black boxes.
- **Bicycles** stand as they do in life: front wheel turned, leaning on a side stand or against something.
- **Kerbs** are a shade darker, and the slit between kerbstone and footpath is closed.
- **Scanned surfaces laid at an angle** were being skewed as well as turned, in gravel, earth, plaster and stone all over the town. They now turn without stretching. Gravel on a bank should look like gravel. If you see streaks anywhere, it is something else, so please report it.
- `farm.py` measures every picture for perfectly black points, which is how the black hills showed themselves. Over 0.1 per cent it takes the picture again, and after a second failure it stops that picture and says so. If your own guard is still in your copy of `farm.py` or `shoot.py`, put it aside before you pull and use this one, or say in your report why yours is better.

Move these to `old/` and make them again at first round settings (`samples=128`), because `farm.py` keeps what is finished:

- views of `regina`, `hospital`, `barracks`, `warehouse`, `casarossa`, `gonia`, `mattantou`, `club`, `airmen`, `querini`, and `palazzina-06`, `market-1-tower`, `customs-corner`, `school-sea`
- stills `lago-03`, `lago-04`, `lago-05`, `lago-10`, `lago-20`, `lago-33`, `lago-39` and `lago-42`

```bash
bl/bin/python repo/pipeline/vision/farm.py town/town.blend out photos views samples=128
```

Then go on with `alive walks film views` as before. Those are needed to find faults in motion, whatever the still pictures look like.

Look hardest at: the foot of every wall, the join between kerb and forecourt, the headland from the water and from the air, the natural shore east of it, and hedges close to.

Still being put right here, so no need to report again: flat church stone, plain roads and roofs, hard bedding and burning lamps in the dormitory, hair-like marks on the plaster of the market, goods without labels, smooth lemons, crates and sandbags all alike, and the empty lower half of `lago-36`.
