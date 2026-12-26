# A North in two engines

Run from the root of the review clone on the Mac. Use a fresh folder for a changed export. The last argument of the first command is a read-only directory of existing textures and prepared skies. The export stops if its sky is missing.

```sh
here="$PWD/film/site/review/ideas/a-north"
export ANORTH="$PWD/work/an-21" ANORTH_TRIAL=ANorth_B
../bl/bin/python -B "$here/export.py" "$ANORTH" ../repo/work/vision/assets
../bl/bin/python -B "$here/proof.py" "$ANORTH" --samples 48 --threads 5
../bl/bin/python -B "$here/proof.py" "$ANORTH" --samples 48 --threads 3 --width 1280 --views cloth
bash ../tools/ue/run.sh "$ANORTH/engine.log" "$here/engine.py" -nullrhi -nosound
bash ../tools/ue/run.sh "$ANORTH/queue.log" "$here/presets.py" -nullrhi -nosound
python3 "$here/draw.py" "$ANORTH" an_living traced
python3 "$here/draw.py" "$ANORTH" an_porch traced
../bl/bin/python -B "$here/pair.py" "$ANORTH" living
../bl/bin/python -B "$here/pair.py" "$ANORTH" porch
```

The two draw commands each require a free turn. They check the running farm and claim the marker exclusively. Keep the EXRs local. Their headers identify the machine and user. The other mode is `lumen`. The two cameras share the shifted 36 × 20.25 mm film gate and the sun at 08:15 on 21 March 1939. The two renderers use different sky and material models.

The geometry comes from the north flat's whole building. We keep the surveyed rotation, subtract the site translation, export each distinct mesh once and preserve the actor labels in the level. The JSON pairs the names and gives check points in pixels at 1920 × 1080. `cloth.patch` applies to private copies of villas.py and sets.py before either version is made. It removes a second cloth from the radio set, joins the tablecloth around the corners and carries the extra diagonal length into folds. Its cut and fall are choices for the model.

The levels in ANorth_B reuse the unchanged meshes in ANorth. The optional local previous.json maps mesh keys to digests of the original GLBs. Subsequent runs use paths based on content. Both a level and its sequence must exist for a repeat to reuse them. For a different build set ANORTH_TRIAL to a fresh name for all Unreal steps. The presets script updates the sky resolution and light limit in those two levels.

[Table detail](../../pictures/a-north/unreal/table.jpg) from Cycles, 36 mm. The bend at the edge has a radius of 4 mm. A close view exposed two cloths at different heights and a rippled seam. The export checks the source paths, the vertices in the corner and the absence of linen in the radio set. The crease heights, the length of the drop and the spacing of the pleats are estimates.
