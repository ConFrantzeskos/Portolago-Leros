# Light and colour

Every picture and every clip is checked against this sheet before anybody judges it by eye. The numbers come from genuine photographs: 70 in high sun, 11 in low sun, 8 at dusk, 14 in shade, 9 at night and 41 of rooms by day, most of the outdoor ones of Leros, the rest of white towns and modern buildings in the same sun. The rooms are the naval hospital's and 34 ordinary ones from Google's open list of photographs. Three in the blue half hour are too few, so that range is wide and provisional. The photographs stay private where they are private. Only the numbers are here, in [light.json](light.json).

```bash
python3 pipeline/vision/lightcheck.py high picture.jpg white_sun=.42,.31 pave_sun=.60,.85 pave_shade=.30,.90
```

The first word is the light. Then come pictures and, if you like, places on them in fractions of width and height, with the name of the material there. `PASSES` means that it does nothing that photographs don't do. It does not mean that the picture is good.

**BACK** means three measures outside, or one that carries a star. Find the cause and mend it in the light, the exposure or the material. Never bend the finished picture into the range with a filter.

## The seven lights

| Name | When | What it must look like |
|---|---|---|
| `high` | sun over 45° | hard, clear, nearly without colour. White walls bright but not burnt. Sky a third to a half as bright as a white wall, two thirds blue. Shadows with sharp edges at a hand's distance, softer at the roof's |
| `day` | sun at 20 to 45° | as above, longer shadows, whites a touch warmer. Judge it by `high` |
| `low` | sun at 3 to 20° | walls and hills in the sun warm, everything in shade cool. The two together make the hour. A warm filter over the whole picture is wrong |
| `dusk` | sun just gone, no lamps | soft, pale, no shadows. Sky as bright as a white wall. Little colour |
| `blue` | 20 to 40 minutes after sunset | sky deep blue and still lit, lamps warm, the two about level. An eighth to a quarter of the picture nearly black |
| `night` | after that | a fifth to two thirds nearly black. Small naked lights that burn out, warm walls near them, dark sea, and a sky that is dark but not dead black |
| `shade` | under an arcade or a pergola, looking out | near things quiet, the outside bright but still drawn |
| `room` | indoors by day | light from the windows, cream walls that carry it deep into the room, a garden that you can still make out through the glass |

## The numbers that matter most

Brightness is linear, 0 to 1. Red and blue are measured against green in the finished picture.

| By day, sun high | Brightness | Red | Blue |
|---|---|---|---|
| White limewash in the sun | .42–.85 | .96–1.09 | .83–1.06 |
| Pale cement in the sun | .44–.82 | 1.00–1.13 | .83–1.00 |
| Open sky, well above the roofs | .10–.42 | .55–.82 | 1.28–1.70 |
| Leaves in the sun | .09–.24 | .82–1.00 | .55–.95 |
| Shade under the open sky | .02–.40 | .90–1.06 | **.95–1.24, cool** |
| Shade under a roof, lit back from walls and floor | .03–.36 | **1.00–1.20, warm** | .80–.98 |

- **Shade is .07 to .31 of the sun on the same material.** Near .08 in a deep arcade, near .15 beside a house, near .3 where half the sky is open. In low sun .04 to .27.
- **Sky against a white wall in the sun: .17 to .82 under a clear sky, half of all photographs between .27 and .55.** At 1.0 a white town looks grey. This was our worst fault until 26 December.
- **In low sun** sunlit walls stand at red 1.06–1.26 and blue .48–.86, hills at red 1.10–1.45, and the shade beside them at blue 1.05–1.24.
- **At night** a wall under a lamp runs from pale straw to deep gold (red 1.03–1.60, blue .22–.95), and lamps of the same street differ. Kitchens are cooler than tables. One colour everywhere is the mark of a computer.
- **The richest quarter of an hour of the blue** has a sky near (15,55,125) and lamplit plaster near (166,111,65), and it is the most colourful light there is: .7 and more over the whole picture. No other light comes near it.
- **Black:** a daylight picture holds up to a seventh of nearly black, most hold about a fiftieth. None at all looks like fog, and more looks like a stage.
- **Burnt white:** next to none by day. At night only the lamps themselves, at most a hundredth of the picture.

## How ours is made, and what not to touch

- The sun's height and bearing follow the day, the hour and 37.13° N. Its strength against the sky follows the standard clear-sky model, its colour the depth of air it crosses. `light.py` does this. Nobody sets a sun by hand.
- The visible sky is the photographed one, seen through the air of the coast: `light.seen()` and `light.SEA`. Leave it. The photographs behind `blue`, `clear`, `high` and `blue soft` were taken on the Highveld of South Africa, some 1,400 m up, in thin air. Looking away from the sun, their blue printed at 2.8 to 4.4 of green, darker and more navy than any genuine picture we hold. A clear sky worked out for sea level has 1.6 to 2.1 there, and ninety photographs of Leros and Rhodes have 1.75 in the middle and stay under 3.0 nineteen times in twenty. So the camera now sees a little less of the colour and a pale blue veil over it (26 December). What lights the ground has not changed. **A navy sky over a white building is a fault: send it back.**
- **Beside a low sun the sky is gold, not white or blue.** A clear sky worked out from the physics of the air, with the sun at 5°, has red at 1.3 and blue at .55 of green next to the sun, red 1.05 and blue .8 at 20° from it, and is blue again (red .75, blue 1.15) from 60° on. The photograph behind `clear low` had none of that, so `light.RIGHT` puts it back, into the haze on the hills as well (26 December). `marsh` is the same photograph untouched and belongs to `lago-02` alone.
- The film curve in `develop.py` stays as it is. Outdoors, exposure is set for each view (`trim`, in stops). That is the only knob for brightness.
- The camera is set for daylight from morning to evening. Warm evenings and cool shade are true, and nobody corrects them away.
- **Rooms by day are the exception, and `develop.room()` prints them.** Sun on a terracotta floor turns a cream room orange, and an exposure set for the patch of sun leaves the rest in the dark: our rooms were twice as warm in the shadows as photographs are. So the balance is set on the walls, the exposure on the palest of them, and the window is held back by a third, as two exposures laid over each other would do. Ordinary photographs of rooms burn up to a ninth of the picture out at the window. Ours may burn a twenty-fifth. The farm and the page both do it by themselves, wherever the picture is indoors and the sun is up. `trim` has no say there. A film does it too: `reel.prints()` reads the light twice a second along the walk and glides from one reading to the next, so a camera that comes in from the sun settles as an eye does. The balance is taken from the paler surfaces of the room, and anything bluer than neutral is left out: a blue cloth in the sun, or the sky in the window, says nothing about the colour of the walls.
- No grain, no vignette, no glow painted on. Hero pictures are clean.
- Spring and early summer sun, at the hour that suits the building, comes first. The day and the hour stand with every view in the code, and they must be possible: a north front gets no sun at noon.
- Unreal gets the same sun, the same sky, and is held to the same sheet.

## Clips

Check the first, the middle and the last frame. With the camera still, the middle tone stays within one step in 255 from frame to frame: nothing flickers. When the camera leaves the shade, the exposure follows as an eye would, over half a second to two seconds.
