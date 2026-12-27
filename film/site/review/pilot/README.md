# Mercato pilot · ten seconds around the ring

**Camera data only.** The [Mercato comparison](../survey/overlays-codex.md) failed photographic review. The export records `shell_passed: false`. Keep engine drawing on hold. [Camera and 20 check readings](shot.json) · [Export and replay](market.py) · [Independent Blender check](blender_check.py) · [Unreal camera adapter](unreal_camera.py) · [Tests](test_unreal_camera.py).

The test transfers the existing [market-3-ring](../../../../pipeline/vision/moves.py) at 24 fps over 240 pictures. It evaluates all seven keys on the level camera, 24 mm lens, 36 × 20.25 mm sensor, 1920 × 1080 test frame, with depth of field disabled. The motion is sampled at 10 × f / 239 seconds for f = 0…239, just as in [reel.py](../../../../pipeline/vision/reel.py). Playback is 24 frames per second. Frame 120 is the upper middle. Frame 119 is also retained. The extra border on [intermediate Blender keys](../../../../pipeline/vision/shoot.py) is absent from the final camera.

## Checks in the same pixels

- [Blender 4.5.18](blender_check.py) used the actual camera creation and aiming functions in an empty scene. A cubic Bézier evaluation at the same times was checked independently against the original Hermite evaluation. The maximum component difference across the 240 samples was 1.07 × 10⁻¹⁴. The test reads the actual camera with `world_to_camera_view`. It saves no scene and draws no picture.
- [The Unreal projection calculation](../../../../pipeline/vision/walk/check.py) reads the exported centimetres, quaternion, lens and offset. The existing [walk format](../../../../pipeline/vision/walk/shot.py) measures from the image boundary. Add 0.5 to both coordinates from the reel’s pixel-centre convention.
- **Largest difference over 1,200 projections** · 0.02996 px between reel and exported camera. Blender’s actual camera against the same export gives 0.17834 px at frame 219. These CPU tests check the transfer of a camera between programs. Agreement gives no evidence for the position or shape of the market in a photograph. The two-pixel engine limit from the earlier walk still needs a measured render.
- Removing the shift misses by about 8.12 px. Sampling f/24 misses by 2.41 px at 120 and 3.98 px at 239. Reversing Y again misses by over 1,100 px. The nearest pair of markers stays 193.74 px apart or more. A planted half-metre camera move, a four-pixel witness error, an invalid coordinate at frame 57 and a stale base all fail.

| Frame | Eye in Unreal cm, east / south / up | Yaw ° | Near test point x,y px | Worst Blender vs export px |
| ---: | --- | ---: | --- | ---: |
| 0 | −858.63, −199.73, 128.37 | +14.6741 | 1523.2,139.0 | 0.0746 |
| 119 | −874.21, 103.58, 128.37 | −5.2423 | 1036.7,91.0 | 0.0238 |
| 120 | −873.90, 106.12, 128.37 | −5.4094 | 1031.9,90.8 | 0.0344 |
| 239 | −784.38, 396.34, 128.37 | −25.3259 | 473.0,105.4 | 0.0793 |

The five fixed markers use the measured axes of columns 04–07 at alternating heights plus one synthetic near mark at (−5,0,2.60) in market coordinates. Only the axes come from the [survey](../survey/market-shell.md). The heights and near mark are calibration choices. Hide geometry for the marker pass. A 1.5 cm radius gives 0.03 scale on the engine's metre-diameter sphere. Ship-sized markers would overlap.

## Which origin

The [move](../../../../pipeline/vision/moves.py) uses a sheet turned 17.1°. The market in the [shared grid](../../../../pipeline/vision/canon/places.toml) uses 10.54°. Map the eye from its own sheet to grid metres and each witness from the building to the same grid. Subtract the court origin (2732.00, −3843.20, 1.93), reverse north once, and multiply by 100. Quaternion order is x, y, z, w. The origin is the centre of the market at its own zero. The camera is 1.2837 m above that zero.

**Version boundary** · The base at 9b8ff77 is `4fbce10f-0of6`. The previous export on `8189e460-0of6` failed preflight as intended. The new base lowers both the court and the camera sheet by 0.27 m. The court origin is now 1.93 m and the camera sheet origin is 1.6137 m above grid zero. Relative to the court all 240 exported poses and all 20 witness records match the old ones exactly. The JSON records the origin, both matrices and the move fingerprint. The exporter checks the current origin and the camera sheet’s offset. Engine preflight also rejects displaced origins under an unchanged version. The marker axes still refer to the December 26 measured shell. Their use for calibration approves no geometry.

## Reproduction and engine handoff

From the checkout, using the reel interpreter for the first command, ordinary Python for the second and Blender's Python for the third, run

```sh
python -B film/site/review/pilot/market.py --check
python -B film/site/review/pilot/test_unreal_camera.py
python -B film/site/review/pilot/market.py --blender
```

The first command compares against the exact recorded file. The last is for a fresh standalone Blender Python process. The exporter’s `--write` option regenerates the tracked JSON after tests. It uses the existing move and the measured build. Confirm the matching model frame before refreshing it.

**After the shell passes**, use a saved and reloaded level and a fresh LevelSequence. The existing raid runner assumes ships and sun fields. The camera adapter accepts the camera payload alone. Call `attach(unreal, world, sequence, shot, version=building_version, marker_material=glow)` in the active saved test level, providing the matching build version independently. Save the checked bindings and sequence in the pilot level. The adapter never deletes an asset or starts a render. It uses linear per-frame transforms, a cut over [0,240), and the first filmback offset. The stored offset varies by at most 0.0001 mm from that first value after rounding, under 0.006 px at test width. A change exceeding 0.02 px requires animated filmback.

In the agreed GPU slot measure the five point centres against `check_the_camera` at 0, 119, 120 and 239. A missing marker or a two-pixel miss sends the shot back. Omit the marker material for the picture sequence. The adapter was exercised against a simulated editor only. Binding persistence, marker visibility and actual engine projection remain to be seen.
