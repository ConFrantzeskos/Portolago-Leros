"""The air between the camera and everything solid.

A hill two kilometres off is paler and bluer than the same hill near by. Each metre of air takes a little of the light that comes from
it, and sends a little of the sky's light instead, more of the blue than of the red. Without that, far scrub is black and far rock is
as strong as the wall beside you.

    wrap()                 put the air in front of every material. Do it once, when the scene is built. New materials may be wrapped later
    tune(scene, sky)       give it the colour of the sky now set, low down and all round. light.light() does this

The amount is 1 for a clear spring day, when one sees some fifty kilometres, and 0 for none at all."""

import json
from colorsys import hsv_to_rgb, rgb_to_hsv
from math import pi
from pathlib import Path

import bpy
import numpy as np

NAME = "Air between"
# What a metre takes of red, green and blue. Fifty kilometres of sight means 7.5e-5 of green. Clean air alone accounts for 1.2e-5 of that and favours blue by the
# fourth power; the rest is sea haze, which favours it by little more than the first. With too much blue in it, hills six kilometres off came out turquoise.
TAKES = np.array([6.5e-5, 7.5e-5, 10.0e-5])


def group():
    """The node group that all materials share, so that one change reaches them all."""
    g = bpy.data.node_groups.get(NAME)
    if g:
        return g
    g = bpy.data.node_groups.new(NAME, "ShaderNodeTree")
    g.use_fake_user = True
    g.interface.new_socket("Surface", in_out="INPUT", socket_type="NodeSocketShader")
    g.interface.new_socket("Cover", in_out="INPUT", socket_type="NodeSocketFloat").default_value = 1.0
    g.interface.new_socket("Surface", in_out="OUTPUT", socket_type="NodeSocketShader")
    n, l = g.nodes, g.links
    new = lambda kind, **k: (lambda o: [setattr(o, a, b) for a, b in k.items()] and o or o)(n.new(kind))

    def math(how, a, b=None):
        m = new("ShaderNodeMath", operation=how)
        for s, v in zip(m.inputs, (a, b)):
            if v is None:
                continue
            if hasattr(v, "is_output"):
                l.new(v, s)
            else:
                s.default_value = v
        return m.outputs[0]

    come, go, ray, cam, geo = new("NodeGroupInput"), new("NodeGroupOutput"), new("ShaderNodeLightPath"), new("ShaderNodeCameraData"), new("ShaderNodeNewGeometry")
    # How much air the ray came through: from the camera, or from the water or glass that shows the thing.
    first = ray.outputs["Is Camera Ray"]
    shown = math("MULTIPLY", math("MAXIMUM", ray.outputs["Is Glossy Ray"], ray.outputs["Is Transmission Ray"]), ray.outputs["Ray Length"])
    far = math("ADD", math("MULTIPLY", first, cam.outputs["View Distance"]), math("MULTIPLY", math("SUBTRACT", 1.0, first), shown))
    gone = []
    for c in "RGB":
        k = math("MULTIPLY", far, 0.0)
        k.node.name = "Takes " + c
        gone.append(math("SUBTRACT", 1.0, math("EXPONENT", k)))
    # The sky low down in the direction looked at: one level, brighter towards one side.
    way, flat = new("ShaderNodeSeparateXYZ"), new("ShaderNodeCombineXYZ")
    l.new(geo.outputs["Incoming"], way.inputs[0])
    l.new(math("MULTIPLY", way.outputs["X"], -1.0), flat.inputs[0])
    l.new(math("MULTIPLY", way.outputs["Y"], -1.0), flat.inputs[1])
    flat.inputs[2].default_value = 1.0
    colour, least = new("ShaderNodeCombineColor"), math("MAXIMUM", gone[1], 1e-6)
    for i, c in enumerate("RGB"):
        dot = new("ShaderNodeVectorMath", operation="DOT_PRODUCT", name="Sky " + c)
        l.new(flat.outputs[0], dot.inputs[0])
        l.new(math("DIVIDE", math("MULTIPLY", math("MAXIMUM", dot.outputs["Value"], 0.0), gone[i]), least), colour.inputs[i])
    glow, mix = new("ShaderNodeEmission"), new("ShaderNodeMixShader")
    l.new(colour.outputs[0], glow.inputs["Color"])
    l.new(math("MULTIPLY", gone[1], come.outputs["Cover"]), mix.inputs[0])
    l.new(come.outputs["Surface"], mix.inputs[1])
    l.new(glow.outputs[0], mix.inputs[2])
    l.new(mix.outputs[0], go.inputs[0])
    return g


def cover(tree, socket):
    """How much of this surface is there: 1 for solid things, less where a leaf's picture is cut out. A number, or a socket that gives it."""
    if not socket.is_linked:
        return 1.0
    n = socket.links[0].from_node
    kind = n.bl_idname

    def math(how, a, b):
        m = tree.nodes.new("ShaderNodeMath")
        m.operation = how
        for s, v in zip(m.inputs, (a, b)):
            if hasattr(v, "is_output"):
                tree.links.new(v, s)
            else:
                s.default_value = v
        return m.outputs[0]

    if kind == "NodeReroute":
        return cover(tree, n.inputs[0])
    if kind == "ShaderNodeBsdfTransparent":
        return 0.0
    if kind == "ShaderNodeBsdfPrincipled":
        a = n.inputs["Alpha"]
        return a.links[0].from_socket if a.is_linked else a.default_value
    if kind == "ShaderNodeMixShader":
        a, b = cover(tree, n.inputs[1]), cover(tree, n.inputs[2])
        if not hasattr(a, "is_output") and not hasattr(b, "is_output") and a == b:
            return a
        f = n.inputs[0].links[0].from_socket if n.inputs[0].is_linked else n.inputs[0].default_value
        return math("ADD", math("MULTIPLY", a, math("SUBTRACT", 1.0, f)), math("MULTIPLY", b, f))
    if kind == "ShaderNodeAddShader":
        return math("MAXIMUM", cover(tree, n.inputs[0]), cover(tree, n.inputs[1]))
    return 1.0


