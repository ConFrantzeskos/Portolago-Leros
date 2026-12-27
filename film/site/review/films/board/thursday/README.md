# A Thursday in Portolago

*Act II · Five places in four minutes and thirty seconds · A proposal for [Story](../exchange.md)*

The shore has only just appeared over the reeds. A boat brings us in. From the water the houses seem to go by at a tremendous speed. On dry land it takes the better part of a minute to get a cup of coffee.

## 1 · A chair outside

![The counter in the wine bar](nickel.jpg)

**00:00–00:57 · Via Querini · 08:00 · 50 mm at 1.23 m**

Take fifteen seconds to get off the boat and another ten for our eyes to adjust to the shade. A chair scrapes outside. The cup has been poured, but whoever ordered it has gone to find a place to sit. Watch the door beyond the machine. A fork of light moves up the nickel as it swings. For a moment we almost see the street in it.

![The bend of the street](../centre/curve.jpg)

Follow the scrape outside. Let the eye travel along the two sweeps of concrete at different speeds. Let us hear two voices, just out of earshot, still deciding where to put the chair.

## 2 · Four lemons

![Brass pans seen from the seller’s side](tipping.jpg)

**00:57–01:56 · Mercato · 10:10 · 45 mm at 1.34 m above the floor**

A column goes by very close in the direction the street has been travelling. At the far side of it we have changed places with the person serving us. Wait for the two needles to meet. A tiny brass click. A coin turning on terrazzo keeps spinning long after we think it must have fallen flat. We hear something rush past our ear.

![From the same seat as the possible future](../august/spring.jpg)

Take a breath here. We know what the clock is telling us. Let the glance travel up past the young leaves to the sky.

![The opening of the market](roof.jpg)

Look up. A little wing flicks through the whole width of the court in less than a second. Stay for the wing to come back. Give it eight seconds. Let the sky stay empty.

Remember this gap between columns. Just here, one summer evening in a possible future, a waiter is trying to find room for another chair.

## 3 · The turn of the stair

![Walnut handrail rising to the cinema balcony](bend.jpg)

**01:56–02:40 · Cinema Roma · 12:30 · 32 mm at 2.80 m on the building sheet**

**01:56** · Across the square a child calls back into the shop, already on the run. *«Arrivederci, signora!»* A clatter of soles on stone passes the cinema and dies away. We stay inside, climbing at the speed of a hand sliding along the rail.

![Staircase and the grain following the handrail towards the landing](follow.jpg)

**02:09** · Stop halfway up. A smaller pair of feet, very fast. *«Περίμενέ με!»* Wait for me. A moment later, coming back the other way, we recognise the first child's voice. *«Έλα!»* The two sets of footsteps go away together, considerably slower than either of them came.

**02:24** · The little line of white runs on up the walnut. Give the intact ceiling four seconds at the top. We will know where to look the summer the audience has stars instead.

*Try the same two pairs of steps outside the market in [the summer to come](../august/README.md). The walkers slow down for each other before the first chair is moved.*

## 4 · The next word

![The light across the letter home](letter.jpg)

**02:40–03:39 · Viale Impero · 16:30 · 35 mm at 4.89 m on the building sheet**

There is enough light to go on writing. The ink bottle is still open. Wait, with the pen, in the shadow. A draught lifts one corner of the paper and drops it again. In the other room a door shuts. The chair stays empty.

Leave through the window. At first the leaf shadow on paper is the whole picture. Then one real leaf is. Rise until the wind goes from a dry rustle to the sound of an entire canopy. Try to pick out the house again. By the time we see a grey ship through the trees it should be difficult.

## 5 · The way in

![Window light in the naval hospital](heel.jpg)

**03:39–04:30 · Naval hospital · 18:00 · 43 mm at 0.89 m on the building sheet**

Now we are coming in by the door that a patient would remember. Follow the black line in the terrazzo until it makes a right angle. Stay still. The bench at the right is almost out of focus. One wheel squeaks on the other side of the room. Out in the bay a diesel starts and the glass in the door answers it.

When the hospital goes underground in the war, come back to exactly this height. The line we are following is the lip of a trough cut into the floor.

---

### The pictures on the cutting table

- The old [street](../../../../archive/querini-900.jpg), [market](../../../../archive/market-1936-900.jpg), [plan](../../../../archive/market-plan-900.jpg), [cinema](../../../../archive/cinema-door-900.jpg) and [flats](../../../../archive/flats-900.jpg) fix the places. The events, sound and movements are stage directions. Only the camera positions have been tested. No people or sound are in the studies.
- The action and light stay on **Thursday 6 April 1939**. It was [Holy Thursday](https://www.calendariando.it/aprile-1939.asp) and [Greek Easter also fell on 9 April](https://eortologio.utl.gr/eortologio-kinites.php?year=1939). The children are running home from the shops. There is no classroom dismissal or bell. The lines above are written for the scene. [F109](../../../../../short/facts.csv) concerns teaching and recollection. It does not tell us what any one child spoke in the square. Keep the season in what people do. The contents of anyone’s Easter basket need a local source. The sun direction follows the solar hour. The nearest available high sky was photographed lower than the sun at market time and noon. Revisit the noon light before filming. At 18:00 the hospital entrance reflects cool daylight across the floor. Keep it.
- [Cameras and sets](../day.py) · [Interior printing and measurements](../print_day.py). In the market load the court planting from the town as well as the building. The stall coordinates follow the camera sheet, 316 mm below the building origin and turned another 6.56 degrees. A first test using the building origin left the scales in midair. I discarded it. Twelve tops, two false supports removed and 446 objects in this pass.
- The old street angle is a pointer to the sweep only. It lacks the surroundings. The camera over the saucers clips the cup. The high glance still lacks the outside street. The [new view at 20 mm](../august/README.md) has the real buildings, the true palm positions and the same clock as the future. The moving reflection, movement of the balance and the climb through the trees still need tests.
- **A correction to the rail.** The grain is there. From the original step, 19 rays meet the walnut on one scan across the picture. At 0.977 m the 34 mm lens at f/5.6 shows both the line of light and the wood turning under it. [The 72 mm test](pores.jpg) gives away the smoothness of the surface. Use the 34. Both pass all eleven room measures. The [builder](../../../../../../pipeline/vision/cinema.py) lays out distance along the rail and around its section for `solid_walnut`. No timber patch needed.
- Keep the wide letter study. There is now [a hand for the text](../../../../../../pipeline/vision/lettera.py). Antigravity’s E48 now gives the right afternoon. Bring it close once the new words are in the model.
