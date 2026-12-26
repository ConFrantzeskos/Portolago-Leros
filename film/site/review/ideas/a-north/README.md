# A North in two engines

Run from the root of the review clone on the Mac. Use a fresh folder for a changed export. The last argument of the first command is a read-only directory of existing textures and prepared skies. The export stops if its sky is missing.

```sh
here="$PWD/film/site/review/ideas/a-north"
export ANORTH="$PWD/work/an-89"
../bl/bin/python -B "$here/export.py" "$ANORTH" ../repo/work/vision/assets
../bl/bin/python -B "$here/proof.py" "$ANORTH" --samples 48 --threads 5
bash ../tools/ue/run.sh "$ANORTH/engine.log" "$here/engine.py" -nullrhi -nosound
bash ../tools/ue/run.sh "$ANORTH/queue.log" "$here/queue.py" -nullrhi -nosound
python3 "$here/draw.py" "$ANORTH" an_living traced
python3 "$here/draw.py" "$ANORTH" an_porch traced
```

The last two commands each require a free turn. They check the running farm and claim the marker exclusively. Keep the EXRs local. Their headers identify the machine and user. The other mode is `lumen`. The two cameras share the shifted 36 × 20.25 mm film gate and the sun at 08:15 on 21 March 1939. The two renderers use different sky and material models.

The geometry comes from the north flat's whole building. We keep the surveyed rotation, subtract the site translation, export each distinct mesh once and preserve the actor labels in the level. The JSON pairs the names and gives check points in pixels at 1920 × 1080. `cloth.patch` applies to a private copy of villas.py before either version is made. It joins the tablecloth around the corners and carries the extra diagonal length into folds. Its cut and fall are choices for the model.

The first import reused unchanged assets from an interrupted build. Its optional local `previous.json` maps mesh keys to digests of those original GLBs. Subsequent runs without that file use content-specific paths. Both a level and its sequence must exist for a repeat to reuse them. For a different build set `ANORTH_TRIAL` to a new name such as `ANorth_B` for all three Unreal steps.
