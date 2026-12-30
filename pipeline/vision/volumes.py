"""Clouds from plume.py, made ready for Cycles.

"$BLENDER" -b -P volumes.py -- <folder of .npz>      writes a .vdb beside every picture
cloud(name, folder, kind, first)                     places the run in a scene as one object that follows the clock

What a cloud does to light is set from its substance. Oil smoke is soot: it swallows about half of what it meets and glows where it is hot.
Steam and spray swallow next to nothing, so they must be allowed many bounces, or they come out grey.
"""

import sys
from pathlib import Path

import bpy
import numpy as np


def open_vdb():
    try:
        import openvdb
    except ImportError:                                               # the module sits inside bpy's own folder
        sys.path += [str(f.parent) for f in Path(bpy.utils.resource_path("LOCAL")).glob("python/lib/python*/site-packages/openvdb.*")]
        import openvdb
    return openvdb


def write(path):
    """One saved picture to a volume file. Corner and cell stay in metres."""
    vdb = open_vdb()
    path = Path(path)
    out = path.with_suffix(".vdb")
    if out.exists() and out.stat().st_mtime >= path.stat().st_mtime:
        return out
    with np.load(path) as d:
        top, corner, cell = d["top"], d["corner"], float(d["cell"])
        grids = []
        for name, a in (("density", (d["soot"] / 65535.0) ** 2 * top[0]), ("heat", d["heat"] / 255.0 * top[1])):
            g = vdb.FloatGrid()
            g.copyFromArray(a.astype(np.float32), tolerance=1e-4 * float(top[0 if name == "density" else 1]))
            g.transform = vdb.createLinearTransform([[cell, 0, 0, 0], [0, cell, 0, 0], [0, 0, cell, 0], [*(corner + cell / 2), 1]])
            g.name = name
            g.gridClass = vdb.GridClass.FOG_VOLUME
            g.saveFloatAsHalf = True
            grids.append(g)
    vdb.write(str(out), grids=grids)
    return out


def substance(kind, thick=1.0):
    m = bpy.data.materials.new({"oil": "Oil smoke", "steam": "Steam", "column": "Thrown water"}[kind])
    m.use_nodes = True
    t = m.node_tree
    t.nodes.clear()
    end = t.nodes.new("ShaderNodeOutputMaterial")
    v = t.nodes.new("ShaderNodeVolumePrincipled")
    t.links.new(v.outputs[0], end.inputs["Volume"])
    a = t.nodes.new("ShaderNodeAttribute")
    a.attribute_name = "density"
    v.inputs["Density Attribute"].default_value = ""
    k = t.nodes.new("ShaderNodeMath")
    k.operation = "MULTIPLY"
    k.inputs[1].default_value = {"oil": 1.6, "steam": 0.9, "column": 0.010}[kind] * thick       # per metre, for one unit
    t.links.new(a.outputs["Fac"], k.inputs[0])
    t.links.new(k.outputs[0], v.inputs["Density"])
    v.inputs["Color"].default_value = {"oil": (0.225, 0.203, 0.185, 1), "steam": (0.992, 0.994, 0.996, 1), "column": (0.985, 0.991, 0.994, 1)}[kind]
    v.inputs["Anisotropy"].default_value = {"oil": 0.25, "steam": 0.2, "column": 0.3}[kind]
    if kind == "oil":                                                 # flame: soot as hot as this shines as a black body does
        h = t.nodes.new("ShaderNodeAttribute")
        h.attribute_name = "heat"
        r = t.nodes.new("ShaderNodeMapRange")
        r.interpolation_type = "SMOOTHSTEP"
        r.inputs["From Min"].default_value, r.inputs["From Max"].default_value = 260, 900
        r.inputs["To Min"].default_value, r.inputs["To Max"].default_value = 0, 1
        t.links.new(h.outputs["Fac"], r.inputs["Value"])
        c = t.nodes.new("ShaderNodeValToRGB")
        c.color_ramp.elements[0].color, c.color_ramp.elements[1].color = (0.9, 0.09, 0.008, 1), (1.0, 0.52, 0.17, 1)
        t.links.new(r.outputs[0], c.inputs[0])
        t.links.new(c.outputs[0], v.inputs["Emission Color"])
        q = t.nodes.new("ShaderNodeMath")
        q.operation = "POWER"
        q.inputs[1].default_value = 2.2
        t.links.new(r.outputs[0], q.inputs[0])
        e = t.nodes.new("ShaderNodeMath")
        e.operation = "MULTIPLY"
        e.inputs[1].default_value = 22.0
        t.links.new(q.outputs[0], e.inputs[0])
        t.links.new(e.outputs[0], v.inputs["Emission Strength"])
    return m


def cloud(name, folder, kind, first=0, thick=1.0, frame=None):
    """The whole run as one object. first is the scene's picture at which it starts. With frame set, that one picture and no other."""
    files = sorted(Path(folder).glob("*.npz"))
    d = bpy.data.volumes.new(name)
    if frame is not None:
        d.filepath = str(write(Path(folder) / f"{frame:04d}.npz"))
    else:
        for f in files:
            write(f)
        d.filepath = str(files[0].with_suffix(".vdb"))
        d.is_sequence = True
        d.frame_duration, d.frame_start, d.frame_offset, d.sequence_mode = len(files), first, -1, "CLIP"
    d.materials.append(substance(kind, thick))
    d.render.space = "WORLD"
    d.render.step_size = 0                                           # Cycles chooses from the cell
    return bpy.data.objects.new(name, d)


def ready(scene, white=True):
    """Enough scattering for a white cloud to be white."""
    c = scene.cycles
    c.volume_bounces = 24 if white else 6
    c.max_bounces = max(c.max_bounces, 28 if white else 10)
    c.transparent_max_bounces = max(c.transparent_max_bounces, 12)
    c.volume_max_steps = 1024
    c.volume_step_rate = 1.0


if __name__ == "__main__" and "--" in sys.argv:
    for f in sorted(Path(sys.argv[sys.argv.index("--") + 1]).glob("*.npz")):
        write(f)
