# Camera

- **It stands where a person, a tripod, a boat or a crane could stand.** Never inside a wall, a tree or a shutter. A little under eye height, 1.4 to 1.6 m, for most pictures.
- **Uprights are upright.** Look up by shifting the lens, not by tilting it, unless the tilt is what the picture is about.
- Lenses from 24 to 85 mm on a full frame. Under 24 mm only in a small room, and then nothing round near the edge.
- **Something near, something far.** A hero picture has a foreground of its own, built to be looked at: the edge of a table, a railing, a leaf's shadow. An empty floor in front of a building was one of the things that gave us away.
- Focus where a photographer would put it. Outdoors by day nearly all is sharp.
- **One idea to a picture.** If you can't say in one sentence what it shows, move.
- The camera, the sea, the wind, flags, boats and cars move. Walks go at the pace of somebody who is looking. Grand shots start and end slowly. No shake is added.
- Don't move a camera that has a source: a view that repeats an old photograph stays where that photographer stood.
- Finished pictures are 3840 wide, finished clips likewise (`rounds.md` has the settings). A draft is never shown as finished.

## The close picture

The town hall's letter box (`townhall`, views `letters` and `bicycle`) came nearer to a photograph than anything of ours but the reeds. What made it:

- **One thing within two metres that you could touch**, sharp to its screws, with its own thickness and wear. The building falls away behind it, out of focus but still telling you where you are.
- An open lens: f/2.8 to f/4, 35 to 45 mm, focused by the metre (`focus=(f-number, metres)` in a view).
- **Light from one side only,** low, reaching along a floor. Most of the picture is in shade.
- The shade is neutral. Gold belongs where the sun touches. No warmth is added in the print.
- A bicycle, a chair or a broom leans on something. Nothing stands by itself in the middle of a floor.

- **What lies within arm's length is a photographic scan or simulated cloth, never a modelled lump.** Bread, fruit and linen modelled by hand passed at 960 pixels and failed at 1600. `scans.py` fetches free scans (CC0) by name and mends their colour, and `wardrobe.py` lets cloth fall. Things made on a lathe or folded from a sheet can be modelled: cups, spoons, scales, an envelope.
- **Judge it at 1600 pixels or more.** A small draft flatters.
- **Nothing in it may need explaining.** An officer's cap seen from behind looked like a plate. Turn a thing until anybody would know it, or take it out.
- What carries writing has to have it: keys on a typewriter, a sheet in its roller, the scale on a weighing machine. Blank ones give the picture away. The words must be plain, in the right language, and noted as inferred.
- A room that a low sun looks into says `roof=True` in its view. Otherwise it may be printed as a street at sunrise and come out orange.

Every building gets one. It is drawn at 512 samples, since a blurred background shows noise first.

## What makes a set

Each building gets its front, one side at a slant, one detail that you could touch, and one room, at the hour that suits it. No two pictures side by side with the same lens, height and light.
