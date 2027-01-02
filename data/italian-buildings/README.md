# What each building is built from

The evidence behind every model of the Italian town, building by building: what was used, in what order it governs, and what is inferred. Scans, theses and other people's photographs are cited here and not reproduced in this repository.

Sources for the film's history are in [`film/short/facts.csv`](../../film/short/facts.csv). The wider reading list is in [`docs/bibliography.csv`](../../docs/bibliography.csv).

## Municipal market · Mercato di Portolago

**Architect:** Rodolfo Petracco, by attribution. The island’s own building record names nobody.  
**Dates:** Plan of 1934, built 1934–36  
**Rests on:** The ground plan of 1934, two elevations from the same set, and photographs of the tower and the arches.  
**Inferred:** One radius on the plan cannot be read for certain. Paint, fittings and planting follow photographs of several dates. The arcade on the west side was added after the first design and is included.  
**Published sources:** [Martinoli and Perotti 1999, pp. 258–259](https://www.byterfly.eu/islandora/object/librib%3A405510/datastream/PDF/content/librib_405510.pdf#page=284)

## Cinema and theatre · Cinema-Teatro

**Architect:** Armando Bernabiti  
**Dates:** Opened October 1938  
**Rests on:** The original ground plan, a postcard of about 1938, a wartime photograph that shows the honeycomb grilles, and four photographs of 2010 to 2021 measured together against the plan.  
**Inferred:** Every dimension indoors, along with the seats, lamps, curtains and decoration of the auditorium. The stage house, the north front and the exact shades of cream and red. The roof and the side portico were destroyed in the war and are rebuilt here.  
**Published sources:** [Martinoli and Perotti 1999, pp. 250–251](https://www.byterfly.eu/islandora/object/librib%3A405510/datastream/PDF/content/librib_405510.pdf#page=276); [Raspollini 2019/20, Politecnico di Torino](https://webthesis.biblio.polito.it/16504/)

<details><summary>Notes from the model</summary>

```text
Cinema Teatro of Portolago, Armando Bernabiti, 1936-1938 (the cinema half of register 17).

The hotel half is in hotel.py. Sheet coordinates are those of the island study: x runs towards the
hotel, y towards the bay. z = 0 is the footway at the drum. The square lies 0.15 m lower.

Party line with the Albergo Roma, in island grid metres:
  (2746.90, -3891.23) to (2748.91, -3900.86) along the wall at sheet x = 0.10, then
  (2748.91, -3900.86) to (2744.66, -3901.74) across the portico at sheet y = 4.94.
Everything here stays on the cinema's side. The wall at x = 0.10 is plain up to y = 4.94, and the
portico is open at that end so that it runs on into the hotel's.

Sources
  A  Martinoli and Perotti, p. 251: ground plan by Bernabiti, with 15.00 m written along the hall.
  B  The same, p. 250: his drawing of the front at 1:50.
  C  Postcard of 1938 or soon after, and a wartime photograph of the west side (The Leros Way).
  D  Photographs of 1990s to 2021, before and after the restoration of 2009, and one of the foyer.

What governs each part
  Outline, porch, foyer, twin stairs, hall doorway, seating blocks, exits to the portico, orchestra
  space, splayed proscenium, its side doors, stage           A, traced to about 0.15 m
  Heights and openings of the front                          one camera solve over four photographs of D and the
                                                             postcard, scaled on the plan width of 16.08 m
  Wall head, upper portal, arch                              C and B, which agree to about 0.1 m: 11.4, 10.6 and 7.3 m. B adds
                                                             a carved frieze over the portal and a lettered band below its
                                                             lights. The postcard shows neither, so neither is built. The portal
                                                             of 2009 is 0.7 m lower than the first and is not used.
  Entrance and canopy                                        C and D. B draws them larger: 9.1 m wide with the canopy at 5.1 m.
  Honeycomb grilles, plinth, canopy ring                     C
  Side fields, street canopy, its five exits, back windows   D. A draws three exits here, but five were built.
  Portico                                                    A for its line and rhythm. A draws piers 1.3 m wide on both wings.
                                                             The hotel's were built narrower, as photographs of the
                                                             1930s show, so these follow the rebuilt ones, 0.64 m.
  Colours                                                    C and D. The drum prints about 0.65 times as bright as the white
                                                             panel, with pale mottled stone trim, a dark plinth and a very
                                                             dark coping. The Politecnico di Torino thesis, p. 50, names cream
                                                             and red. Red paint still showed in 2002. Exact hues are inferred.

Inferred: every level inside, the slope of the hall floor, the balcony's rake and front (its edge is
set on the axis that A draws at y = 21.1), ceilings, wall lamps, curtains, seats, panelling, screen, ticket desk,
the round lights in the swing doors, posters (plain shapes, as no source gives a bill), the north
front, exit door leaves, the roof and the width of the footway.
The roof and the side portico were destroyed in the war. They are separate objects named Lost.
```

</details>

## Hotel Roma · Albergo Roma

**Architect:** Armando Bernabiti  
**Dates:** Designed 1935–37, opened 21 April 1938  
**Rests on:** A pencil sheet of the tower rooms in the State Archives, the original ground plan, and two photographs of the late 1930s.  
**Inferred:** The lobby stair, the partitions, the courtyard fronts, the tile patterns and all the furniture. Heights carry about 0.3 m of doubt. The segmental arches and the flat white tower of 1954–55 are left out. The bars above the tower doors are shown plain, without an emblem.  
**Published sources:** [Martinoli and Perotti 1999, pp. 226–227](https://www.byterfly.eu/islandora/object/librib%3A405510/datastream/PDF/content/librib_405510.pdf#page=252); [Martinoli and Perotti 1999, p. 251](https://www.byterfly.eu/islandora/object/librib%3A405510/datastream/PDF/content/librib_405510.pdf#page=277); [Raspollini 2019/20, Politecnico di Torino](https://webthesis.biblio.polito.it/16504/)

<details><summary>Notes from the model</summary>

```text
Albergo Roma, Portolago. Armando Bernabiti, designed 1935-37, opened 21 April 1938.

The hotel half of register 17. The cinema half is in cinema.py.

Coordinates. The frame is the one the island study already uses, so the two halves meet:
x runs from the cinema towards the west, y from the back street towards the sea, both in
metres. Point (0, 0) stands at (2748, -3896) on the island grid, x points 191.8 degrees
anticlockwise from grid east, and z = 0 is 2.65 m above the sea.

Party line. The cinema's long side wall stands on x = 0.10, which on the island grid is the line
from (2746.36, -3888.66) to (2748.91, -3900.86). Everything here stays at x >= 0.12 and ends in a plain
wall there. The cinema's own side portico starts at y = 4.94 and is not built here.

What governs each part
  Tower rooms      Pencil sheet in the General State Archives (Politecnico di Torino thesis 16504,
                   figs. 17-18): first and second floors of the tower, "salone", two round-fronted
                   balconies, corner door 1.10 x 2.70 up three steps of 15 cm under a flared hood,
                   4.65 m from the wing's floor to the roof, second floor 0.30 above that, niche in the
                   east wall, wooden spiral stair to the terrace under a tilting skylight, and the
                   stair of 25 x 20/28 in a round-backed turret.
  Ground plan      The plan in Martinoli and Perotti, p. 251, as traced for the island study: rooms
                   behind an L-shaped portico, a door across the corner under the tower, a rounded
                   north-west corner.
  Elevations       The photograph of the late 1930s (thesis fig. 19, top) and the one with the cinema
                   (fig. 16, top), measured by solving three cameras together against the plan.
                   Photographs of the rebuilt frame (2021) give the mouldings, which were remade on
                   the old lines. Laid over the 1930s photograph, the model's edges fall within 4 pixels
                   in 1300 on average. Heights carry about 0.3 m of doubt, widths about 0.2 m. The short
                   wing stands 1.2 m behind the tower, as on the pencil sheet and in the photograph. The
                   plan as traced puts it 2.0 m behind.
  Colour           White render and ochre fields, the hue as restored. The fields are a deeper ochre than
                   today's because in the 1930s they print darker than the sandstone portals beside
                   them. The coping is oxide red, as on the cinema: it is red in the photograph
                   of 2002, and in the 1930s it prints as dark as the fields. The exact tones are inferred.
  Left out         Segmental arches, long wooden balconies and the flat white tower of 1954-55.
  Emblem           The 1930s photograph shows three pale upright bars on a ledge above each tower
                   door. They are built as plain bars in their own object, "Emblem bars", with no
                   binding, axe or lettering, and can be hidden.

The sheet draws the salone one storey high (about 4 m clear), with bedrooms above it. The tall ochre field outside
runs across both floors. No source seen here shows a double-height room.

Inferred: the lobby stair and all partitions on the ground floor, room divisions in the wings, the
courtyard elevations, door and window joinery, tile patterns (the thesis gives only cement tiles, 20 x 20 cm, of
several patterns and colours), and all furniture. The press of 1938 lists 19 rooms, 29 beds,
6 baths, restaurant, bar, billiards, reading room and reception rooms.
```

</details>

## School and nursery · Scuola-asilo

**Architect:** Rodolfo Petracco  
**Dates:** Drawings dated November 1934  
**Rests on:** The sheets of November 1934: the ground floor, the first floor, the front to the sea, and the street front at 1:20.  
**Inferred:** Dimensions that fall in the gaps between those sheets are read from photographs.  
**Published sources:** [Martinoli and Perotti 1999, pp. 268–270](https://www.byterfly.eu/islandora/object/librib%3A405510/datastream/PDF/content/librib_405510.pdf#page=294); [Raspollini 2019/20, Politecnico di Torino](https://webthesis.biblio.polito.it/16504/)

<details><summary>Notes from the model</summary>

```text
Scuola-asilo di Portolago, from the sheets of November 1934 (Rodi, XI 1934 XIII).

Sheet coordinates: x runs along the 62.75 m side towards the sea, y along the
34.80 m side away from the street. Heights are above the forecourt.
Tav. 1 gives the ground floor, Tav. 2 the first floor, Tav. 6 the front to the
sea, and an unnumbered sheet the street front at 1:20. Values marked (inferred)
are read from photographs or fill a gap between those sheets.
```

</details>

## Town hall and Fascist party offices · Municipio e Casa del Fascio

**Architect:** Armando Bernabiti  
**Dates:** 1935–38  
**Rests on:** Four sheets in the State Archives on Leros, one of them a 1:20 plan of the surgery and pharmacy. A photograph of the 1930s confirms the corner, the strip windows and the flagstaff.  
**Inferred:** The lost wing is drawn only in part. Its length, one third of its south front, its west front and its rooms are worked out from what survives on the sheets. The render is recorded as white. The red lines, the cream joinery and the furniture are our reading.  
**Published sources:** [Martinoli and Perotti 1999, p. 261](https://www.byterfly.eu/islandora/object/librib%3A405510/datastream/PDF/content/librib_405510.pdf#page=287); [Raspollini 2019/20, Politecnico di Torino](https://webthesis.biblio.polito.it/16504/)

<details><summary>Notes from the model</summary>

```text
Municipio and Casa del Fascio of Portolago, Armando Bernabiti, 1935-38.

Sheet metres: x runs east along the piazza front, y runs north away from the sea. The piazza front lies on
y = 20, the front to via del Re on x = 40, and the front to via dei Veneziani on y = 48. Drawn heights are above
the pavement, which stands LIFT above the street.

Governing sheets (General State Archives of Greece, Leros; figs 33-36 of Politecnico di Torino thesis 16504,
PDF pp. 36-37):
  A  "Poste - Milizia - Farmacia ecc. Variante, pianoterra e 1o piano", plan at about 20 px to the metre;
  B  "Variante della pianta dell'ambulatorio e della farmacia", 1:20;
  C  elevations "Posta / Appartamenti" and "Fascio", with a section figured 9.60 overall, 4.00 + 0.20 + 4.00
     between floors and "+0.15 dal marciapiede" for the shop floor;
  D  elevations "Municipio / Posta" and "Fronte sul mare", lettered CASA LITTORIA.
A 1930s photograph (thesis fig. in PDF p. 35) confirms the corner, the strip windows, the dark string and coping,
the tower windows and the flagstaff. It shows neither balconies nor the lettering and bundle that sheet C draws over
the piazza window, so these are left off (DRAWN_SIGN). Two later photographs of the same corner were used to place the
drum (radius 4.1 m) and to correct the small arched windows beside it, which were built taller than drawn.
The tower is 13.0 m high (thesis p. 70; the two photographs give about 12.6 m).

The lost seaward wing is drawn only in part. Its east front is cropped after one bay, but the drawn window axis,
the two portholes and the bay repeat exactly at half-bay steps, so three bays of 5.05 m close it (inferred); that
length also agrees with the 1930s town plan. Its south front is drawn for two thirds and is completed by symmetry
about the lettering; its ground storey ends on the sheet in a stone portal of two openings and the start of a third,
taken here as the open end of the piazza portico. Its west front, all rooms inside it, and the court fronts above
ground level are (inferred). So are the store and yard wall to the west, the canopy behind the drum beyond what
sheet D shows, the chimney, the downpipes, the lamps and the furniture other than the pharmacy's fixed fittings.
Colours: the render is white (thesis pp. 48 and 70). Oxide red for the lines that read dark in the photograph and
cream joinery are (inferred). Floor tiles follow the note on sheet A: a white band against the walls, a second band,
then white with rose or white with yellow, and all yellow in the washrooms; the 20 cm tile is (inferred).
```

</details>

## Church of St Francis, now St Nicholas · Chiesa di San Francesco

**Architect:** Armando Bernabiti  
**Dates:** Finished May 1939  
**Rests on:** The undated sheets “Chiesa a Lero” in the State Archives on Leros, with elevations, sections and foundations at 1:100, and a photograph of the finished front of about 1938 or 1939.  
**Inferred:** Benches, floor, lamps, curtains and candlesticks, the tint of the window glass, the marble of the altar, and the rooms of the priest’s house beyond the walls shown on the foundation plan.  
**Published sources:** [Martinoli and Perotti 1999, pp. 246–247](https://www.byterfly.eu/islandora/object/librib%3A405510/datastream/PDF/content/librib_405510.pdf#page=272); [Raspollini 2019/20, Politecnico di Torino](https://webthesis.biblio.polito.it/16504/)

<details><summary>Notes from the model</summary>

```text
San Francesco and its priest's house, Portolago (register 19), as finished about 1938.

Sheet frame: x runs across the church and is 0 on its axis, to the right as you face
the front. y runs from the front of the tower towards the apse. z = 0 is the earth in
front; the paved platform stands 0.15 above it.

Sources, in the order they govern
  1  "Chiesa a Lero", undated sheets, General State Archives, Leros: elevations and
     sections, foundation plan at 1:100, and a detail sheet with ceiling, altar, communion
     rail and doors (all reproduced in the Turin thesis 16504, pages 38 to 40).
  2  Period photograph of the finished front, about 1938 to 1939, with people on the
     platform (published by iloveleros.com). A camera solved
     against the sheets gives the built sizes within about 5 cm at the tower. It governs
     the facing, the plinth, the platform, the steps, the bells, the cross, and the front
     of the priest's house. The church was built about 0.45 m taller than the sheets say.
  3  Photographs of 1950 and 1957 (plain plastered inside, rectangular chancel opening,
     horizontal window bars) and the satellite outline (turn, length, rear of the house).
The front block with three openings and the present render are later and are left out.

Nave length: the section gives 16.00 m inside. The foundation sheet is about 3.5 m
shorter, but both photographs and the satellite outline agree with the section.

(inferred) stone courses below the porch lintel; window glass tone (the school sheets
name yellow "vetro cattedrale"); benches, floor finish, lamps, curtains, candlesticks
and sanctuary lamp; the use of the right-hand chamber; joinery colours; rooms of the
priest's house beyond the walls on the foundation plan; its side windows; bell sizes
behind the lip; the marble tones of altar and rail, whose notes are hard to read.
```

</details>

## Customs house · Dogana

**Architect:** Rodolfo Petracco  
**Dates:** Drawn in 1933, opening reported on 28 November 1933  
**Rests on:** The sheet “Prospetto sviluppato” at 1:100, a period photograph, a photograph of the maiolica panel, and an aerial view that one source dates to 1938 and another to 1940.  
**Inferred:** The 45-degree corner, the depth of terrace and canopy, the north side, the colours and all the rooms. The sheet draws shutters. The photograph shows brick between the openings, and we have followed the photograph. The panel’s fasces are left out.  
**Published sources:** [Martinoli and Perotti 1999, p. 253](https://www.byterfly.eu/islandora/object/librib%3A405510/datastream/PDF/content/librib_405510.pdf#page=279)

<details><summary>Notes from the model</summary>

```text
Dogana, Ufficio Porto and Caserma Finanza (register 23), Rodolfo Petracco, opened 28 November 1933.

What governs each part
* The sheet "Prospetto sviluppato", 1:100, Rodi, II-1933-XI (Martinoli and Perotti 1999, p. 253). It unfolds the
  three public faces into one: the avenue (west), the splayed corner and the sea front (south). Its figures are
  0.15 + 3.50 + 0.15 + 3.50 + 0.40 + 0.30 = 8.00 m on the left and 1.35 + 3.25 + 1.60 + 1.80 = 8.00 m on the right.
  Positions along the wall are read from the print at 32 px to the metre, which closes on 8.00 m in height and on the
  detected roof outline (21.9 by 16.9 m) in plan. The print gives them to about 5 cm.
* The text beside it: a period photograph shows brick fields between the openings and no shutters. The sheet draws
  shutters. The brick follows the photograph, so it fills the bands where the shutters are drawn.
* The aerial view of 1938 (Isychos 1989, p. 154, in Aslanidi, NTUA, fig. 6.6): flat roof with white parapets, the
  walled roof enclosure behind the corner, the rear with a brick band, three small lights and three downpipes, a brick
  panel below them, the end of the loading platform, and two ship's boats drawn up behind.
* The maiolica panel photographed on p. 253: 3 by 4 tiles, crown, shield with the Savoy cross, collar, ribbon with
  the motto FERT and the words REGIA DOGANA. The photograph also shows a pair of fasces beside the shield. They are left out here.
  The sheet draws a flag on the staff. The staff is left bare.

Inferred: the corner angle (45 degrees), terrace and canopy depth, everything on the north side, colours, the vestibule,
the plan of the rooms, the stair and all furniture. A later account says the balcony columns were altered after
the war. The columns here are the ones on the sheet.

Sheet axes: x runs along the sea front, away from the avenue. y runs along the avenue, away from the sea. z = 0 is the pavement.
```

</details>

## Sailors’ barracks · Caserma Marinai

**Architect:** Engineers of the navy, the Genio della Marina  
**Dates:** 1929  
**Rests on:** The facade and second-floor sheets of 1929, the official survey of 2021, and photographs of the building as it stands.  
**Inferred:** The colours, which are taken from the building today. The rear openings, the floors, the ground-floor rooms and all furniture. The windows of the lost storey repeat those below, as the drawing does.  
**Published sources:** [Martinoli and Perotti 1999, p. 243](https://www.byterfly.eu/islandora/object/librib%3A405510/datastream/PDF/content/librib_405510.pdf#page=269); [Hughes and Issaias 2023, p. 1256](https://doi.org/10.1080/13602365.2024.2309902)

<details><summary>Notes from the model</summary>

```text
Caserma Marinai, the sailors' barracks of the naval base (register 21, today the Poseidonio), 1929.

What governs each part
* The survey of July 2021 in the Government Gazette (D 433, 25 May 2023): 61.25 m along the quay, wings 15.07 m deep.
* The sheets "Progetto per la costruzione di una Caserma Marinai, Base Navale di Portolago - Lero", facade and second
  floor, 1:100, by the Genio della Marina (Martinoli and Perotti 1999, p. 243). They give the division into wings and a
  centre with a full second storey under the same frieze, the depth of the setback, the projection at the rear, the
  corridor through the middle, and the second floor as the sick bay, with ten beds drawn in two rooms.
* The building as it stands: a frontal photograph (Politecnico di Torino thesis 16504, PDF page 66) measured at
  62.7 px to the metre, three photographs of the end and the front (2010), and p. 243 of the book. They give what
  was really built: single windows in the centre, triple windows in the wings, a pair over the door and on the end walls,
  pointed hoods with cut voussoirs, stepped corbels, channelled ground floor, rock-faced plinth, round stone moulding
  and stone balls at the main door, panelled end doors with a fan of bars, square downpipes, stone steps.

The second storey of the centre. The 1929 sheet and the bird's-eye view of the base from before 1934 (p. 230) both show
it across the whole centre, and the book says the volumes of the project were kept. A small roof storey set back
from the front stands there now. The building was bombed in 1943 and repaired. The storey is rebuilt here in objects named
"Lost • ...", with the windows repeating the rhythm of the floor below (inferred). The present roof storey is in
"Later • Roof storey as it stands", hidden from renders. show_present(True) swaps the two.

Inferred: all colours (white with ochre dressings and green joinery, after the building today), the rear openings, storey
floors, room divisions on the ground floor, every interior finish and all furniture. A signal mast stands before the front in later photographs.

Sheet axes: x runs along the front, east positive, from the middle of the door. y runs inland from the face of the wings. z = 0 is the forecourt.
```

</details>

## Naval hospital · Ospedale della Marina

**Architect:** Not named in the sources used here  
**Dates:** 1935–36  
**Rests on:** The general plan of the base, drawn after 1934, a photograph of the west side, and photographs of 2010 and later that agree with the plan.  
**Inferred:** Every height and window size is scaled from photographs. The left half of the front, the north and east sides and all the wards. The colours indoors follow later paint.  
**Published sources:** [Martinoli and Perotti 1999, p. 262](https://www.byterfly.eu/islandora/object/librib%3A405510/datastream/PDF/content/librib_405510.pdf#page=288)

<details><summary>Notes from the model</summary>

```text
Ospedale della Marina, Gonià (register 20), 1935–36, as built and before the wartime damage.

Sheet axes: x runs along the entrance front, y runs away from it into the court. z = 0 is the ground at the entrance.

What governs each part
- Plan: the general plan of the base "dopo il 1934" (Martinoli and Perotti 1999, PDF 257): four ranges round a court,
  a many-sided bay from the entrance range into the court, a round garden with corner beds, and end pavilions that
  stand forward of the front. Outer sizes follow the mapped footprint used by the island model. The court is 34 x 28 m.
- Entrance front, court fronts, stair hall and floors: photographs of 2010 and later that the catalogue ties to the
  health centre (lakki-70 to lakki-79). The court, round garden and bay in them agree with the plan above, and
  the stair hall has the same three windows as the glazed storey over the porch.
- West side: the photograph in the same book, PDF 288 (stepped blocks, thin dark copings, a banded base,
  a glazed corner over a doorway with a thin canopy, a high strip of small windows).
- "Gardens in the Italian manner" round and inside the court: the text of the same book, scheda 77.
Left out because they came later: cooling units, white plastic frames, the ramp, signs, the lamps in the court.

(inferred) Every height and window size, scaled from the photographs against the 10.7 m entrance bay. The left half of the
front, hidden by trees. The north side, the east side and all wards. The steps under the later ramp. Hedges. Interior
colours follow later paint: ochre dado, white above, oxide red rails.
```

</details>

## Infantry barracks · Caserma Regina

**Architect:** Rodolfo Petracco  
**Dates:** Drawn in 1934. A local historian dates it 1934–36.  
**Rests on:** The drawn elevation and the 1:500 site plan of 1934, and a photograph of the entrance as built.  
**Inferred:** Everything behind the front, the depth of the portal, the rooms and the colours, and the level of the ground, which is worked out from two spot heights on the town plan of 1934. The long side ranges that the plan draws round a football field are not built. The figure of the soldier has not been traced and is not shown.  
**Published sources:** [Martinoli and Perotti 1999, pp. 242–244](https://www.byterfly.eu/islandora/object/librib%3A405510/datastream/PDF/content/librib_405510.pdf#page=268)

<details><summary>Notes from the model</summary>

```text
Caserma Regina (register 24), Rodolfo Petracco's proposal of 1934 for the infantry barracks.

Sheet axes: x runs along the front from the axis of the portal, y runs away from the road. z = 0 is the ground at the front.

What governs each part
- The front: the drawn elevation of 1934 (Martinoli and Perotti 1999, PDF 268), read at 0.0334 m to the pixel. The heights,
  strip windows, slot windows, string lines, portholes, two unequal low ends, roof lights, flagstaff and the letters CASERMA REGINA
  are placed from it. The letters are drawn over the full 10.6 m between the rounded corners and are set slightly closer here. Its left and right sides differ slightly and are kept so.
- The plan: the 1:500 site plan on the same sheet (dated Rodi 1934): low front ranges about 3 m ahead of the main block with rounded
  inner ends, two passages, three rounded bays at the back, end wings with rounded backs, and planted beds in front.
  It gives the 67.5 x 14 m of the mapped building.
- The ground: the town plan of 1934 crosses the whole block with one contour line and gives spot heights of 4.70 and 5.90 m, so it was close to level. The present
  survey rises to 8.5 m at the north end, over trees and later building. The front looks east over a street to the square with the monument to the fallen.
- Portal, steps and rounded corners: the photograph of the building as built (same book, PDF 270). Dark smooth stone in three
  deep bays under one heavy moulded lintel, a broad flight of low steps, two thin bands that wrap the corners.
Not built here: the long side ranges round the football field, which the plan draws as additions.

(inferred) Everything behind the front. The slight setback of the portal between the flanks, 0.85 m. The depth of the portal, 1 m. Window
divisions in the low ranges, where the drawing shows sashes only at the ends. Rear and side windows. Three steps of
14 cm. All rooms and colours: white render, grey-brown rubble base, dark grey stone, near-black iron.
```

</details>

## The naval waterfront · Gonia

**Architect:** Not named in the sources used here  
**Dates:** Several dates. For the great store the sources give 1935 and 1939  
**Rests on:** The official survey of 2021 for the corners of the store, a bird’s-eye view of the base drawn before 1934, modern outlines, and later photographs.  
**Inferred:** All heights, and nearly everything about the ice works beyond its size. The red of the Casa Rossa comes from its name alone. No source shows an interior, so there are plain rooms behind the windows.  
**Published sources:** [Martinoli and Perotti 1999, pp. 228–231](https://www.byterfly.eu/islandora/object/librib%3A405510/datastream/PDF/content/librib_405510.pdf#page=254)

<details><summary>Notes from the model</summary>

```text
The naval base at Gonià: store, customs office, Casa Rossa, ice works and the Mattantou house (register 25 to 29).

Sheet axes: x runs along the main front from its middle, y runs away from it into the building. z = 0 is the ground at the front.

warehouse-25, Il Grande Magazzino, dated 1939 by the Ministry of Culture, and shown half built in a photograph dated 4 November 1935. The plan corners come from the 2021 survey in Government Gazette D 433/2023. The south front follows
  the photograph in Martinoli and Perotti 1999, PDF 257: stepped gable, one lintel raised over the gate, two half-round corbels, tall
  windows, wedge-shaped buttresses under a deep eave. Restored: the full-height gate, since filled in, and the whole roof.
  (inferred) All heights. Its floor is set level with the yard before it, because goods came in from the quay by the gate. Gate leaves. High windows between the buttresses. Steel trusses, ribbed sheets, the cement floor and the crates.
gonia-26, western customs office. Plan size from the mapped roof. The perspective of the base drawn before 1934 (same book, "Veduta prospettica")
  shows the house right of the Casa Rossa with two storeys, three bays, a balcony over the door and a low hipped roof with deep eaves.
  The later parapet is therefore left out. Architraves, string courses, bracketed balcony with its curved rail and louvred
  shutters follow the house as it stands. (inferred) Heights, colours, sides and back.
casarossa-27, officers' guest house, an older mansion taken over by the navy. The same perspective shows arched windows in pairs on the wings,
  a paired arch on to the terrace, a dark base, corner strips, a low hipped roof and a square roof lantern with arches. Four porch arches
  and the plan come from later photographs and the mapped roof. (inferred) Red walls, from the name alone. Heights, roof tiles and back.
iceworks-28, the ice works. A single storey when built: two floors were added in 1978 (atheatileros.com). Plan size and the 3.56 m bay come from
  the present building. (inferred) Everything else: a plain rendered plant with steel windows, a loading platform and a flat canopy.
mattantou-29. Plan size from the mapped roof. Front, many-sided stair tower with three doorways, shuttered windows, ribbed corner strips and
  blue bands from the later photographs and study by G. Dellas (fig. 10). (inferred) Heights, sides, back wing and colours.
No source shows any interior here, so each window has a plain room behind it.
```

</details>

## Sea front · Lungomare

**Architect:** Not named in the sources used here  
**Dates:** In place by about 1940, when it was photographed from the air. The date of building is not known  
**Rests on:** The town plans of 1933 and 1934 and a street plan of the same years, an aerial view of about 1940, seen in two prints, a parade photograph taken from the promenade, the Italian naval chart 372 surveyed in 1924, an Italian map of the island's anti-aircraft defences, a view of the naval quay at Lepida, a present-day photograph of the stone, and the recollection of the author of this study.  
**Inferred:** The size and colour of the stones, which follow the bank there today. The boats, their number and where they lie. How far the first jetty runs, because the print cuts it off. The rocks and sand of the natural shore, whose line comes from the 1924 chart. The cement and the ground behind the quay of the headland.  
**Published sources:** [Journal of Architecture 28 (2023), author’s copy at the Royal College of Art, figs 1, 2, 3 and 7](https://researchonline.rca.ac.uk/5784/)

<details><summary>Notes from the model</summary>

```text
The wall in front of the town had loose stone at its foot. Quays for boats lay on either side of it.

* Both aerial prints show a pale, broken band between wall and water, from opposite the town hall to the second jetty, some 145 m. It is
  about 2.5 to 3.5 m wide, measured on the print against surveyed corners, and is broken by a landing and by the first jetty. West
  of the town hall the wall is bare. Past the second jetty the water is as dark against the wall as it is out in the bay. The two prints are of one exposure, so they count as one witness.
* The parade photograph shows the same bank from the promenade: stone sloping down from the feet of the bollards, pale above and
  dark at the water. It is undated. The cinema stands in it, so it is not earlier than that building.
* Chart 372 gives between 0.1 and 0.8 m of water along the town front, over sand. Nothing larger than a rowing boat could have lain against
  this wall. That would explain the jetties.
* The naval quay at Lepida, photographed in the Italian years, is a clean vertical wall. Deep water and a sheer face went together.
* The naval base has the same kind of wall. The navy's own perspective of before 1934 draws a clean quay in front of the sailors' barracks
  with boats lying against it (Martinoli and Perotti 1999, pp. 230-231).
* The author of this study, who knows the harbour, remembers no rock along the front of the sailors' barracks, round the head or for a
  way east of it, and grey rock in front of the town only. The prints agree with that. The model has stone from opposite the town hall
  to the second jetty and sheer wall everywhere else.

No written source found so far mentions the stone or says when it was put there.

The headland east of the town, where the marina is today:

* The wall goes on past the school and straight down the west side of the headland to a squared-off end. Three Italian plans draw it so.
  The street plan "Strade, I lotto" (Hughes and Issaias) gives the whole outline: straight wall, square end, then a ragged natural shore.
  The town plan of 1933 (Martinoli and Perotti 1999, p. 263), fitted to the shop blocks to within 2 to 6 m, has the wall about 80 m long
  here, and natural shore from its corner eastwards. The plan of 1934 (p. 264), fitted to within 7 m, carries the promenade wall south
  off the edge of the sheet. The end of the headland today has the same shape, within about 20 m, and the model follows it.
* None of these plans has a marina, a breakwater or a boatyard. Nor does the wartime map of the anti-aircraft batteries, which marks what
  was in the harbour. So all three are left out, and the shore goes back to the line of 1924: open water, rock along the south side of the
  corner and sand at its head.
* (inferred) The profile of the natural shore, its boulders and their weathering. The cement strip along the headland, about 9 m wide as at the
  naval base, and the trodden ground behind it. When the headland wall was finished is not known: the plans show what was meant.
```

</details>

## Officers’ villas · Ville per gli ufficiali

**Architect:** Rodolfo Petracco, by attribution  
**Dates:** Drawings of 1935  
**Rests on:** The 1:100 sheets of the state housing institute, INCIS, with plans, elevations and sections, and its 1:200 sheet of fences, gates, paths and levels.  
**Inferred:** Paint, furniture, curtains, fences and flower beds throughout, and small gaps between the sheets.  
**Published sources:** [Martinoli and Perotti 1999, pp. 234–235](https://www.byterfly.eu/islandora/object/librib%3A405510/datastream/PDF/content/librib_405510.pdf#page=260)

<details><summary>Notes from the model</summary>

```text
The four officers' villas on viale del Re, from the INCIS sheets of 1935 (R. Petracco).

villa-01 is type A.1 on the corner of piazza Roma, villa-02 type B, villa-03 type A and villa-04 type B.1.
The 1:100 sheets give plans, elevations and sections. INCIS sheet 28 (1:200) gives fences, gates, paths, steps and
levels. Martinoli and Perotti 1999, pp. 234-237, quote the contract: concrete frame and stone infill in cement mortar,
"graniglia lavorata" (cast terrazzo) for steps, thresholds and sills, plain limewash indoors, and no wallpaper, stucco,
majolica or varnish. Their photograph of type A.1 shows the thin coping, the canopy and the window surrounds.

In each frame the street is towards -y. Types B and B.1 start at x = 0 on the left end, type A uses the plan's own
corner, and type A.1 starts at the centre of the 8.80 m arc. Values marked (inferred) fill gaps in those sheets.
Paint colours, furniture, fences, curtains and the layout of beds are inferred everywhere.

Type A is built from the sizes written on its sheet, room by room: two flats side by side, the living rooms 4.00 m
high in the clear and the back rooms 3.40 m. The sheet writes 3.80 for the first, which does not agree with its own
levels (floor +0.60, ceiling +4.60). The ground behind the house lies 1.20 m lower than the avenue. The doors have
three panels, after the sheet of June 1935. The fittings of the northern flat, one by one, with what each rests on,
are in film/site/review/inferred.md.

This module also holds the parts shared by palazzine.py and workers.py.
```

</details>

## Flats for non-commissioned officers · Palazzine per sottufficiali

**Architect:** Armando Bernabiti, suggested by Martinoli and Perotti  
**Dates:** Drawings of 1935–36  
**Rests on:** INCIS sheet 29, which places all six blocks, and separate plans and elevations at 1:100 for types 1.2, 1.3 and 3.  
**Inferred:** Types 1 and 1.1 survive only as outlines, so their windows, heights and rooms are borrowed from type 1.3. No drawing of the front of type 3 is known; one of type 3.1 turned up on 2 January 2027 (O0875) and the model doesn't follow it yet. It follows the plan and one photograph. Colours, blinds and washing lines are ours.  
**Published sources:** [Martinoli and Perotti 1999, pp. 236–237](https://www.byterfly.eu/islandora/object/librib%3A405510/datastream/PDF/content/librib_405510.pdf#page=262)

<details><summary>Notes from the model</summary>

```text
The six blocks of flats for non-commissioned officers and their families, from the INCIS sheets of 1935-36.

INCIS sheet 29 (site plan, "Gruppo Case Sottoufficiali") names the type of each block:
  05 is type 1.2, 06 type 3, 07 type 1.1, 08 type 3.1, 09 type 1 and 10 type 1.3.
This corrects the register, which has 1, 3, 1.3, 3, 1 and 1.
Each block holds four flats on two floors, reached at the first floor by outside stairs. Outer walls are 0.40 m.
Types 1.2, 1.3 and 3 follow their own 1:100 plans and elevations. Types 1 and 1.1 survive only as outlines on
sheet 29: rounded front corners, a wide projecting centre and a recessed back. Heights and rooms come from type 1.3
(inferred). Two photographs of blocks with that outline give the rest. One on travel.gr (M. Spanos, 2021) shows the street
front: the paired window on the centre line, half-round ochre frames, the roof slab over the balcony, two rails, brown
timber blinds, pale green joinery and the fence. One on sah.org (A. Elfallah, 2025, fig. 25) shows the side: a straight
stair from the back up to the balcony, the upper flat's glazed door at its head, and a round window on each floor.
The same colours are used on the other blocks (inferred). Type 3.1 is set out as type 3 (inferred).
No front elevation of type 3 is known. Its front follows the plan and a photograph in Martinoli and Perotti 1999.
That photograph also shows the street fence: precast slats between square piers on a low wall.
Colours, blinds, furniture, beds, washing lines and all widths of the central front windows of type 3 are inferred.
```

</details>

## Workers’ houses · Case operaie

**Architect:** Not named in the sources used here  
**Dates:** Designed 1938–39  
**Rests on:** The site plan, which names the type of each block, 1:100 sheets for types 2 and A, and a sheet of details.  
**Inferred:** The sheet for type 1 is cut off at the front, so its front rooms and steps come from the elevation and section. The exact red, the pale trim, the fences, paths, furniture and washing.  
**Published sources:** [Martinoli and Perotti 1999, p. 233](https://www.byterfly.eu/islandora/object/librib%3A405510/datastream/PDF/content/librib_405510.pdf#page=259); [Raspollini 2019/20, Politecnico di Torino](https://webthesis.biblio.polito.it/16504/)

<details><summary>Notes from the model</summary>

```text
The five blocks of workers' flats at the west end of the town, "case economiche", designed in 1938-39.

The site plan (thesis p. 42) names the types: 11 is type 1, 12 and 15 are type A, 13 and 14 are type 2.
Types 2 and A follow their own 1:100 sheets. Type 1 follows the sheet "Casa tipo 1", which the thesis prints among
the officers' housing on p. 46. Its heights, windows and parapets are those of the workers' sheets, and the sheet
of details (p. 43) covers "case tipo 1, 2 e A". Its plan is cut off at the front, so the front rooms and the steps
come from the elevation and section (inferred).
Each block has four flats. Outside stairs with solid guards lead to the two on the first floor. The detail sheet
gives windows of 1.00 by 1.60 m, sills 0.97 m above the floor, doors 1.30 m wide with a barred light above, panelled
at the entrances and glazed at the balconies, and balcony parapets 0.10 m thick.
Martinoli and Perotti 1999, p. 233, describe reddish render, few openings and masonry parapets in place of rails.
The exact red, the pale trim, joinery and blind colours, furniture, fences, paths, beds and washing are inferred.
```

</details>

## Hall of the Fascist youth organisation · Casa del Balilla

**Architect:** Armando Bernabiti  
**Dates:** 1933, altered 1939  
**Rests on:** One perspective drawing of 1933 for the front, and an aerial view of about 1938 for the size, the roofs and the back. The two agree.  
**Inferred:** The rooms, the colours and the side towards the school. Lengths read off the aerial are good to about 0.4 m. The drawing has a fascio at the corner, and this shows a plain banded shaft.  
**Published sources:** [Martinoli and Perotti 1999, p. 232](https://www.byterfly.eu/islandora/object/librib%3A405510/datastream/PDF/content/librib_405510.pdf#page=258)

<details><summary>Notes from the model</summary>

```text
The Portolago that was lost or never built: a layer that can be switched off.

Objects whose names begin "Lost • " stood and are gone. Objects whose names begin "Unbuilt • " were only drawn.
All pages are from Martinoli and Perotti, Architettura coloniale italiana nel Dodecaneso 1912-1943 (1999).

club (X4), Villa Apostolidi, Circolo degli ufficiali della Marina. Destroyed 1943.
* The sheet "Palazzina Circolo Ufficiali R. Marina, Lero, prospetto laterale, scala 1/100", p. 252, governs the long side: raised
  stone base, stair at the end, three different loggias, quoins, blank panels, tiled hip with a smaller hip, mast, and the low
  hall with five arched doors. The print has no scale bar. It is read at 0.05 m to the pixel on a page 1,043 pixels wide.
* The text of p. 252 gives the garden of geometric paths and beds, the tennis court and the tiled roof. The local history blog
  Atheati Leros gives the round landing, the large glazed doors, different on each floor, and the hall of five doors beside the house.
  The book calls the hall a proposal. The blog says it stood. The hall is a separate object, "Lost • Hall ...".
* The position is the hypothesis in data/atlas/lost-sites.geojson, not a survey.
* (inferred) Heading, level, the whole depth, the second long side as a repeat of the first, both ends, all colours, the plan of
  the garden, the position of the court, the radius of the landing.

ginnasio (U1), secondary school, attributed to Bernabiti, 1938, never built.
* The street front and plan at 1:100, p. 257, and the rear and two flanks, p. 256, govern. Written sizes: 28.50 to the end of the
  hall, 3.40 for the round end of the refectory, 14.30 and 13.70 across, classrooms 7.00 by 5.00, walls 0.40.
* Heights are read from the elevation against the 28.50 m: base 0.85, low roof 5.75, high roof 8.95 (inferred to 10 cm).
* Shown in bare white plaster with no paint and no glass. The position is not claimed: no source gives a site.

balilla (D3), Casa del Balilla, Bernabiti, 1933. Pulled down after 1947.
* The perspective "La Casa del Balilla a Lero (Egeo)", p. 232, governs: three stilted arches with spouts between them, a rounded
  room beside them, a tall hall with a glazed corner, the mast and the words OPERA NAZIONALE BALILLA E.F. XI.
* The drawing shows a fascio in two-coloured terrazzo on the corner. Here it is a plain banded shaft with no axe.
* The aerial of about 1938 shows its back. Solved with the survey camera it gives a hall 17.2 by 9.0 m and about 9.3 m high, with
  the vault of one arch, 2.9 m wide, running past its north end, a round-ended room 5 m deep, a lower part and a two-bay loggia
  with a terrace behind (all to about 0.4 m). The hall is longer against its arches than the drawing makes it.
* Porch depth, doors, colours and rooms are inferred.

airmen (U2), Di Fausto, 1923, never built: "Palazzina del Comando" and "Casa Ufficiali", p. 229.
* The two facades at 1:50 and the plans at 1:100 govern. The facades are read against the bay widths (inferred to 10 cm).
* Shown in bare white plaster with no glass. They were drawn for Lepida, across the bay. The position here is not claimed.
```

</details>

## Naval officers’ club, Villa Apostolidi · Circolo degli ufficiali della Marina

**Architect:** Not named in the sources used here  
**Dates:** An older house, extended on paper after 1933, destroyed in 1943  
**Rests on:** One side elevation at 1:100. The book also describes a garden of geometric paths and beds, and a tennis court.  
**Inferred:** The whole depth, the other long side, which repeats the drawn one, both ends, the colours and the layout of the garden. Whether the wing was ever built.  
**Published sources:** [Martinoli and Perotti 1999, p. 252](https://www.byterfly.eu/islandora/object/librib%3A405510/datastream/PDF/content/librib_405510.pdf#page=278); [Αθέατη Λέρος](https://atheatileros.com/italike-leskhe-axiomatikon)

Notes from the model are under Casa del Balilla: the lost and unbuilt designs share one file.

## Secondary school · Ginnasio

**Architect:** Armando Bernabiti, by attribution  
**Dates:** Designed 1938  
**Rests on:** The plan and the four fronts at 1:100, with some of the sizes written on.  
**Inferred:** The heights, which are read off the elevations. No source names the site. The building is shown in bare white plaster, without glass or paint.  
**Published sources:** [Martinoli and Perotti 1999, pp. 256–257](https://www.byterfly.eu/islandora/object/librib%3A405510/datastream/PDF/content/librib_405510.pdf#page=282)

Notes from the model are under Casa del Balilla: the lost and unbuilt designs share one file.

## Buildings for the airmen · Lepida

**Architect:** Florestano Di Fausto, by attribution  
**Dates:** 1923  
**Rests on:** Two elevations at 1:50 and plans at 1:100, as printed in the book.  
**Inferred:** The conversion to metres, the backs and the roofs. Both buildings are shown in bare white plaster, without glass, and on open ground, because no exact site is known.  
**Published sources:** [Martinoli and Perotti 1999, pp. 228–229](https://www.byterfly.eu/islandora/object/librib%3A405510/datastream/PDF/content/librib_405510.pdf#page=254)

Notes from the model are under Casa del Balilla: the lost and unbuilt designs share one file.
