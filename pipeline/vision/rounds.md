# Rounds

What the renderer should make next, newest first. `SECOND_MACHINE.md` says how.

## Quality comes before everything

The owner has asked for the highest quality that can be had, however long it takes. For the finished pictures that means:

- Photographs: `scale=2 samples=1024`. That is 3840 × 2160.
- Everything that moves: `scale=2 dense=2 samples=512`.
- From this commit the noise limit in `shoot.py` falls as the samples rise, and light is followed through more bounces from 512 samples up. Before it, more samples made almost no difference. Pictures at 128 samples come out as they did.
- Look at every finished picture at full size, beside a photograph of a real place like it. If it would not pass as a photograph, say why and make it again once the cause has been put right. No picture goes on the page only because it is finished.
- If memory or time makes a setting impossible, say so with the figures. Do not lower it quietly.

Do not start the finished pictures yet. The faults of the first round come first, and a line here will say when the town is ready.

## 1. Now: level ground, the headland, the hedges and the bicycles

Your notes on the first 78 pictures were right, and most of them are answered here. Pull and build the town again as in section 5 of `SECOND_MACHINE.md`. The ground itself has changed, so the far hills must be shaped again too: build, run the `hills.py` command that the first build names, then build a second time. What has changed:

- **The ground meets the buildings.** The Caserma Regina and its block are level with the street, as the town plan of 1934 shows. The naval store comes down to its yard. The barracks forecourt is level behind as well as in front. Every outer wall and forecourt now goes down to the pavement or the earth beside it, so nothing should hang. Steep banks are laid back to about 29 degrees, which ends the stretched earth in front of the Casa Rossa.
- **The headland by the school** is a sheer quay with a square end, and the shore beyond it is natural rock and sand, as three Italian plans draw it. The modern marina, breakwater and boatyard are gone. The green sheet on the water, the slabs along the far shore and the trees standing in the sea should have gone with them.
- **Hedges** are leaves over a dark heart, clipped round at the corners, where they were black boxes.
- **Bicycles** stand as they do in life: front wheel turned, leaning on a side stand or against something.
- **Kerbs** are a shade darker, and the slit between kerbstone and footpath is closed.
- **Scanned surfaces laid at an angle** were being skewed as well as turned, in gravel, earth, plaster and stone all over the town. They now turn without stretching. Gravel on a bank should look like gravel. If you see streaks anywhere, it is something else, so please report it.
- `farm.py` measures every picture for perfectly black points, which is how the black hills showed themselves. Over 0.1 per cent it takes the picture again, and after a second failure it stops that picture and says so. If your own guard is still in your copy of `farm.py` or `shoot.py`, put it aside before you pull and use this one, or say in your report why yours is better.

Move these to `old/` and make them again at first round settings (`samples=128`), because `farm.py` keeps what is finished:

- views of `regina`, `hospital`, `barracks`, `warehouse`, `casarossa`, `gonia`, `mattantou`, `club`, `airmen`, `querini`, and `palazzina-06`, `market-1-tower`, `customs-corner`, `school-sea`
- stills `lago-03`, `lago-04`, `lago-05`, `lago-10`, `lago-20`, `lago-33`, `lago-39` and `lago-42`

```bash
bl/bin/python repo/pipeline/vision/farm.py town/town.blend out photos views samples=128
```

Then go on with `alive walks film views` as before. Those are needed to find faults in motion, whatever the still pictures look like.

Look hardest at: the foot of every wall, the join between kerb and forecourt, the headland from the water and from the air, the natural shore east of it, and hedges close to.

Still being put right here, so no need to report again: flat church stone, plain roads and roofs, hard bedding and burning lamps in the dormitory, hair-like marks on the plaster of the market, goods without labels, smooth lemons, crates and sandbags all alike, and the empty lower half of `lago-36`.

**Coming next:** thirteen places elsewhere on the island, each a small scene of its own, for the part of the page called "The rest of Leros". A line here will say when they are ready.
