# What became quicker on the render Mac

29 December 2026 · [Shared tools](../../../../pipeline/engine/README.md) · [Balilla](balilla-built-29.md) · [San Francesco](church-neighbours-29.md)

## Looking things up

Same machine and Python 3.12, catalogue of 1,721 entries and a current SQLite index. Median milliseconds per search. The first pair alternates 24 calls to each method with the interpreter already running. The last pair alternates nine new processes per command and discards their printed output. These are working measurements while the project was active.

| Term | Matching catalogue IDs | Read CSVs and look up | Query index | Old command | New command |
|---|---:|---:|---:|---:|---:|
| Balilla | 16 | 6.19 | 1.26 | 31.88 | 34.13 |
| Querini | 14 | 6.32 | 1.12 | 30.00 | 32.00 |
| Francesco | 18 | 6.06 | 1.30 | 28.96 | 29.75 |
| Mercato | 15 | 6.52 | 1.09 | 29.99 | 30.97 |
| O0616 | 1 | 5.91 | 0.68 | 27.80 | 29.17 |

The two methods returned the same sets of catalogue IDs for these five terms. The old method reloads `research.catalogue.records()` and searches the lowercased fields by substring as in `catalogue.py find`. The new method calls `research.index.query_index(term, limit=10000)`, ranking hits and searching the 24 dossiers too. The command comparison used `catalogue.py find TERM` and `index.py query TERM --limit 10000`. Substrings and indexed words can give different results on other terms. This measures the cost of repeated searches including opening the underlying files. A program that already holds the CSV rows in memory has a different cost.

The index is useful for finding likely copies. With a six-bit threshold dHash found six candidate pairs among 81 images here. O0616 and X0016 are 18 bits apart. We know from [the matched details](church-prints-29.md) that they are versions of one photograph.

## Building and checking

I ran the same command twice in an empty output directory, keeping the results for the second run. The first process took **2.61 seconds** including 1.93 seconds to build the Balilla. The second took **0.65 seconds**, reported a cache hit and left the 21,042,420-byte asset's timestamp unchanged. Both runs included starting Blender's Python and saving the little file linking the asset. One pair on a warm machine is indicative. The cached run still does work.

```sh
python3 pipeline/engine/gpu_queue.py run --owner blender --job balilla -- ../bl/bin/python -B -u pipeline/engine/scene_graph.py build balilla --out work/balilla-time --no-usd
```

The final bare town with that house in place took **11 min 29 s** from the start of its log to its save, 2,223 objects. Two earlier bare builds took 11 min 44 s and 11 min 24 s. These are different revisions. Their spread gives no evidence of a material change in whole-town speed. Building a single house was already possible in the old workbench. The new saving is the ability to reuse unchanged files in a linked scene. A roof seen against another house and a foot on a sloping pavement still need the neighbours.

The [audit](balilla-audit-29.csv) exposed 281 edges where more than two faces met in two early builds of the Balilla. I corrected the joins and both flights. The remaining four contact warnings are for pieces above the basement sills. The audit groups vertices by object. A single object can contain a dozen separate walls at different heights, so a check of the lowest vertices can overlook a gap under one higher wall. Keep a view along each wall.

The camera solver gives an error for withheld points and a separate estimate of how much any one mark matters. For fig. 202 the extra lens terms moved the camera 1.27 m for a gain of 0.057 px on the withheld coordinates. For the avenue they made the withheld fit worse for both readers. Both results argue for keeping the simpler lens.

## Sharing the chip

The renderer and Codex each found that a file inside either clone could never protect both. The merged queue at 97c51cf looks for the Unreal project beside the clones. It chooses a single `work/gpu.lock` in their parent. A running job holds that file open. Check `gpu_queue.py status` from each checkout after the renderer updates. Starting a program without the queue still bypasses the lock. Rebuilding a town and rendering a finished frame are different jobs. I have no comparable pair of final renders from which to infer a speed change.
