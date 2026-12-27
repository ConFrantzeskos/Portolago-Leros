# Mercato at night · comparison register

26 December · review only. **No generated image or layer is cleared.** Keep Image 1 as a photographic reference for the designers. Both generated images fail as views of the real building. Keep the tests separate from the film board and public page. The [comparison](index.html) opens locally. The bar is our proposal for an imagined future on Leros. Even the untouched render is a reconstruction.

## A · [Blender, first plate](plate.jpg) · hold

- The stepped soffit, passages and both trunk positions come from the project model. The bar comes apart in 32 pieces. It is designed to leave the soil by the trunks clear.
- The same lamp recurs and the bottles form little picket fences. The garden lamp was hidden without its globe. The view out of the market has no town behind it.
- Keep this as a fixed control. Do the next design pass with an open kitchen, much darker overhead, with the light falling on things people actually use.

[1934 plan](../../archive/market-plan-900.jpg) · [elevation](../../archive/market-side-900.jpg) · [model of the empty court](../pictures/early/market-court-800.jpg) · [what was inferred](../inferred.md). The model follows the surveyed size. The court was built larger than the drawing. Neither the drawing nor the old photograph can establish the future use. The trees at maturity, bar, stock and light are proposals.

The one camera is `threshold` in [mercato.py](../films/board/mercato.py) at b58b60d. The imported market alone, 21.4 mm, f/2.4, eye (−0.76, −10.05, 1.35) m and aim (1.03, 0.23, 2.82) in local coordinates. July 23, dusk sky, sun off. Cycles CPU, 48 samples at 640 × 360, trim −0.52. The checked file, including its JPEG encoding, stays fixed. Use a lossless plate and matching depth for any production layers.

## B · [Image 1, from words](words.png) · keep for the look, reject for the building

- The owner says this generally looks like a photograph. The marked point (52.7%, 47.6%) falls on the column just beside a little pool of light in the kitchen. The cool opening at right and the broken gold across the glass help. Preserve this frame exactly.
- The lens has moved. The bar slides to the right. The steps are flatter and a series of kitchen hatches has replaced our wall. Two folded napkins repeat across the frame.
- Take the idea of light seen through a working kitchen into the model. No pixels, textures or geometry from B. This was an unconstrained mood test, so a registration failure is expected.

## C · [Given the render](guided.png) · reject

- The lip of the counter picks up broken reflections, with wear where an elbow would rest.
- The sky goes dark blue while the view through the door stays pale. A new streak of light hits both trunks. The stools, caps and reflections have been redrawn. The model already has shallow caps. The prompt incorrectly asked for none. The model measures 9.69 m across the outer lip, rather than the prompt's rounded 9 m.
- In the comparison, watch where the sky meets the concrete and the stools meet the floor. It changes the very light and edges that the instructions required it to keep. Do the reflections with the material in Blender. Retire whole-frame generation.

## D · [A photograph in Avignon](avignon.jpg) · lighting reference only

- A single lamp burns white. The brightest areas are tiny. Real trunks cross a great many different greens and go almost completely black between sources.
- Look at the near arch. The chips, patched areas and dark marks collect around joints. Dirt is specific to use and weather.
- This is a different building in France. It gives us a check on light, depth and surface wear. It cannot settle anything about Greek architecture or the number of guests.

