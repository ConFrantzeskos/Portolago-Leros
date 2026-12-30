# Blender Cycles and Unreal on one Mac: what to change

**What was done with it.** From the commit that brings this file, `shoot.py` removes noise on the processor, and `farm.py` takes a quick small picture first and tightens the noise test by the number of stops that the finished picture will be opened. Everything else in the tables waits for figures from `pipeline/vision/trial.py`, which draws the same room with each setting and compares it with the truth. The orders are in `pipeline/vision/rounds.md`, item 0a.

Written 26 December 2026. All pages were opened that day unless marked. Nothing was rendered for this note.

Marks: **[doc]** read in documentation, release notes or the program's own source. **[test]** someone measured it. **[opinion]** a practitioner says so. **[sum]** worked out here from the source, not measured. **[extract]** seen only in a search result, because the page itself was blocked.

## 1. Blender, by worth

| Change this | From | To | Expected gain | How sure | Source |
|---|---|---|---|---|---|
| **Denoiser on the graphics chip** (`denoising_use_gpu`) | On, forced by `shoot.py` `quality()` | Off, until Blender carries Open Image Denoise 2.5.0 | Removes a known fault. Version 2.5.0 "Fixed corrupted output on Apple M5 Pro/Max GPUs using Metal". Blender 4.5.18 carries 2.3.3, and its own patch file does not add the fix. Cost: seconds a picture | [doc] for the fault and the versions. **Not known:** how it looks, how often it happens, whether any picture of ours has it | [OIDN changelog](https://raw.githubusercontent.com/RenderKit/oidn/master/CHANGELOG.md); [4.5.18 versions](https://raw.githubusercontent.com/blender/blender/v4.5.18/build_files/build_environment/cmake/versions.cmake). Denoise time on M2 Ultra, 1.035 s processor against 0.293 s chip [test]: [4.1 notes, 2024](https://developer.blender.org/docs/release_notes/4.1/cycles/) |
| **Brightness that the noise test sees** (`cycles.film_exposure`) | Never set, so 1.0. `develop.py` brightens afterwards, by up to 8 stops before `trim` | Per interior view, about the stops `develop.py` ends up using. Metered pictures then print the same; views with fixed `stops` need them lowered to match. Set it for every view, or it carries over to the next | Dark rooms stop being cut short. The test judges the picture before we brighten it. For a dark pixel, 5 stops up makes the test about 5.7 times stricter [sum], so rooms take longer but the samples go where the noise is | [doc] that film exposure is in the test and that the notes advise this; size of gain not measured | [3.5 notes, 2023](https://developer.blender.org/docs/release_notes/3.5/cycles/): "adjust the Film > Exposure setting to bring the intensity into a good range"; [source](https://raw.githubusercontent.com/blender/blender/v4.5.18/intern/cycles/kernel/film/adaptive_sampling.h) |
| **Light portals** at windows and glazed doors, interiors only | None in the pipeline | One area lamp per opening, same size, facing in, Portal on | Less noise for the same time in rooms lit by sky. "Usually slower" per sample, "less samples are required". No help outdoors | [doc]. No figures found with the light tree on. One 2.8 user saw no difference [extract] | [Manual 4.5, lights](https://docs.blender.org/manual/en/4.5/render/cycles/light_settings.html); [reducing noise](https://docs.blender.org/manual/en/4.5/render/cycles/optimizations/reducing_noise.html) |
| **Noise threshold** at 1024 samples | 0.0035 | Test 0.01 and 0.005 with the exposure row above already done | For a pixel that has not reached the cap, 0.01 needs about an eighth of the samples of 0.0035 [sum]. One tester: 31 min against 62 min, "nothing I can see in the denoised version that is better" [test, by eye, 2023, not an interior study] | Middling. Our 0.0035 is probably wasteful outdoors and may still be too loose in dark rooms | [Blender Artists, 17 Sep 2023](https://blenderartists.org/t/thinsoldiers-sketchbook-2023/1441751/208). An interior on RTX 4090: 59.4 s, then 23.4 s at 0.03 [extract, geturna.com, blocked] |
| **Finished pictures: top up, do not redraw** (Sample Subset, `cycles.merge_images`) | Redraw from nothing | Keep the noisy picture. If it needs more, draw the next subset and merge. Denoise last | A 1024 picture becomes 2048 for the price of 1024. Also the cheap way to a reference | [doc]. Max Samples must be the final total from the start, and denoise must be off | [Manual 4.5, sampling](https://docs.blender.org/manual/en/4.5/render/cycles/render_settings/sampling.html) |
| **Kernel optimisation** (`KERNELS`) | `INTERSECT` | `FULL`, Blender's own default | "Fastest rendering", against "Faster rendering". Should matter most with heavy node materials | [doc] for the wording, no figures found. Costs "tens of seconds" of compiling, and the slower general kernels run meanwhile. First ask why we chose `INTERSECT`; the repository does not say | [Cycles properties](https://raw.githubusercontent.com/blender/blender/v4.5.18/intern/cycles/blender/addon/properties.py) |
| **Clamp on indirect light** | 20 | 0 for one test. Keep 20 if no lamp or sun patch changes | Honest brightness near lamps and sun patches. 20 is the limit on red + green + blue together, about 6.7 each, before any brightening | [doc]. It is mild: a white card in open sun is 1.0 for us | [Manual](https://docs.blender.org/manual/en/4.5/render/cycles/optimizations/reducing_noise.html): clamping lowers accuracy |
| **Bounces** in rooms | 16 total, 12 diffuse | Test 8 diffuse | Time only; paler, brighter rooms lose most | [doc] that bounces cost noise and time. No figures found for 12 against 8 | Same page: keep albedo at or below 0.8 |
| **Tile size** at 3840 x 2160 | 2048, which makes 4 tiles, two only 112 pixels high | 4096, one tile, if memory allows | Unknown. No figures found | [doc] for how tiling works | [Manual, performance](https://docs.blender.org/manual/en/4.5/render/cycles/render_settings/performance.html) |

**Leave alone.**
- Denoiser passes and accurate prefilter: its makers advise exactly this for final frames [doc, [README](https://raw.githubusercontent.com/RenderKit/oidn/master/README.md)].
- Light tree on. Persistent data on.
- MetalRT on Auto, which means on for M3 and later [doc, [4.0 notes](https://developer.blender.org/docs/release_notes/4.0/cycles/)]. No M4 or M5 on/off figures found. `CYCLES_METALRT=0` or `1` allows a test.
- Path guiding: "not supported on any GPU" [doc, [manual](https://docs.blender.org/manual/en/4.5/render/cycles/gpu_rendering.html)], and 5.0 to 5.3 do not change that.
- Our thin window glass already lets light pass as transparency, so caustics off does not darken rooms.

**Half size and enlarge:** no controlled test found. **Texture limit:** saves memory only; make sure finals never run with `tex=`.

**Film.** The denoiser is "not temporally stable" [doc, README]. Shots drawn frame by frame need more samples, a new seed each frame, and a look at the moving result.

### Newer Blender

| Version | Worth having | What breaks for us |
|---|---|---|
| 5.0 | Nothing for speed on Metal found | `layers.py` and `shoot.py` `passes()`: `scene.node_tree` is gone, File Output slots are renamed, passes are renamed (`Z` to `Depth`). `media_type` must be set before file format. Volumes, skin and some displaced normals look different |
| 5.1 | 5–10 % faster on the makers' benchmark scenes [test]; better denoising behind textured transparency | Python 3.13 instead of 3.11 |
| 5.2 LTS | **Open Image Denoise 2.5.0, the M5 fix**; less memory for geometry; texture cache | Geometry-node inputs are set another way; subsurface remapped, with a legacy mode |
| 5.3 | Small speed work; better baking at margins and thin triangles | Little seen |

Sources: [5.0](https://developer.blender.org/docs/release_notes/5.0/cycles/), [5.0 Python](https://developer.blender.org/docs/release_notes/5.0/python_api/), [5.1](https://developer.blender.org/docs/release_notes/5.1/cycles/), [5.2](https://developer.blender.org/docs/release_notes/5.2/cycles/), [5.3](https://developer.blender.org/docs/release_notes/5.3/cycles/), all [doc].

**Advice:** finish on 4.5.18 with the denoiser on the processor. Try 5.2 LTS beside it later. Never mix versions within one set of pictures.

## 2. Unreal, by worth

**Correction to `film/site/review/unreal.md`:** the path tracer is officially supported on Mac from 5.8. The release notes say "Path Tracing is now supported on Mac (please use MacOS >= 26.4 due to driver bug)". The path tracer's own page still lists only Windows.

| Change this | From | To | Expected gain | How sure | Source |
|---|---|---|---|---|---|
| **Versions** | 5.8 or 5.9, macOS not stated | 5.9, macOS 26.4 or later | 5.9 fixes a path tracer crash with tiles, a memory leak and out-of-bounds writes on Metal | [doc] | [5.8 notes](https://dev.epicgames.com/documentation/unreal-engine/unreal-engine-5-8-release-notes); [5.9 notes](https://dev.epicgames.com/documentation/unreal-engine/unreal-engine-5-9-release-notes) |
| **Nanite on path-traced models** | Default: rays hit a simplified stand-in mesh | Nanite off, or Fallback Relative Error 0 | True shapes in mouldings, rails and taps | [doc]. `r.RayTracing.Nanite.Mode 1` is experimental; a user says its flipped normals in 5.7.4 are gone in 5.8 | [Path tracer page](https://dev.epicgames.com/documentation/unreal-engine/path-tracer-in-unreal-engine); [forum, Jun 2026](https://forums.unrealengine.com/t/nanite-r-raytracing-nanite-mode-1-causes-flipped-normals-in-path-tracing-mode-ue-5-7-4/2714806) |
| **Max Path Intensity** (post-process) | Default, which clips fireflies "fairly aggressively" | Raise it until lamps and sun patches stop changing | Fair brightness against Cycles | [doc] | Path tracer page |
| **Samples: stills** | Not settled | All spatial, 1 temporal, set in the render queue, which ignores the post-process number | Clean stills. One user: 64 x 32 = 2048 samples at 4K, 32 bounces, no denoiser; 10–20 min a picture on a PC [test, by eye] | [doc] for the rule | [Forum, Nov 2024 on](https://forums.unrealengine.com/t/unreal-engine-archviz-path-tracing-improvements/2119384) |
| **Samples: film** | Not settled | Few spatial, many temporal, Reference Motion Blur on | True motion blur, and denoising only after all samples are in | [doc] | [Path tracer node](https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/MovieGraphPathTracerRenderPassNode) |
| **Denoiser** | Default: Open Image Denoise, balanced preset, on the chip | Stills: the high-quality preset. Film: NFOR, which looks at frames before and after | Finer detail; less flicker | [doc]. **Not found:** whether Unreal's copy has the M5 fault. Compare with the denoiser off | [Denoiser page](https://dev.epicgames.com/documentation/unreal-engine/nne-denoiser-in-unreal-engine) |
| **Colour** | Default film curve and automatic exposure | Disable Tone Curve, Tone Curve Amount 0, Expand Gamut 0, Blue Correction 0 [extract], fixed exposure; linear EXR; print both programs with `develop.py` | The only fair comparison. AgX against Unreal's curve compares two curves, not two renderers | [doc] except where marked | [Render settings](https://dev.epicgames.com/documentation/unreal-engine/cinematic-render-settings-and-formats-in-unreal-engine); [tone mapper](https://dev.epicgames.com/documentation/unreal-engine/color-grading-and-the-filmic-tonemapper-in-unreal-engine) |
| **Light units** | By eye | Sun in lux, emissive in cd/m², Min EV100 = Max EV100, Extend Default Luminance Range on from the start | Repeatable. Exposure = 1 / 2^(EV100 + compensation) | [doc] | [Light units](https://dev.epicgames.com/documentation/unreal-engine/using-physical-lighting-units-in-unreal-engine); [exposure](https://dev.epicgames.com/documentation/unreal-engine/auto-exposure-in-unreal-engine) |
| **Sky light picture** | 128 pixels | 512 or more | Truer sky light through windows | [doc] | Path tracer page |
| **Render tool** | Movie Render Queue presets | Movie Render Graph | "New features will be graph-only" | [doc] | 5.8 notes |

**State on Apple chips** [doc, [macOS page](https://dev.epicgames.com/documentation/unreal-engine/macos-development-requirements-for-unreal-engine)]: Nanite and virtual shadow maps are beta on M2 and later. Lumen with hardware rays and MegaLights are experimental. Substrate in the path tracer is "experimental".

**Known faults on 5.8** [one user each]: Substrate glass turns black in the path tracer. Epic confirmed it, says it is fixed since, and does not name the version. Until then set Refraction to None, or give a true index such as 1.5 ([answers, Jul–Aug 2026](https://forums.unrealengine.com/t/substrate-glass-rendering-black-and-opaque-only-in-path-tracer-in-5-8/2762890)). Moving geometry caches crash at 800 samples with bloom at exactly 0; 0.001 avoids it ([Sep 2026](https://forums.unrealengine.com/t/gpu-crash-with-path-tracer-and-geometry-cache-repro-case/2776209)). At 4K a Mac game slowed 5–10 times for 30–120 s ([Nov 2026](https://forums.unrealengine.com/t/mac-metal-gpu-memory-taken-out-of-residency-mid-game-every-pass-slows-5-10x-for-30-120-s-per-encoder-residency-metalcommandencoder-residency-caching-broken/2874692)).

### Getting the model across

| Route | Good for | Weak at |
|---|---|---|
| **glTF through Interchange** (what `shot.py` does): keep it for meshes | Fixed units, axes and +Y normals; linear vertex colours; instances with an export option | No sensor size or lens shift; no procedural materials |
| **USD** | Cameras with sensor, focal length, shift, focus; instances (experimental in Blender's exporter) | Whole-level import is experimental in 5.8. Only simple image materials survive the plain route |
| **FBX** | Epic: "remains the main data format" (5.8 notes) | Vertex colours are ignored by default; set them to Replace [opinion, [forum, Nov 2025](https://forums.unrealengine.com/t/same-color-in-blender-but-a-different-shade-in-unreal/2674885)] |
| **Datasmith, Alembic** | Alembic for shapes that deform | No official Datasmith exporter for Blender seen; not studied further |

- Procedural materials must be baked whichever route is used. Unreal shows at most 4096 pixels of a texture by default, even when 8192 is imported [doc, [texture page](https://dev.epicgames.com/documentation/unreal-engine/texture-format-support-and-settings-in-unreal-engine)]. Split large surfaces into several 4K bakes.
- Colour bakes are sRGB. Roughness, metal and normal bakes are not.
- **Lens shift:** no such setting is on Unreal's cine camera page. Draw taller with a level camera and crop.

## 3. Which program for which shot

No controlled comparison was found for any of these. Vendor blogs favour Cycles for still interiors and Unreal for walk-throughs and quick changes [opinion]. One Unreal interior artist moved client work back to Blender and V-Ray for "pure crispness" [opinion, the Nov 2024 forum thread]. For grass, water, smoke, explosions, vehicles and crowds **nothing solid was found**, so our own side-by-side contests must decide.

## 4. Silent mistakes to check for

1. Pictures already denoised on the M5 Max chip. Denoise one saved noisy picture both ways and subtract.
2. Dark rooms cut short. Turn on `pass_debug_sample_count` and see where the samples went.
3. Unreal drawing the simplified Nanite mesh.
4. **One-sided walls.** From 5.8 back faces are culled for rays too, so sun leaks through them. Give walls thickness or mark the material two-sided.
5. Vertex colours read as sRGB: 0.5 becomes 0.73 in a 5.7 bug report ([Jun 2026](https://forums.unrealengine.com/t/vertex-colors-are-interpreted-as-srgb-instead-of-linear-when-building-a-static-mesh-from-mesh-description/2729016)). Import a card of 0.18 and 0.5 grey and measure it.
6. Normal maps with green the wrong way up. Light a known bump from above.
7. Unreal's default post-process values acting although no volume is placed: automatic exposure, bloom, vignette.
8. An HDRI Backdrop lighting the path-traced scene twice.
9. Base colours above 0.8: slow and noisy in both programs.
10. Finals drawn with a texture limit or test sizes left on.
11. Timing the first picture of a run, which includes loading and compiling.
12. Two programs on the graphics chip during a timing.

## 5. One test: eight renders, one interior

**Before it, no render:** denoise one saved noisy picture on the chip and on the processor. If they differ, every finished M5 Max picture needs a second look.

**View:** `villa-03:an-bath`, or whichever flat room is darkest away from its window. Width 1920, same crops throughout: window edge, fine joints or edges, metal, darkest corner. Save noisy EXRs with albedo and normal, denoise afterwards on the processor. Let one throwaway draft warm the kernels. Divide the pictures with a raised film exposure back down before comparing. Render 1 will be long: eight times the samples of a final on a quarter of the pixels, and nothing stops early.

| # | Render | Settles |
|---|---|---|
| 1 | **Reference:** 8192 samples, no threshold, no clamp, no denoiser, a different seed | What is true |
| 2 | Today's final settings | Where we are |
| 3 | As 2, film exposure matched to the room | Whether the dark is under-sampled |
| 4 | As 3, threshold 0.01 | Whether 0.0035 is waste |
| 5 | Better of 3 and 4, with portals | Portals |
| 6 | As 5, `KERNELS=FULL` | Time only; the picture must not change |
| 7 | As 6, 8 diffuse bounces | Whether fewer bounces are visible |
| 8 | The same view in Unreal's path tracer, same bounces, baked materials, linear EXR | Whether Unreal can match it, and its time |

**Clamp** needs no render of its own: compare 2 with 1 at the lamp and the sun patch.

**Measure:** render time without loading; mean squared error divided by the reference squared, on the linear pictures and on each crop, before and after denoising; then look at the printed crops at full size without knowing which is which. NVIDIA's free [FLIP](https://raw.githubusercontent.com/NVlabs/flip/main/README.md) gives a map of visible differences, but must be installed first. Judge 8 by eye as well: baked materials differ, so its error is not only noise.

**Decide:** take the fastest setting whose denoised crops nobody can tell from the reference. Check that choice once on an exterior with leaves before using it everywhere.

## 6. Could not be read

forum.blender.org (where the developers' Metal thread now lives), projects.blender.org, openimagedenoise.org, geturna.com, superrendersfarm.com, ignasanskaitis.com and notebookcheck.net were blocked or refused. Epic's pages on the render graph and glTF import came back empty. No timings of Unreal's path tracer on any Apple chip were found.
