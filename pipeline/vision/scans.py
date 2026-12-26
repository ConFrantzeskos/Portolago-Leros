"""Things that somebody photographed from every side and gave away: bread and fruit for the pictures taken from close by.

A modelled lemon passes at two metres. At arm's length only a real one does, so these are real ones: photographic scans from Poly Haven, under CC0
(croissant by Greg Zaal and Dario Barresi, lemon by Kuutti Siitonen). They are kept in work/vision/assets like the scanned plants, and fetched when first asked for.
"""

from math import radians
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector

# A scan's colour is only as true as its photographer's lamps. The lemon came out ochre, at .60 of green to red where a ripe one has about .80.
TRUE = {"lemon": (1.45, 1.85, 3.4)}
ASSETS = Path(__file__).resolve().parents[2] / "work" / "vision" / "assets"


def mesh(name):
    """The scan as one mesh, standing on z = 0 about its own middle."""
    full = "Scan • " + name
    if full in bpy.data.meshes:
        return bpy.data.meshes[full]
    file = ASSETS / name / f"{name}.blend"
    if not file.exists():
        import fetch
        fetch.scan(name, ASSETS)
    with bpy.data.libraries.load(str(file)) as (a, b):
        b.objects = list(a.objects)
    o = next(o for o in b.objects if o and o.type == "MESH")
    me = o.data.copy()
    me.name = full
    v = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get("co", v)
    v = v.reshape(-1, 3) * np.array(o.scale[:], np.float32)
    v -= ((v.max(0) + v.min(0)) / 2) * (1, 1, 0) + (0, 0, v[:, 2].min())
    me.vertices.foreach_set("co", v.astype(np.float32).ravel())
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.update()
    for q in b.objects:
        if q:
            bpy.data.objects.remove(q, do_unlink=True)
    return me


def put(group, name, label, at, turn=0.0, tilt=(0.0, 0.0), size=1.0, sink=0.0):
    """Lay one down at a place, turned and tilted (degrees), its lowest point sink below at."""
    o = bpy.data.objects.new(label, mesh(name))
    r = Matrix.Rotation(radians(turn), 4, "Z") @ Matrix.Rotation(radians(tilt[1]), 4, "Y") @ Matrix.Rotation(radians(tilt[0]), 4, "X") @ Matrix.Scale(size, 4)
    low = min((r @ v.co).z for v in o.data.vertices)
    o.matrix_world = Matrix.Translation(Vector(at) - Vector((0, 0, low + sink))) @ r
    group.objects.link(o)
    return o


def lighter(name, keep):
    """The same scan with fewer faces, for a crateful: what is lost in shape its own normal map gives back."""
    full = f"Scan • {name}, {keep:.2f}"
    if full in bpy.data.meshes:
        return bpy.data.meshes[full]
    o = bpy.data.objects.new("lighter", mesh(name))
    bpy.context.scene.collection.objects.link(o)
    o.modifiers.new("fewer", "DECIMATE").ratio = keep
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    me.name = full
    bpy.data.objects.remove(o, do_unlink=True)
    return me


def tinted(me, name):
    """The scan's own material, a shade different on each piece: one photographed fruit would otherwise lie there sixty times over."""
    m = me.materials[0]
    full = m.name.split(".")[0] + ", each its own"
    if full in bpy.data.materials:
        return bpy.data.materials[full]
    m = m.copy()
    m.name = full
    n, l = m.node_tree.nodes, m.node_tree.links
    s = next(q for q in n if q.type == "BSDF_PRINCIPLED").inputs["Base Color"]
    own, hue, shade = n.new("ShaderNodeNewGeometry"), n.new("ShaderNodeMapRange"), n.new("ShaderNodeHueSaturation")
    hue.inputs["To Min"].default_value, hue.inputs["To Max"].default_value = 0.494, 0.508
    value = n.new("ShaderNodeMapRange")
    value.interpolation_type = "SMOOTHSTEP"
    value.inputs["To Min"].default_value, value.inputs["To Max"].default_value = 0.88, 1.06
    turn = n.new("ShaderNodeMath")
    turn.operation, turn.inputs[1].default_value = "PINGPONG", 0.137
    old = s.links[0].from_socket
    if name in TRUE:
        gain = n.new("ShaderNodeMix")
        gain.data_type, gain.blend_type, gain.clamp_result = "RGBA", "MULTIPLY", False
        gain.inputs[0].default_value, gain.inputs[7].default_value = 1, (*TRUE[name], 1)
        l.new(old, gain.inputs[6])
        old = gain.outputs[2]
    l.new(own.outputs["Random Per Island"], hue.inputs[0])
    l.new(own.outputs["Random Per Island"], turn.inputs[0])
    value.inputs["From Max"].default_value = 0.137
    l.new(turn.outputs[0], value.inputs[0])
    l.new(old, shade.inputs["Color"])
    l.new(hue.outputs[0], shade.inputs["Hue"])
    l.new(value.outputs[0], shade.inputs["Value"])
    l.new(shade.outputs[0], s)
    return m


def heap(name, label, places, keep=0.3):
    """Many of one scan in one mesh. places: a matrix for each, which takes the scan as it stands (metres, about its own middle, long way up) to where it lies."""
    me = lighter(name, keep) if keep < 1 else mesh(name)
    nv, nl, nf = len(me.vertices), len(me.loops), len(me.polygons)
    v, at, uv = np.empty(nv * 3, np.float32), np.empty(nl, np.int32), np.empty(nl * 2, np.float32)
    start, many = np.empty(nf, np.int32), np.empty(nf, np.int32)
    me.vertices.foreach_get("co", v)
    me.loops.foreach_get("vertex_index", at)
    me.uv_layers.active.data.foreach_get("uv", uv)
    me.polygons.foreach_get("loop_start", start)
    me.polygons.foreach_get("loop_total", many)
    v = v.reshape(-1, 3)
    v = v - (0, 0, v[:, 2].max() / 2)
    k = len(places)
    out = bpy.data.meshes.new(label)
    out.vertices.add(nv * k)
    out.loops.add(nl * k)
    out.polygons.add(nf * k)
    m = [np.array(p) for p in places]
    out.vertices.foreach_set("co", np.concatenate([v @ p[:3, :3].T + p[:3, 3] for p in m]).astype(np.float32).ravel())
    out.loops.foreach_set("vertex_index", np.concatenate([at + i * nv for i in range(k)]))
    out.polygons.foreach_set("loop_start", np.concatenate([start + i * nl for i in range(k)]))
    out.polygons.foreach_set("loop_total", np.tile(many, k))
    out.polygons.foreach_set("use_smooth", np.ones(nf * k, bool))
    out.uv_layers.new(name=me.uv_layers.active.name).data.foreach_set("uv", np.tile(uv, k))
    out.materials.append(tinted(me, name))
    out.update(calc_edges=True)
    out.validate()
    return out


def lying(points, ends, name, turn=0.0):
    """The matrix that puts a scan where a modelled fruit lay: points are the model's, ends how many of them make up each of its two tips."""
    p = np.asarray(points, float)
    a, b = Vector(p[:ends].mean(0)), Vector(p[-ends:].mean(0))
    tall = max(v.co.z for v in mesh(name).vertices)
    r = (a - b).normalized().to_track_quat("Z", "Y").to_matrix().to_4x4()
    return Matrix.Translation((a + b) / 2) @ r @ Matrix.Rotation(turn, 4, "Z") @ Matrix.Scale((a - b).length / tall, 4)
