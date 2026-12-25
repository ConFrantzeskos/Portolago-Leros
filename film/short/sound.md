# Sound and music

*For the film "Portolago". 48 kHz, 24-bit stereo, made entirely from numbers by `score.py` with the instruments in `sound.py`: no samples and no recordings. Every cue is timed from the start of a shot in `pipeline/vision/lago.py`, so the sound follows the cut when the cut changes.*

## One tune

A single tune of sixteen bars runs through the film. It is written for it, and quotes nothing.

| Where | How it is played |
| --- | --- |
| Before light, shots 1 to 4 | The first notes alone on a felt piano, then the first line, unaccompanied |
| The rise from the bay, 6 and 7 | The second half, with strings under it |
| The hotel, 8 and 9 | The whole tune from a piano on the floor above |
| The market, 13 and 14 | A wireless in the ring: accordion, in three |
| The villas, 17 to 19 | Piano, close |
| The evening walk, 21 to 25 | A mandolin starts it, and then the whole band: an Italian waltz, with strings at the end |
| War, 26 to 36 | It is not there. Three of its notes are heard under the basil, and stop |
| 1948, shot 37 | Five notes, in the major |
| The school that was not built, 39 | The second half on the piano |
| The dance, 41 | The same notes counted in seven, long, short, short, which is the count of a Greek syrtos kalamatianos. Clarinet, plucked strings, drum. On the last time round it turns to the major |
| The bay at night, 42 | The last four bars, slowly |

## No beat in the war

From shot 26 to shot 36 nothing has a pulse except boots. There is a low drone, bowed metal, a reed. One silence, under two seconds long, follows the siren in shot 30. It is the only silence in the film.

## What the place sounds like

* Water against a stone quay, always from the side the bay is on.
* Eucalyptus, pine, reeds. Swifts over the roofs in the warm part of the day.
* Saws and hammers a long way off through the morning, as residents remembered.
* Footsteps in the room they are walked in: arcade, street, market ring, corridor.
* One flying boat, one small car, one cinema projector through a wall.
* On the evening of 8 September, two small bells from over the hill. They are not the bell of the church on the square.
* No explosion, no shot and no voice.

## Levels

The whole is brought to −25 dBFS RMS and its few highest peaks are held under −5 dBFS. `cut.py` sets the final loudness for each version.
