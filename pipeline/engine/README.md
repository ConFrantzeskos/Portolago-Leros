# The engine: what to use, and when

Built by Antigravity at the owner's request ([its report](../../film/site/review/evidence/engine-best-practice-antigravity.md)), read line by line, mended and merged by the builder on 29 December 2026. The canon, the workbench and the standards stay what they were. These tools serve them.

| When | Command | What it tells you, and what it doesn't |
|---|---|---|
| Before every push | `make check`, or once `make hook` | Tables, settings, catalogue, home-folder paths, pictures in the wrong place. Private names only where the list lies in `work/private-words.txt`, which git ignores. It says so when the list is missing |
| After a change to code | `make test BPY_PYTHON=…` with a Python that has `.[analysis,dev]` | Ten tests with planted faults |
| Finding a photographer | `photogrammetry.py fit ties.json [--distortion]` | The same answer as `bench.py fit`, and besides: the lens's bend, a margin for every figure, the ties under suspicion, and any single tie that moves the camera by more than a metre. **It drops no tie.** Look at the print again and decide |
| From a pixel to the ground | `photogrammetry.py ray <camera> x y z` | `reading_error_m` is the slip of the finger alone. The camera's own margin comes on top |
| Before a town or a shell goes to the judge | `mesh_audit.py blend <file> [--prefix name] [--ground pattern]` | Feet in the air with the points that hang loose, broken meshes, thin sheets, colours too bright. Twenty seconds for 2,256 objects. A piece more than a metre up is listed and not judged. If it says NO GROUND IN THIS FILE, no foot was checked. **It takes nobody's look away** |
| Before a search on the web | `python3 research/index.py query "words" [--kind photograph]` | All three desks and the dossiers in one go. It builds itself anew when a table has changed. `catalogue.py find` still works |
| On the M5, for everything that uses the graphics chip | `gpu_queue.py run --owner unreal --job "…" -- <command>`; `gpu_queue.py status` | One lock for all clones in the folder. Blender's queue takes it picture by picture on its own |
| Several houses together, without the whole town | `scene_graph.py build customs cinema --out work/modular` | Linked houses and a USD stage. `out_of_date_in_town` names houses built from older code. The Mercato still comes from `town.py` alone |
| For somebody with a map program | `make gpkg` | The canon as a GeoPackage, also in the Greek grid |
| Who has pushed, who came first | `coordination.py board`, `watch`, `verify-blind` | `verify-blind` shows who was second. It can't prove that a judge saw nothing |

## What the reading found

Ten of ten tests passed on Antigravity's machine, but the run on GitHub had failed in both halves. These are mended, and each has a test unless it says otherwise:

1. The package couldn't be installed from a fresh copy, so GitHub never reached the tests.
2. The checker printed what it found into a public log. Now it gives file and line.
3. Each clone had a lock of its own, so Blender and Unreal would never have met at it. The renderer and Codex found the same on the Mac before this page was out, and the place of the lock is theirs. And a wrapper that was killed freed the chip while its drawing went on.
4. A house 1.5 m above the ground passed, and so did a wall 15 cm up with "garden" in its name. A column of the Mercato counted as ground, because its name has "street" in it. Then, on a real town of 2,256 objects, it named 151 floating pieces, most of them chairs and walls that stand on a floor or in a plinth. It now asks whether another piece carries the foot, and by the villas and the customs house six are left. Tried on a planted scene in Blender, not in the ten tests.
5. "Blind, proven" was also the answer to a file name that doesn't exist.
6. A house came out of the cache unchanged when something it imports had changed.
7. The library's index kept answering from the day it was built, and broke on `dell'albergo`, `sea-wall` and `O0616/X0016`.
8. The first guess of the focal length could throw suspicion on good ties, and the shape of an uneven scan was dropped. No test of its own.
9. The rotation of the logs was a plan with nothing to carry it out.
