from pathlib import Path

import bpy

P = Path(__file__).resolve().parent
s = bpy.context.scene
s.render.image_settings.file_format = "PNG"
s.render.image_settings.color_mode = "RGB"
s.render.resolution_x = 944
s.render.resolution_y = 531
s.render.resolution_percentage = 100
s.render.engine = "CYCLES"
s.cycles.samples = 8
s.cycles.use_denoising = True
s.render.threads_mode = "FIXED"
s.render.threads = 6
for f in (1, 591, 1321, 1693, 3000, 3201, 3585):
    s.frame_set(f)
    s.render.filepath = str(P / ("Cycles_%d.png" % f))
    bpy.ops.render.render(write_still=True)
