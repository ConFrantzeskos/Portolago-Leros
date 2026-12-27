# The renderer · first ten

For the two independent looks only. These were the ten strongest remaining page views by the number of light measures outside the range, after the date checks. Where the counts tie, the rooms and closer views go first. The bicycle already in this room is listed separately.

Use the **drawn** time below in the review tables. It comes from `pictures.drawn`, the earlier of the model date and the render time. The page compares this time. Completion is here to identify the actual file. Times are UTC.

| Picture | Drawn | Finished | Light | Outside | Light decision |
| --- | --- | --- | --- | --- | --- |
| [townhall-hall](townhall-hall.jpg) | 2026-12-26T20:06:10+00:00 | 02:30:12 | room | 0 of 11 | pass |
| [hotel-salone](hotel-salone.jpg) | 2026-12-26T20:06:10+00:00 | 02:24:19 | room | 0 of 11 | pass |
| [cinema-hall](cinema-hall.jpg) | 2026-12-26T20:06:10+00:00 | 02:21:44 | room | 0 of 11 | pass |
| [story-corridor](story-corridor.jpg) | 2026-12-26T20:06:10+00:00 | 23:46:48 | room | 1 of 11 | pass |
| [school-dusk](school-dusk.jpg) | 2026-12-26T20:06:10+00:00 | 00:39:14 | low | 4 of 14 | back |
| [hotel-dusk](hotel-dusk.jpg) | 2026-12-26T20:06:10+00:00 | 00:38:08 | dusk | 4 of 14 | back |
| [film](film.jpg) | 2026-12-26T20:06:10+00:00 | 23:50:31 | dusk | 4 of 14 | back |
| [townhall-letters](townhall-letters.jpg) | 2026-12-26T20:06:10+00:00 | 21:16:09 | low | 5 of 11 | back |
| [story-dusk](story-dusk.jpg) | 2026-12-26T20:06:10+00:00 | 23:32:49 | dusk | 5 of 14 | back |
| [story-front](story-front.jpg) | 2026-12-26T20:06:10+00:00 | 23:07:21 | dusk | 5 of 14 | back |

Each is 1600 × 900, quality 85, from the renderer’s linear source through the page’s own development. The light decision here is for the delivered JPEG. A failure stays here for diagnosis. The maker needs to correct it before it can go to a visitor.

## Another copy of the bicycle

The [page copy](../pictures/page/townhall-bicycle-1600.jpg) uses **2026-12-26T20:06:10+00:00**. The [first copy](townhall-bicycle.jpg) came with 2026-12-27T00:53+00:00. They have different encodings and different review times. Check both against the copy being used.

The town hall comes from the older build. Check the stair against the wall and the grain of the rail. For the film and dusk views, keep the image at its actual hour. The two further views are recorded below.

## Remainder of this build

Both pictures use **2026-12-26T20:06:10+00:00** for the page. Both go back. They were inspected separately at 1600 and in enlarged details.

| Picture | Finished on 26 Dec UTC | Light | Outside | First repair |
| --- | --- | --- | --- | --- |
| [The bay](index.html#story-bay) | 23:04:45 | Blue hour | 6 of 14 | The spar passes through the mast. Set it alongside. |
| [The promenade](index.html#story-promenade) | 23:31:54 | Low sun | 9 of 14 | Bring the rear tyre down to the road. |

## After looking at the ten

All ten go back. See [the individual readings](codex.csv). The four that cleared the light check still have a visible fault. Look at the red seat in the [salone](hotel-salone.jpg) at 48% across and 76% down, just above the metal bar. A strip of patterned floor continues under the cushion. The reflection over the mantel also needs attention.

### How far the pad is from its frame

I checked the 128 faces of the seat from [the builder’s chair](../../../../pipeline/vision/hotel.py) in the chair’s own coordinates. The model uses metres. The rail slopes down towards the back. Take the reference plane through the centre of its back end, with height `0.315 + 0.115 × (v + 0.28)`. Project the pad vertices and the two ends of each support onto the normal to that plane. Allow the full 12.5 mm radius above every tube centre. The smallest remaining clearances, rounded down, are

| Support under the pad | At least |
| --- | --- |
| Each long side | 7.3 mm |
| Front crossbar | 7.5 mm |
| Rear crossbar | 5.2 mm |

These are lower bounds on separation from those four bars. The separate outer loops are more than 40 mm clear to either side. There is no sling or pan between the rails. Fit one to take the weight and check the point where the back joins it. Keep the light along the arm. A [photograph of a cantilever seat](https://patinaberlin.de/products/thonet-s33) shows how clearly an attachment can read.

The page bicycle passes the photographic look at the time used by the page. Its rear contact is outside the frame. A sliver at the right edge becomes a clear fault in [the letter close-up](townhall-letters.jpg). Raise the hinged flap until the lip bears on the paper.

## A further view · cinema balcony

[Inspect the nearest chairs](index.html#cinema-balcony). Made at 02:56:32 UTC on 27 December, drawn for the page at **2026-12-26T20:06:10+00:00**. Two of eleven room measures outside at both 1920 and 1600. The view clears the whole screen, which is reason to keep this camera. It goes back for the seats.

In [the cinema model](../../../../pipeline/vision/cinema.py) the standards stand at 525 mm centres and are 24 mm thick. The plywood back spans 465 mm. That leaves 18 mm clear on each side, with no brackets to take the load. The tipping seat is narrower still. Add its pivots as well. Both levels use the same seats.

## Council chamber · 03:04:45 UTC on 27 December

[Inspect the chamber](index.html#townhall-council). The page uses **2026-12-26T20:06:10+00:00**. None of eleven room measures outside at either size. The skirting and cove both seem to float clear of the wall beside the windows. Show how the glass discs are held. Move the white pad just enough to clear the bronze knob in the view.

## Three corrections after a second look

The [independent readings](cold.csv) caught a continuous line of daylight at the [hospital door](index.html#hospital-hero), the missing edge of the [church window](index.html#church-hero) and the stems in the [glass of spoons](index.html#querini-hero). I had passed all three. The enlarged views bear out the objections, and all three now go back.

The hospital model does have a pull on one face of the leaf. Check the stop at the jamb and the hardware facing the hall. In [the bar](../../../../pipeline/vision/bar.py), the spoons start 12 mm off centre and lean inwards. I averaged each ring of 26 vertices and interpolated the crossing of the glass axis between adjacent rings. At inclinations of 76°, 79° and 82° the centres cross about 94, 105 and 120 mm above the counter. Three spoons share the first inclination. Turn the handles outwards, give the bowls space at the bottom and check against the inner radius of the glass.

I still count the short joint at the [piazza](index.html#townhall-piazza) as minor. The first reader sent it back for the two grids of paving that meet there. The full view stays out. The viewer uses the union of returns in the review folder. A picture without a return still needs its other looks and date checks.