def shines(tree):
    """Whether a material gives light of its own, such as a lamp's globe."""
    for n in tree.nodes:
        if n.bl_idname == "ShaderNodeEmission":
            return True
        if n.bl_idname == "ShaderNodeBsdfPrincipled" and (n.inputs["Emission Strength"].is_linked or n.inputs["Emission Strength"].default_value > 0):
            return True
        if n.bl_idname == "ShaderNodeGroup" and n.node_tree and n.node_tree.name != NAME and shines(n.node_tree):
            return True
    return False


def wrap(materials=None):
    """Put the air in front of these materials, or of all of them. Those that have it already are left alone. Returns how many were changed."""
    g, count = group(), 0
    for m in materials or bpy.data.materials:
        if m.library or not m.use_nodes or m.grease_pencil:
            continue
        tree, lamp = m.node_tree, shines(m.node_tree)
        for end in [n for n in tree.nodes if n.bl_idname == "ShaderNodeOutputMaterial"]:
            s = end.inputs["Surface"]
            if not s.is_linked or (s.links[0].from_node.bl_idname == "ShaderNodeGroup" and s.links[0].from_node.node_tree == g):
                continue
            air, was, much = tree.nodes.new("ShaderNodeGroup"), s.links[0].from_socket, cover(tree, s)
            air.node_tree, air.location = g, (end.location.x, end.location.y - 200)
            tree.links.new(was, air.inputs["Surface"])
            if hasattr(much, "is_output"):
                tree.links.new(much, air.inputs["Cover"])
            else:
                air.inputs["Cover"].default_value = much
            tree.links.new(air.outputs[0], s)
            count += 1
        # The air's glow is only for looking at. It must not be searched for as a lamp.
        if not lamp:
            m.cycles.emission_sampling = "NONE"
    return count


def rim(name, folder, low=1.5, high=5.0, steps=72):
    """The photographed sky low down, all round: one colour for every five degrees of the picture's longitude."""
    note = Path(folder) / f"{name}_rim.json"
    if note.exists():
        return np.array(json.loads(note.read_text()))
    im = bpy.data.images.load(str(Path(folder) / f"{name}_nosun.hdr"), check_existing=True)
    w, h = im.size
    a = np.empty(w * h * im.channels, np.float32)
    im.pixels.foreach_get(a)
    band = a.reshape(h, w, -1)[int(h * (0.5 + low / 180)):int(h * (0.5 + high / 180)) + 1, :, :3]
    line = np.median(band, 0)
    out = np.array([line[int(w * i / steps):int(w * (i + 1) / steps)].mean(0) for i in range(steps)])
    note.write_text(json.dumps(out.round(6).tolist()))
    return out


def tune(scene, name, amount=1.0):
    """Take the air's colour from the sky as the camera sees it. Called whenever the light changes. Nothing is touched that stays the same."""
    g = bpy.data.node_groups.get(NAME)
    if not g:
        return
    n = scene.world.node_tree.nodes
    ring, turn = rim(name, scene.world["folder"]), n["Turn"].inputs["Rotation"].default_value[2]
    seen, k = n["Seen"], n["Background"].inputs[1].default_value
    out = []
    for c in ring:
        h, s, v = rgb_to_hsv(*c)
        out.append(hsv_to_rgb(h, min(1.0, s * seen.inputs["Saturation"].default_value), v * seen.inputs["Value"].default_value))
    lon = (np.arange(len(ring)) + 0.5) / len(ring) * 2 * pi
    way = pi - lon - turn                                       # the bearing in the scene, from its x axis, that each longitude lies on
    if "Glow" in n:                                             # the sky's own correction, and the gold beside a low sun
        x, y, _ = n["Near"].inputs[1].default_value
        f = np.clip((np.cos(way) * x + np.sin(way) * y - 0.643) / 0.357, 0, 1)
        f = (f * f * (3 - 2 * f))[:, None]
        cast, near = (np.array(n[k].inputs[7].default_value[:3]) for k in ("Cast", "Glow"))
        out = np.array(out) * np.array(n["Tint"].inputs[7].default_value[:3]) * cast * (1 + f * (near - 1))
    if "Coast" in n:
        out = np.array(out) + np.array(n["Coast"].inputs[7].default_value[:3])
    fit = np.linalg.lstsq(np.stack([np.cos(way), np.sin(way), np.ones_like(way)], 1), np.array(out) * k, rcond=None)[0]
    for i, c in enumerate("RGB"):
        old, new = g.nodes["Takes " + c].inputs[1], float(-TAKES[i] * amount)
        if abs(old.default_value - new) > 1e-9:
            old.default_value = new
        old = g.nodes["Sky " + c].inputs[1]
        if max(abs(a - b) for a, b in zip(old.default_value, fit[:, i])) > 1e-5:
            old.default_value = fit[:, i]
