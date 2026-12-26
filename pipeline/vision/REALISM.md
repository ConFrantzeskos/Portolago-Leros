# Would you believe you were standing there in the 1930s?

That is the only question that matters. Everything below exists to answer it with something firmer than a feeling.

What each thing in the picture is held to stands in [`standards/`](standards/README.md), with light and colour as measured numbers in [`light.md`](standards/light.md) and a program that checks them.

## The standard

A picture or a shot is finished when all five are true.

1. **It holds up beside real photographs.** Shuffled among genuine pictures of Lakki and of rationalist buildings elsewhere, it is not the one people pick out.
2. **It measures like a photograph.** Its shadows, mid-tones, colour, fine detail, noise and emptiness sit inside the range of the genuine pictures.
3. **It moves like footage.** No doubled edges, no swimming surfaces, no jumps in brightness, no change of grain between shots.
4. **It is right.** The building follows its drawings, and nothing in the frame is later than the year on the title.
5. **Nothing calls attention to itself.** Lamps are the brightness of lamps, glass is as dark as glass is by day, and the eye goes to the building.

One failure is enough to send a shot back.

## How it is tested

The test library holds 183 genuine photographs: Lakki in the 1930s, Lakki now, and rationalist buildings by other architects in similar light. They are used only for comparison. None is in this repository or on the site, and no texture or model is made from them.

| Test | What it does |
| --- | --- |
| Measures | Compares a picture with the range of the genuine ones: darkest tones, window panes, wall unevenness, ground texture, share of empty tiles, sky gradient, sharpness and grain. A genuine photograph fails about 10 % of these itself. |
| Classifier | Learns to tell patches of render from patches of photograph. Chance is 50 %. The nearer to chance, the better. |
| Blind sheet | Mixes the pictures with genuine ones, unlabelled. The viewer marks the fakes. |
| Clips | Reads the first, middle and last frames, and looks for jumps in brightness through the whole shot. |

## What gave the first pictures away, and what was done

| Fault | Cure |
| --- | --- |
| Nothing in the picture was properly dark | Dark rooms behind dark glass, open doors, real shade under porches, and a meter that exposes for the light as a photographer would |
| Bare, even ground | Scanned gravel, earth and paving with relief, tracks and patches of different age, weeds where wall meets ground |
| Walls too clean | Mottling, streaks under sills and a rougher base, all faint, because the buildings are new |
| Buildings standing in a desert | The surveyed hills, scrub, eucalyptus along the streets, neighbours in their true places |
| Everything shot at noon from eye level | Each building at its own hour, found from the sun's path: raking light on relief, low sun on long fronts, dusk for lamps |
| Edges soft in some places and razor sharp in others | Corners rounded by a few millimetres, then the slight sharpening every camera applies |
| Even, strong grain | Finer grain that varies with brightness |
| Hills too green and contrasty | Spring dust in the air, so that distance pales |
| A ghost beside near objects when the camera moved | The frame builder looks past them in the other key pictures, and otherwise carries the background on |
| Black patches on large walls | The shading of walls cut by many openings is mended after their corners are rounded |
| White buildings grey against a white sky | The visible sky was 0.7 to 1.0 times as bright as a white wall in the sun, and a fifth of full strength in colour. In daylight photographs of Leros it is mostly 0.30 to 0.45, and half to two thirds. `light.seen()` now gives nearly the sky as it was photographed, by day; towards evening nothing changes |
| What was suspected and is right | Measured patch by patch against the same photographs: shade on pale paving is 0.08 to 0.16 of the sun beside it, ours 0.12 to 0.15; its colour is a cool grey in both; cement in the sun, the darkest tones and the brightest are where they should be. A new wall in the sun is a third busier in ours at the finest size and the same at every other. So neither the film curve nor the plaster gave the pictures away. The sky did, and pictures with nothing near the lens |
| Windows black when seen from the side | A pane is a thin box, and beyond 42° its far face was acting as a perfect mirror turned inwards. Only the near face reflects now, so rooms show at every angle and the sky slides across the glass |
| Fronts lit flat, like a passport photograph | In a dozen walks the sun stood straight behind the lens. Each was moved to an hour that brings it 20 to 60 degrees to one side |
| Streets like meadows | The old photographs show pavements, kerbs and smooth roads from wall to wall. The town is paved, and grass is kept for plots that were still empty |
| Rooms like caves | Cream walls, a coloured dado and windows beside or behind the camera, as in the naval hospital, where the same rooms still stand |
| Empty shops | Counters, shelves and goods set out for a trade that each front could have held, with a lamp lit inside |
| Buildings a few metres out of place | Three aerial photographs solved together, and every coping laid back over them. See [the survey](../../data/italian-buildings/survey.md) |

## How the light is chosen

The film is one day in the spring of 1938. Spring gives a clear sky, green ground and a sun high enough to reach the streets but low enough to model a wall. Within that day, each building is photographed when the sun crosses its main front at a slant. Where the street or the plan puts that front in shade all day, the hour is chosen for the reflected light instead. Rooms are shot when the sun stands outside their windows.

## Results

The final pictures are still being rendered. These figures are from the first full set, measured on 25 December 2026, and will be replaced.

| Test | First set | For comparison |
| --- | --- | --- |
| Measures, 20 pictures | 19 fail between 4 % and 18 % of them. The cinema hall fails 46 % and does not pass. | A genuine photograph fails about 10 %, and some as many as 21 % |
| Classifier | Picks the rendered patch 69 % of the time with one method and 61 % with the other, down from 84 % at the start | The same methods pick out genuine pictures by one photographer from everyone else's 59 % and 62 % of the time |

The measures and the classifier say that most pictures sit among the photographs. They do not say that nobody could tell. The blind sheet and the clips are judged on the final pictures.

## Known weaknesses

- Fine foliage is the hardest thing to rebuild between key pictures. Shots that pass close to a tree have more keys for that reason.
- There are no people. A few would do more for the illusion than any further work on surfaces, but a wrong face or a wrong step would undo all of it.
- The sea is redrawn for each frame from the picture's own sky. It is convincing in a breeze and has not been tested in a swell.
- Anything thinner than a dot, such as a distant railing or a wire, can break up between two key pictures. Where a rail crosses the frame, the camera moves slowly or there are more keys.
- The film is shown 1920 dots wide and the walks 1600. They are not meant for large prints.
