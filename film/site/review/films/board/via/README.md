# A chair scrapes in the next street

[Change the hour](index.html) · Via Querini Stampalia · [The street in the last act](../main/index.html#77)

![The two canopies bend towards a van at the end of the street](crossing.jpg)

Carry the scrape from [supper in the market](../august/index.html) across the cut. Someone in the café on the right is making room for a pram. The person threading it between two chairs is still in conversation with someone on the other side of the road. By the time it reaches the kerb the whole café knows who has arrived.

Stay here long enough to hear an entire exchange. A scooter waits with the engine going. The half second when it cuts out is the first time we hear the dishes being washed in an upstairs flat.

**Keep the crossing for the board.** Between the two canopies the beam from the lamp over the bend reaches the cement. There is a line of washing outside the upstairs window. Look past the hand grips for a bit of reflected sky. The chemist can put out the cross in a moment. The person looking after the last table will stay until the ferry comes in.

## A spring morning

![The same bend in the morning with a sweep of shade on the left](morning.jpg)

6 April 1939, 10:36 solar time. The curved line of shade almost touches the inside kerb at the turning. In [the photograph](../../../../archive/querini-900.jpg) the eye is farther back and the shop on the corner is still in view. Keep that for the approach. This is the point in the street I want to recognise in the last act. The camera, the joints underfoot and the wing beyond the van hold through the change of hour.

**What still gives it away.** At dusk the two scooters almost merge. The goods and the dog’s bowl are too small to tell a story from here. The reflection under the van comes from headlights we cannot see. Give those lights a vehicle before they move. The dark line of the clothes needs a separate look as we turn up towards the dishes. No people are present in either study.

## Two ways of losing the bend

![From beside the shops with two stopped scooters in front of us](delivery.jpg)

**Hold.** 32 mm, f/4, 1.47 m on the pavement. We can see the string of bulbs and the pram, but both riders seem to have abandoned their scooters in the road. Put one at the kerb on its stand. The hanging lamps now meet the actual canopy at all ten points.

![Looking along the café tables towards the chemist](walk.jpg)

**Send back.** 28 mm, f/3.6, 1.19 m. The white lamps eat through their shades. Anyone could have ordered those same three tables from a catalogue. Bring one up from the back when the extra family arrives. Keep the square of unfaded wood where its oilcloth used to be.

## For the builder

- Both marks use 36 mm at f/4. The eye is at (17.50, 1.95, 1.43) on the shop sheet, 1.578 m over the measured road. [Fit](../via_fit.py) reads the town’s cement, joints, kerb, real lamp positions and neighbouring buildings into [the camera study](../street.py). Both low rows have only one storey. Open the existing pair of window leaves at the west bend and hang the washing there.
- [Evening layer](../../../../../../pipeline/vision/vialife.py) · 156 objects including 48 lights, after [the cafés](../../../../../../pipeline/vision/future.py). Three scooters checked at both wheels. The road is 0.166 to 0.170 m below the plan at the tyres and all three are within 0.72 m of the raised kerb or footpath. The pharmacy, van, stock, chairs, bend lights, clothes and waiting pram are proposals. The street lamp exists in the model, its precise location in the period remains inferred.
- The glass and the red reflectors needed separate tests. Even at half strength the cross lost its green centre. At the chosen setting a nine by nine patch at (678, 216) reads 1, 197, 68. The parked scooter now has a red reflector without a light in it. Partly wet cement takes the shop lights. This is a choice for the shoot.
- Run Blender Python on `street.py morning --town --fine crossing-1939` and then `street.py future --town --fine crossing`. The morning is the camera’s `crossing-1939.jpg`. For evening run [the printer](../print_day.py) with `crossing` for `room-crossing.jpg`. The shoulder applies to the whole linear exposure. Both frames are 832 × 468 with 28 samples on three CPU threads. Morning has all fourteen readings in range. The evening misses two, warmth of the shadows at 0.92 and the lower sky against the upper at 0.73. The other two approaches above are earlier parcel tests.
