# Room for one more

[Change the hour without moving the camera](index.html) · Mercato di Portolago, Lakki · Possible future

![A summer evening in the court at ten past nine](nine.jpg)

At ten past ten in the morning, in 1939, somebody has bought four lemons. At ten past nine, a lifetime later, two people have finished a plate of olives. A little oil and a cut lemon are left in it. Both times the long hand of the clock points to the same place.

[How the lights come on](../lighting.md) · The dial from across the bay, the cheek across the table and the last light at the ferry.

## Thirty-eight seconds of the last summer

**00–07** · Start with a chair being put down. We know the sound from [the first coffee](../thursday/README.md). Pass under the low ceiling. Let the clock clear the lip of the ring in its own time. The first thing we hear in the courtyard is a whole room laughing, too far away to catch the joke.

**07–18** · Come to rest at the height of somebody sitting down. The guest across the table leans sideways to see who is coming in. For a moment we get an uninterrupted view past both palms, through one doorway and into the light of a window in the next street.

**18–29** · Behind us, somebody calls a name. Stay here. We hear two more chairs dragged over the floor, a bottle lifted out of ice and cutlery being counted out. A gust stirs the palm leaves up in the dark. Find the sky in the thin strip of glass along the rim of the bar.

**29–38** · The table next to ours moves a few inches to let one more person sit down. We have to move ours too. Let this small negotiation travel across the court, from one table to the next. Cut outside on the scrape of the last chair. All the way round the bend of Via Querini, people are still arriving.

The gestures, guests, sound and movement are proposals. The pictures test the place before we cast anybody. Leave the extra chair out of the earlier picture.

## Before they come

![Same two columns and palms at noon, with half shutters](noon.jpg)

At noon, leave the tables where they stand and turn everything off. The moving thing in the shot ought to be the shadow of a frond falling in and out of the same square of sun. From outside come the tyres of a delivery van on warm asphalt and a distant electric saw. Stay through the pause when the saw stops.

## Thursday 6 April 1939

![At ten past ten in the old market, from the same position](spring.jpg)

From the scales, cut once to the view between these two columns. The low fronds have almost closed the gap. We can see the hands on the tower. Save the upward glance at the empty sky and the wait for the swallow. When we come back years later the palms have grown out of the frame. Both trunks stand over the same roots.

## The three views

- [Camera and sets](../august.py) · [Print](../print_day.py) · [Furniture, light and service](../../../../../../pipeline/vision/future.py) · [1936 exterior](../../../../archive/market-1936-900.jpg) · [Plan](../../../../archive/market-plan-900.jpg).
- 20 mm on a 36 mm gate, level with vertical shift. From (8.01, 8.12, 1.30) on the building plan, 1.29 m above measured terrazzo, aimed towards (−0.07, 0.22, 3.56). All three use this single mark. The clocks are stage time. The summer daylight calculation uses solar time separately.
- The camera looks back from the north-east. The tower and the window are where the town puts them. The window light sits just inside an actual pane, 39 m south of the centre of the court. No scenery pasted in the doorways. The first view pointing the other way gave us bare hills.
- The sixteen columns, terraces and stalls come from the town. Twelve extra tables stand between the columns, with the four axial bays open. There are 52 tables in all. The green ribbed bar, the two mature palms, shutters, easel, kitchen equipment and lighting are designs for an imagined summer. The model has no new opening through the old wall. Steam rises from a pot on a free-standing pass. It is too slight to read at this distance.
- All three prints are 832 × 468 with three CPU threads, 24 samples in 1939 and 28 in the future. Run `august.py spring` and print with `print_day.py spring` for the historical study. The young palms come directly from the town. The future layer takes their horizontal coordinates before hiding them and checks the replacement feet to within a millimetre. Run Blender Python on `august.py --fine nine noon-nine`, then use the print interpreter on `print_day.py summer-nine summer-noon-nine`. Read the two prints named `room-summer-…` from the working directory. No change to the town file.

## On the way in

![Two near columns and the lit kitchen, seen from the east passage](enter.jpg)

**Keep the east passage.** 24 mm at f/4, eye 1.42 m on plan, 21:10. Pass close enough to the left column to lose the bar behind it. Hear the first laugh in the shade. Find the two trunks on the other side. Save the clock for the cut to the chair. The brass light in the gap and the pale horizon through the far gate still call too much attention to themselves. [Coming up from the south](from-road.jpg) gives the doorway more weight than the room.

## On the way home

![A crescent of tables and two palms through the three rings of the roof](opening.jpg)

**Keep the wider opening for the cut only.** 29 mm at f/5.6, 26.13 m on plan. After the ferry, go back to the instant when the last chair slipped in. Seen from here, the invitation went all the way round a circle. The voices can come up through the leaves. At [21.66 m on a 23 mm lens](crowns.jpg) we lose most of the tables. Both views miss six of eleven blue-hour measures. The roof needs real evening light and the two overlapping crowns still read as one.

## What I would keep and what I would send back

Keep the amber lip, the two trunks and the small window visible through the left gate. A bill and glass remain on the near table. Several empty chairs have been pushed away, one at an angle across the next place. The floor carries a broken streak of lamplight in the entrance. Three wall bays fall away into shade. Each glass rib can lean up to a degree. Seven short strips under the counter replace the regular string of spots.

The bar still has two conspicuous green pools. At this size the linen, jacket and steam are hard to tell apart from the furniture and light. The slate needs the cook’s words. These views are studies of an imagined summer. Test the guests separately, on a removable layer. First prove one party making room at one table, with a chair back passing in front of a sleeve, feet on the floor, a shadow crossing the brass footrest and the right reflection in the glass. If that fails at projection size, stay with the empty picture and let us hear the guests.

## Measurements

Medians over nine by nine pixels of the evening JPEG. Positions start at the top left of the 832 × 468 frame.

| Spot | Pixel | RGB | Reading |
| --- | --- | --- | --- |
| Pale plaster between the palms | 308, 245 | 106, 63, 43 | Red to green 1.68, red to blue 2.47 |
| Plaster above the bar | 470, 272 | 122, 76, 55 | 1.61 and 2.22 |
| Sky beside the left palm | 208, 51 | 38, 89, 189 | A little bluer than the proposed 46, 96, 182 |
| Face of the lamp at our table | 395, 432 | 237, 204, 109 | Warm glass |
| Upper rim of that lamp | 390, 417 | 242, 224, 124 | Peak channel 252 over x 382–402, y 416–427 |

Two of eleven measures outside the blue-hour range. The share of blacks is low at 0.08 and the shadows are warm at 1.10. The east entry misses one and the south two. At noon all eleven sit inside the range for shade under an open roof. All fourteen measures are inside for the morning in 1939. A light reading cannot tell us the tables look lived in.

## Large negatives

The marks below are for one 2880 × 1620 frame at a time at 512 samples. Use the same prepared skies and the same two interpreters as for the small pictures. Schedule each in a free interval on the renderer. The camera script stays on three CPU threads and puts each negative in a separate plates directory alongside the small studies. The printer checks the size. The large pictures still need drawing and a second pair of eyes.

| Hour | Blender Python | Print interpreter |
| --- | --- | --- |
| Morning | `august.py --plate spring` | `print_day.py --plate spring` |
| Noon | `august.py --plate noon-nine` | `print_day.py --plate summer-noon-nine` |
| Evening | `august.py --plate nine` | `print_day.py --plate summer-nine` |

For the small approaches, use `august.py --fine enter from-road opening crowns` and `print_day.py summer-enter summer-from-road summer-opening summer-crowns`.
