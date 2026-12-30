# Two makers: the same shot in Blender and in Unreal

26 December 2026. The owner wants both tried, so that each shot comes out as well as it possibly can: the aircraft bombing the *Olga* may be better made in Unreal, perhaps vehicles and people too, and nobody knows until it is done. The aim is the same as ever, that it looks like life and like film in every respect.

So nobody argues about engines. The same shot is made in both, put beside real film, and the better one goes in. It may be decided shot by shot, and a shot may be made of both: Unreal's smoke over Blender's bay is allowed if no seam shows.

**When.** After the page's pictures. Until then only short steps that leave the M5's graphics chip to them.

## The contests

| | Shot | What is judged | Blender's side | Unreal's side |
|---|---|---|---|---|
| 1 | `raid-04`, 14 s. The bombs round the two destroyers, seen from the quay, 850 m off | Aircraft, their dive and pull-out, white water, steam | Made: the renderer's rough cut | Aircraft, water and steam, as a layer over our plate |
| 2 | `raid-06`, 13 s. The magazine of the *Vasilissa Olga* | Flash, fire, black column, wreckage, water thrown up | Made: the renderer's rough cut | The explosion alone, as [explosion.md](explosion.md) asks |
| 3 | The better of the two, whole | Bay, hills, ships, light and sea as well | The finished shot | All of it, from the exported bay |
| 4 | A lorry of the time passes the market's west gate, 8 s | Weight on its springs, wheels, dust, shadow, reflection | To be made | From the market's parcel |
| 5 | The market gate in evening sun, still camera, 6 s, nothing moves but flag and leaves | Light, plaster, stone, leaves. The honest test of the thing Blender is thought to be best at | `market:gate` | From the market's parcel |
| 6 | One man in working clothes of 1936 walks through the market gate, 40 m away, then 12 m | Whether anyone believes him | None | MetaHuman |

**Contest 6 is a study and nothing else.** The owner has ruled people out of the pictures because they looked false. That stands until the owner has seen this one and says otherwise. Nobody real is copied, no uniform, no face nearer than 12 m. MetaHuman Creator runs [on a Mac since 5.7](https://www.metahuman.com/releases/metahuman-5-7-is-now-available); its tool for filmed performances did not at that time. A film made with it needs [no further licence and pays no royalty](https://www.metahuman.com/license), and nothing made with it may be used to train an AI model.

## What Unreal gets

`"$BLENDER" -b -P pipeline/vision/walk/shot.py -- raid-04 out/walk/raid-04` writes the shot in Unreal's own axes and centimetres:

- `meshes/`: the two destroyers, the parts the Greek ship breaks into, the Ju 88, a bomb, the two ensigns. Each once. Their colour is painted on the corners (vertex colour), so no material has to cross. `materials.json` has the mean colour of every paint, in linear light, to check them by.
- `shot.json`: the camera, and place and turn of everything, in each of the shot's pictures. The aircraft fly the same paths to the centimetre. Every bomb and cloud has its picture, place and size. The sun, the wind and the shutter are in it.
- `check_the_camera`: where the bow and stern of both ships fall in the first and the last picture. If yours are more than two pixels off, the camera is wrong. Mend that before anything else.

`python3 pipeline/vision/walk/check.py <folder> 150 out.png` draws a picture from these files alone. Rebuilt that way, `raid-04`'s camera is right to a tenth of a pixel, so the files are sound, and the script shows which way round everything goes.

The hills and the sea are not in it yet. For contests 1 and 2 they come from our plate. For 3 to 5 the builder exports them.

## Rules, the same for both

1. **Same camera, same lens, same light, same seconds.** Nothing is moved to flatter either.
2. **The same darkroom.** Give half-float EXR in linear light, Rec. 709, with transparency, 1920×1080, 24 pictures a second, 0000 upwards, shutter open for half a picture. No bloom, grain, vignette, flare, sharpening, automatic exposure or tone curve in the engine. `develop.py` prints both, so grain, haze and film curve can't give either away.
3. **Movement is sampled, not smeared.** In Movie Render Queue, many temporal samples to a picture (Epic's own example for high quality has 64), with pictures run in beforehand so that smoke and light have settled.
4. **No bought or ready-made explosion, city or sky in the first round.** We want to know what the engine can do, and every credit has to be clean.
5. The facts hold: [raid.md](raid.md) for the raid, `explosion.md` for the cloud, and no emblem, number, unit or person.
6. Write down how long a picture took and how many hours of work went in. It doesn't decide, but the owner should know.

## Judging

Three tests, in this order. A maker never judges its own.

1. **Beside real film, blind.** For each contest, two genuine clips of the same kind of event, chosen by Antigravity for what they show and for terms that let us look at them. Films of the event itself aren't known. Cut everything to the same length, size and grey scale, name them by letters, and shuffle. Codex, Antigravity and the renderer each write which ones are photographs, and what gave the others away. A maker's own clip is left out of its set.
2. **Measured.** The cloud's height and width at 0.5, 1, 2, 4 and 8 s against the curves from real film (Antigravity's list, B15). How fast its edge boils. How much of its area is lighter or darker than anything in the real clip. How far the aircraft's path is from the one in `shot.json`. Flicker from picture to picture where nothing moves.
3. **Frame by frame at full size**, by whoever is left: masts, propellers, edges of smoke against sky, water where it meets the hull.

The winner is the one more often taken for film. If neither ever is, neither goes in, and both makers read the reasons and try again.

## Who

| | |
|---|---|
| Antigravity | Now: the genuine clips and the growth curves, in `evidence/real-film.md`, with address, date, rights and the seconds that count. It needs no chip. |
| Codex | Unreal's side of 1 and 2, after its cold read of the page. The most useful first step is small: import, camera, one aircraft, `check_the_camera` right to two pixels. |
| Renderer | Blender's side, when the page's pictures are done. It says when the chip is free. |
| Builder | The exports, Blender's lorry, and the mending of whatever loses in Blender. |

Small copies (1280 wide, under 8 MB each) go to `pictures/two-makers/<contest>/` on your own branch. Nobody writes the maker's name into a file's name: use letters, and keep the key in a note that the judges don't open.
