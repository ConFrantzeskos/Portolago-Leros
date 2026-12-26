# Sound

*For the film "Portolago". 48 kHz, 24-bit stereo, made entirely from numbers by `score.py` with the instruments in `sound.py`: no samples and no recordings. Every cue is timed from the start of a shot in `pipeline/vision/lago.py`, so the sound follows the cut when the cut changes.*

There is no music. Only what could be heard by someone standing there.

## What the place sounds like

* Water against a stone quay, always from the side the bay is on. Boats at their ropes.
* Before the town: reeds, frogs, water. No eucalyptus is heard until one is seen, because there were none until the Italians brought them.
* After it: eucalyptus, pine, swifts over the roofs in the warm part of the day, crickets and an owl at night.
* Saws and hammers a long way off through the morning, as residents remembered. One saw is close, in the field where the market will stand, and its last stroke is the cut to the market.
* Footsteps in the room they are walked in: arcade, street, market ring, corridor. They are the camera's own.
* One flying boat, one small car, one cinema projector through a wall.
* People are out of sight and heard from round corners: cups, billiard balls, a file of boots, children in a court.
* On the evening of 8 September, a wireless left on between stations, and through the window two small bells from over the hill. They are not the bell of the church on the square.
* No voice.

## The war

From shot 26 to shot 36 nothing has a pulse except boots and, in the raid, engines and guns. No siren is heard. Those who were there remembered no warning. The picture of the basil is cut off by the raid (44). It is made by `raidsound.py` on the picture's own clock: engines, bombs, guns, steam and the ships each sound from their own place in the bay and arrive when they have crossed it, so a column of water stands up two seconds before it is heard. Then her bow (45): plates under strain, air driven out, water closing. The empty bay (30) begins with a silence just under two seconds long, the only one in the film. Then the water comes back, and one halyard.

The end of the battle runs in the order 32, 34, 33, 35. Engines a long way off, over wind (32). Boots in the ring of the market (34). Then cloth, rope and the wind before sunrise (33): the last boot has died away before the rope first strikes the pole.

Each cue is given the times at which it starts and ends, taken from the cut. If the order of the shots changes and a cue would end before it starts, or its level would run backwards in time, `score.py` stops and names it.

## Levels

The whole is brought to −25 dBFS RMS and its few highest peaks are held under −5 dBFS. `cut.py` sets the final loudness for each version.