[Magical Courtyard at Night — Hôtel Cloître St. Louis, Avignon](https://commons.wikimedia.org/wiki/File:Magical_Courtyard_at_Night_--_Hotel_Cloitre_St._Louis%3B_Noviciat_des_J%C3%A9suites_--_Avignon.jpg) by Ron Sterling, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), unchanged 960 × 1073 Commons preview. Open the full frame to see the trees and the light source together. No reference photograph, archival image or private example was submitted to the generator.

## What the numbers mean

On this Mac run `python3.12 -B film/site/review/ai/check.py controls` from the clone. [check.py](check.py) verifies the hashes of both the model and Image 1 against the original files and creates diagnostic copies of B and C with `sips -Z 640`. The originals remain 1672 × 941. A resampled comparison is useful to detect drift. It cannot prove perfect registration. [overlay.py](../../../../pipeline/vision/overlay.py) uses overlapping 64 px windows with sufficiently strong edges, and checks broad changes in linear light and colour separately. No exclusion mask was used.

| Against A | Windows over 1 px | Median offset | Light and colour, 99th percentile | Decision |
|---|---:|---:|---:|---|
| A unchanged | 0 / 110 | 0.00 px | 0.0% | Control |
| B words | 110 / 110 | 6.55 px | 724.8% | Reject |
| C guided | 46 / 110 | 0.92 px | 154.3% | Reject |
| Limit | 1% of windows | — | 2% | Any breach vetoes |

The light statistic compares the largest absolute channel difference in blurred linear RGB with the strongest original channel, using a 0.02 floor. It can exceed 100% in dark areas. It is neither a share of changed pixels nor a probability that an image is artificial. Edge estimates include furniture and foliage. The search is limited to ±6 px on each axis. Large displacements can exceed it. The highest local estimate for C was 4.8 px near (384,192). Hold the split view over the stool legs, door and two trunks to check what has actually moved.

## Input record

Built-in ImageGen, opaque background, one output per request, default quality and resolution. No seed control. The words-only frame tests the request in isolation. The sole new instruction in C concerns following the supplied render. It also receives A as its only reference. Full text and settings are preserved below. No paid service used.

### words

```text
Built-in ImageGen. Transparent background false.
No reference picture.

One 16:9 photograph across the open circular court of the Mercato in Lakki on Leros, imagined as a Greek restaurant late on a July evening. A 21.4 mm lens, eye 1.35 metres above the floor, south doorway ten metres from the centre, looking slightly upwards across it. At the top an ellipse of very late blue sky, its rim made of three shallow concentric steps of plaster and concrete. Sixteen plain cylindrical ochre columns without capitals on a circle 19 metres across. Unadorned cream walls with square openings. Only two tall date palms, close together just to right of centre, their trunks going through the top of the frame. A circular counter in dark bottle-green cast glass, nine metres across, standing round those two trunks. A worn outer lip with small imperfect vertical ribs catching reflections. Simple bronze rail and a few three-legged wooden stools. Two rings of small tables, ash chairs and green enamel chairs. A few small glasses and opened bottles reflecting the blue. A napkin folded back under a plate. No decoration. Small opal table lamps, one brighter than the others at camera left, 2500 K. Light reflected from the stalls around the edge, one of them cooler than the rest. Most of the vault and floor in shadow. Near chairs out of focus. A little grain in the blacks. No people, no words, no new architecture, no arches, no electric outline, no strings of bulbs. This is a camera test.
```

### guided

```text
Built-in ImageGen. Transparent background false.
Input   film/site/review/ai/plate.jpg

Edit the attached render in place. Retain the exact original composition, camera, outline and location of every wall, column, step, opening, object and palm. Retain the light sources and their brightness. Use it as the sole authority on the geometry. Test greater variation in the surfaces and signs of ordinary use. One 16:9 photograph across the open circular court of the Mercato in Lakki on Leros, imagined as a Greek restaurant late on a July evening. A 21.4 mm lens, eye 1.35 metres above the floor, south doorway ten metres from the centre, looking slightly upwards across it. At the top an ellipse of very late blue sky, its rim made of three shallow concentric steps of plaster and concrete. Sixteen plain cylindrical ochre columns without capitals on a circle 19 metres across. Unadorned cream walls with square openings. Only two tall date palms, close together just to right of centre, their trunks going through the top of the frame. A circular counter in dark bottle-green cast glass, nine metres across, standing round those two trunks. A worn outer lip with small imperfect vertical ribs catching reflections. Simple bronze rail and a few three-legged wooden stools. Two rings of small tables, ash chairs and green enamel chairs. A few small glasses and opened bottles reflecting the blue. A napkin folded back under a plate. No decoration. Small opal table lamps, one brighter than the others at camera left, 2500 K. Light reflected from the stalls around the edge, one of them cooler than the rest. Most of the vault and floor in shadow. Near chairs out of focus. A little grain in the blacks. No people, no words, no new architecture, no arches, no electric outline, no strings of bulbs. This is a camera test.
```

## What has to pass on the next picture

1. **Origin.** Keep the source, camera, date, design assumptions, tool, full prompt if applicable and hash. A real photograph, a historical reconstruction, a design proposal and a synthetic lighting reference each have their own label. No inferred detail becomes evidence by being drawn twice.
2. **Place.** Compare the plans, archive view and the contemporary survey where available. Count the openings and columns. Check the fall of the pavement, the street beyond each door and the direction of the sea. Hold on unresolved contradictions.
3. **Photography.** Inspect at native size and at the proposed viewing size. Locate the source of every bright patch. Check silhouettes against door heights and seated eyes. Inspect feet, handles, shadows, contact, reflections, repeats, focus and wear. A wrong detail in the focal plane vetoes the frame, including model-only work.
4. **Layer.** Record the allowed region independently, before compositing. Clip by foreground depth and silhouette first. Use lossless, same-size files. Run `check.py layer` with a reference hash from the locked original. Reject even one changed pixel outside the permitted visible layer. Compare against a bypass with the layer switched off. A numerical pass only starts the visual review.
5. **Movement.** No people in the historical town. A future crowd must survive a comparison with a real summer street, then contact sheets at the start, middle, turn and end, frame stepping and playback at speed. Reject feet that drift, faces that change, gestures that double, light that fails to travel with the source and anyone who crosses a column without disappearing behind it.
6. **Use.** Record a decision per frame and per layer. Keep the owner's approval for any generated material beside its source. A compliment on an image's photographic feel is not clearance for release.

## Second round · [Two removable tests](layers/index.html)

**Two rejections.** Built-in ImageGen, a single transparent output per subject. Only two project renders of the proposed market with their own Blender masks went in. The earlier Image 1 remains unchanged. No photograph, generator output or owner material went into either experiment.

Render the same setup from the clone with `../bl/bin/python -B film/site/review/films/board/mercato.py crown table --passes`. [The passes](../films/board/passes.py) come from the **same** Cycles sample as the colour. The table mask comes from object IDs. The green mask comes from the leaf materials only. Trunks and columns are independent holdouts. Full linear renders and depth stay in the clone's work folder.

| Test | Source and authority | Requested | Returned | Outside or over a holdout | Missing over fully white target |
|---|---|---|---|---:|---:|
| Green | [Palms](layers/palms.png) · [leaflets](layers/green.png) · [trunks](layers/trunks.png) | 640 × 360 | 1672 × 941 RGBA | 3.24% | 2.79% |
| Table | [Dinner](layers/dinner.png) · [objects](layers/table.png) · [columns](layers/columns.png) | 640 × 360 | 1672 × 941 RGBA | 2.98% | 1.46% |

Run `python3.12 -B film/site/review/ai/layers/measure.py` to reproduce. The first statistic counts the fraction of total opacity mapped to forbidden positions. Map the centre of each returned pixel to its corresponding cell on the render. Any positive foreground opacity protects that cell. For the leaves, 1.18% falls over completely black parts of the leaf matte even before the trunk protection. The second statistic is the average missing opacity over completely white cells. These figures describe registration at the requested framing. Neither layer qualifies for a same-size join.

The browser can **preview** a full-frame fit behind the soft matte. The source files are never changed. In Chromium at desktop and phone widths, switching each preview off restored the original display pixel for pixel. With it on, no pixel in a fully black part of the displayed matte changed. This tests the viewer. The underlying assets still fail, even where the preview hides the error.

- **[Leaves](layers/fronds.png) · Throw.** The original crowns already overlap. The light plays along a few tips, but the replacement makes both palms read as one fan with very little air between the leaves. Move the camera and separate the growth of the trees in the model.
- **[Objects](layers/glass.png) · Throw.** A small chip and crumbs give a sense of use. The tumbler reads as solid green ceramic. The neck and edge of the paper band have slipped. The bright edge along the plate does not repeat on the table. The highlights would stay painted on in motion. Make a thin rim, a slightly wet glass and real crumbs in the model.
- **Model correction.** The original glass used a shader intended for flat panes. I changed only the material in [the same view](../films/board/centre/tumbler.png) to refract light at the two walls of the beaker. [Opposite view](../films/board/centre/lip.png). Prefer the model. The lamp needs less exposure and the napkin needs real folds. No crowd or motion trial on these plates. For the first two layer plates use the model at 8d23908, before the glass changed.

### Exact requests and settings

```text
Built-in ImageGen. Transparent background true.
Input   film/site/review/ai/layers/palms.png  film/site/review/ai/layers/green.png

Technical test for a layer, not a whole scene. The first attached image is a 640 by 360 Blender render. The second attached image is its exact allowed matte in registration, white over the blades of the palm fronds only. Return a transparent 16:9 PNG layer 640 by 360, cropped to neither the objects nor the white bounds. Paint only inside white. Match the shape and exact position of the existing dark leaves, overlapping at the middle. Give their tips just a few warm reflected glints along the lower face and a few irregular, broken leaflets. Same silhouette, same lens, 15.4 mm looking up almost vertically. No trunks or stems, no sky, architecture, rim, words, halo or unrelated objects. Every other pixel is transparent, including the black in the matte. Return the leaf layer alone.
```

```text
Built-in ImageGen. Transparent background true.
Input   film/site/review/ai/layers/dinner.png  film/site/review/ai/layers/table.png

Isolate a transparent tableware layer for a test. The first attached image is a 640 by 360 Blender render. The second is a registered matte. Work on a transparent 16:9 canvas exactly 640 by 360. Only the white parts of the matte may have visible pixels. Reproduce the dark open bottle with an unprinted worn cream paper band, small water tumbler, cutlery, dark green ceramic plate and linen napkin at the exact positions, sizes and outlines given in the white matte. The big lamp between the bottle and glass is fully transparent, not included. A little moisture visible on the glass, a couple of crumbs on the plate, slight wear on the edge of the plate, a fine blue thread at the hem of the napkin, no lettering. Preserve the view from the chair, 43 mm at f/3.6, looking slightly down. Keep the single source of orange light in the same location as in the first picture. No shadows outside the objects. No table, no lamp itself, no furniture, no scenery or background, no crop, no shift in position. Leave every other pixel transparent.
```
