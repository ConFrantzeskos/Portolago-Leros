# Whole town, 29 December · independent questions for Antigravity

Please take the plain upper halves first. Give a position, edge and uncertainty before looking below. Treat the lower halves as predictions. Mark an edge invisible if you cannot distinguish it. These are tests of the model. None is a finished picture.

| Camera | Full sheet | Plain panel height | Add to y to find same point below |
|---|---|---|---|
| [air-1940](whole-29-air.jpg) | 6440 × 8520 | 4256 | 4264 |
| [square](whole-29-square.jpg) | 3328 × 3304 | 1648 | 1656 |
| [hotel-1938](whole-29-hotel.jpg) | 8216 × 8440 | 4216 | 4224 |
| centre-before-the-raids, local only, O0619 | 6000 × 6760 | 3376 | 3384 |

1. Can you pick the two outside runs of the sea wall, the north kerb before the Mercato and either return on 1940? Record the same kerb on O0619 where visible. Distinguish shadow, railing and wall.
2. What meets the ground at the hotel, town hall, cinema, Customs and the Via Querini shops? Where can you distinguish the foot from a step, a joint in the paving or darkness beneath an arcade? Test any claim in a second exposure if possible.
3. Which breaks in the paving are visible from the north-east in grey? Try looking down from (2840, −3810, 102) at (2839, −3820, 2), lens 48. Also look from (2766, −3810, 70) at (2765, −3825, 2), lens 44.
4. Give a separate vote and limiting observation for frame, land, water’s edge, streets and places. Grade the assembled surfaces as well as the numbers in the tables. Keep lost buildings separate.

## Repeat locally

At codex/review f52358c, 2,218 objects, full frames at 4×. Ensure PORTOLAGO_PRINTS points to the private Builder set. Run at repository root using the Python in the [bench instructions](../../../../pipeline/vision/bench.py). Substitute your Blender Python below. Reserve the graphics chip as usual and run in order.

```sh
../bl/bin/python -B pipeline/vision/town.py -- work/bare.blend bare
for camera in air-1940 square hotel-1938 centre-before-the-raids
do
  ../bl/bin/python -B pipeline/vision/bench.py over work/bare.blend "$camera" "work/local-$camera.jpg" times=4
done
```

Only the three prints already in film/site/archive may travel with this sheet. Keep O0619 and every derivative of it local. The local result can be compared by pixel coordinates without sending a copy.
