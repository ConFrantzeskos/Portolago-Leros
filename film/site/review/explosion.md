# The explosion as a layer of its own

The raid is filmed in two layers. Blender takes the **plate**: bay, ships, aircraft, with the shadow, the reflection and the firelight of the clouds, but not the clouds. Then the **clouds** go over it: water, steam, fire, smoke. The two are kept apart on disk, so an explosion made with another model, or bought as footage, can stand in the place of ours. Nothing has to be rendered again.

Shots with the explosion in them: `raid-06`, from the quay at Portolago, 850 m away. `raid-07` and `raid-04` can be done the same way.

## What it must look like

26 September 1943, about ten in the morning, clear, sun from the left and somewhat behind the ship, 33° up. A bomb goes in behind the after funnel of a destroyer 98 m long, and a magazine blows up.

| after the bomb | what is seen |
|---|---|
| 0 to 0.1 s | a white flash low in the hull, seen through the ship's openings and then over her. It burns out the film at its middle, nothing else |
| 0.1 to 0.5 s | the fire is orange, then dull red, and is gone. It is never a ball of flame hanging in the air |
| 0.1 to 1 s | water is thrown up white round the stern, some 40 m high. Pieces of the ship fly out in long curves, each with a thin tail of smoke |
| 0.5 to 3 s | a dark, brown-black column climbs to about 80 m, hard at the edges, its surface boiling in small lumps, its top rolling outwards |
| 3 to 8 s | the column reaches about 150 m, slows, and leans to the left with a light breeze. The water has fallen back as mist. Wreckage drops into the bay |

Sources for this: reports of magazine explosions in ships of that size, and wartime film of them. No film of this one is known. The size is our estimate.

**Not wanted:** a petrol fireball, a ring-shaped shock wave, sparks, lens flare, slow motion, camera shake, embers, a mushroom with a smooth cap, music, any person.

## What you get

`"$BLENDER" -b -P raid.py -- pack out/raid raid-06` writes a folder with

- `plate/`: the shot without the explosion, one picture for each of the film's, 24 a second. Ships, aircraft and all other water are in it.
- `ours/`: the same with our explosion, as a guide to size, place and time.
- `front/`: white where something stands nearer the camera than the explosion does.
- `numbers.json`: the picture in which it begins (number 120 in `raid-06`), where its foot is in each picture, how many pixels make a metre there, from which side the sun comes, and the camera.

The ship breaks in two at a quarter of a second after the bomb. The explosion has to hide her stern from then until about four seconds.

## What we can take back

Pictures or a film, 24 a second, the same shape as the plate and at least as large. The best first:

1. **With transparency** (PNG, or ProRes 4444): the explosion alone. `how=alpha`
2. **On a plain ground**, pure green or pure blue, evenly lit, nothing else in the picture: `how=key key=0,1,0`. Not on black: the smoke itself is nearly black and would be lost.
3. **Painted over our plate** (video to video, camera and ships left as they are): `how=over`. We take only what differs from the plate, so whatever stands before the explosion has to stand before it in theirs too. A model that redraws the hills and the sea as well leaves its mark all over the picture, and is no use here.

All three were tried on 26 December with our own explosion and with a plain painted shape. The first two come back clean behind the masts and guns. Given back our own explosion the third way, the picture differs from the original by less than one part in five hundred on average.

`"$BLENDER" -b -P raid.py -- join out/raid raid-06 with=their.mov how=alpha first=120`

This puts it at its true distance, behind whatever stands before it and before whatever lies behind, brings it back to the light of the scene, and prints the whole with the grain, the haze and the exposure of the film. `without=blast` alone leaves the explosion out.

Whoever makes one: say which model and version it was, with the prompt, so that it can be named in the credits and in the list of what is inferred. Only footage or models whose terms allow this use.
