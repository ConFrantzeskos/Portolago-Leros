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

## 1. Now: the quay in front of the barracks

Pull, and build the town again as in section 5. What has changed:

- The sea wall in front of the sailors' barracks, round the head and east as far as the town hall is now a sheer quay with deep water at its foot. Loose rock begins opposite the town hall and ends at the second jetty.
- `alive/scenes/` was missing from the repository, so nothing that moves by itself could be made. It is there now.
- `farm.py` counts what failed and says so at the end, tries a shot by its name again, and rebuilds a developed picture that is missing. `cut.py` stops at a clip that is too short or missing.

Then make these again, first round settings, and move the old ones to `old/`:

```bash
bl/bin/python repo/pipeline/vision/farm.py town/town.blend out photos views samples=128
```

`farm.py` keeps what is finished, so move these out of the way first: every view of `barracks`, `warehouse`, `casarossa`, `gonia` and `club`, and the stills `lago-04`, `lago-05`, `lago-20`, `lago-33`, `lago-39` and `lago-42`.

After that, go on with `alive walks film views` as before. Those are needed to find faults in motion, whatever the still pictures look like.

Faults in the first photographs that are being put right here, so there is no need to report them again: the bank of earth in front of the Caserma Regina, the dark slabs and the green sheet on the far shore of `lago-42`, hard bedding and burning lamps in the dormitory, hair-like marks on the plaster of the market, flat church stone, plain roads and roofs, kerbs too white, goods without labels, and smooth lemons.
