"""Small tiled PBR finishes in metres for the glTF copy. The Cycles house keeps its own shaders."""
import re

import bpy
import numpy as np
from PIL import Image

import materials as M
import rooms

COLOURS = {}
REPLACEMENTS = {}
SRGB = M.srgb


def capture():
    """Record the first paint mixed in each Tree, before stains, grain and grout."""
    init = M.Tree.__init__
    active = None

    def start(t, name):
        nonlocal active
        init(t, name)
        active = t.mat.name

    def sample(hexa):
        if active:
            COLOURS.setdefault(active, hexa)
        return SRGB(hexa)

    M.Tree.__init__, M.srgb = start, sample


def finish(original, out):
    if original in REPLACEMENTS:
        return REPLACEMENTS[original]
    name = original.name
    if name.endswith("Sheet map of the island") or name == "Set dial":
        return original
    # These finishes mix their chips before the binder.
    base = {"Cement tile": rooms.WARM[0], "Ochre cement tile": rooms.OCHRES[0],
            "Grey cement tile": rooms.PALE[0], "Ground terrazzo": "cfc6b4",
            "Fine terrazzo": "dcd5c5", "Skirting terrazzo": "8b8070"}
    rgb = base.get(name, COLOURS.get(name))
    if not rgb:
        raise ValueError(f"Missing swatch for {name}")
    source = next((n for n in original.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
    rough = source.inputs["Roughness"].default_value if source else 0.86
    metal = source.inputs["Metallic"].default_value if source else 0
    alpha = 1
    if name in ("Glass", "Life • Lamp glass"):
        rough, alpha = 0.022, 0.065
    elif name == "White curtain":
        alpha = 0.69
    mat = bpy.data.materials.new("AN_" + re.sub("[^a-zA-Z0-9]+", "_", name))
    mat.use_nodes = True
    shader = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    shader.inputs["Base Color"].default_value = SRGB(rgb)
    shader.inputs["Roughness"].default_value = rough
    shader.inputs["Metallic"].default_value = metal
    if alpha < 1:
        shader.inputs["Alpha"].default_value = alpha
        mat.surface_render_method = "BLENDED"
    layer = colour_map(name, rgb)
    if layer is not None:
        path = out / (mat.name + ".png")
        Image.fromarray(layer[::-1]).save(path)
        pic = mat.node_tree.nodes.new("ShaderNodeTexImage")
        pic.image = bpy.data.images.load(str(path))
        mat.node_tree.links.new(pic.outputs["Color"], shader.inputs["Base Color"])
    print("PAINT", name, rgb, round(rough, 2), round(metal, 2), alpha)
    REPLACEMENTS[original] = mat
    return mat


def colour_map(name, rgb):
    """1.6 m swatches. Tile joints follow the INCIS sheet's grid without
    changing the width, direction or colour of the border laid in the mesh.
    """
    tile = "cement tile" in name.lower()
    wood = "walnut" in name.lower() or name == "Oiled oak"
    grain = "terrazzo" in name or name == "Graniglia"
    plaster = name.startswith("Limewash") or name in ("House render", "Cement plinth", "Window surround")
    linen = name in ("White curtain", "Heavy linen", "Washing")
    if not any((tile, wood, grain, plaster, linen)):
        return None
    n = 1024 if tile else 512
    rng = np.random.default_rng(1935 + sum(name.encode()))
    y, x = np.mgrid[:n, :n].astype("f") + 0.5

    def noise(nx, ny):
        # Smooth periodic lattice, so opposing tile edges meet.
        r = rng.standard_normal((ny, nx)).astype("f")
        u, v = x * nx / n, y * ny / n
        i, j = u.astype(int), v.astype(int)
        a, b = u - i, v - j
        a, b = a * a * (3 - 2 * a), b * b * (3 - 2 * b)
        row = lambda z: r[z, i] * (1 - a) + r[z, (i + 1) % nx] * a
        return row(j) * (1 - b) + row((j + 1) % ny) * b

    colour = np.array(SRGB(rgb)[:3], dtype="f")
    fine = rng.standard_normal(x.shape).astype("f")
    if tile:
        u, v = x * 8 / n, y * 8 / n
        i, j = u.astype(int), v.astype(int)
        alt = {"Red and white cement tile": "d8cbb1", "Yellow and white cement tile": "dccfb4"}.get(name, rgb)
        colour = np.where(((i + j) % 2)[..., None], SRGB(alt)[:3], colour)
        part = rng.uniform(.94, 1.035, (8, 8))[j, i]
        # Uneven polish, narrow worn joints and a darker grout.
        edge = np.minimum(np.abs(u - np.round(u)), np.abs(v - np.round(v)))
        shade = part + .018 * fine + .025 * noise(21, 21) - .045 * np.exp(-edge * 35)
        colour = np.where((edge < .0045)[..., None], SRGB("8a8172")[:3], colour)
    elif wood:
        shade = .94 + .073 * noise(5, 68) + .037 * noise(12, 230) + .019 * fine
    elif grain:
        shade = 1 + np.where(fine < -1.35, -.31, np.where(fine > 1.1, .15, .026 * fine))
    elif plaster:
        outside = name in ("House render", "Cement plinth")
        shade = 1 + .012 * noise(4, 4) + .006 * noise(40, 8) + .012 * fine
        if outside:
            shade -= .032 * np.maximum(noise(90, 4) - .75, 0)
    else:
        shade = .985 + .014 * noise(128, 5) + .015 * noise(7, 180) + .021 * fine
    linear = np.clip(colour * shade[..., None], 0, 1)
    return np.rint(255 * np.where(linear <= .0031308, 12.92 * linear,
                                   1.055 * linear ** (1 / 2.4) - .055)).astype("uint8")


def transfer(mesh, out):
    """Box projection at sheet scale. Keep the framed map and dial UVs."""
    if not mesh.uv_layers:
        uv = mesh.uv_layers.new(name="Sheet")
        xyz = np.empty(3 * len(mesh.vertices), "f")
        mesh.vertices.foreach_get("co", xyz)
        v = np.empty(len(mesh.loops), "i")
        mesh.loops.foreach_get("vertex_index", v)
        x, y, z = xyz.reshape(-1, 3)[v].T
        normals = np.empty(3 * len(mesh.polygons), "f")
        counts = np.empty(len(mesh.polygons), "i")
        mesh.polygons.foreach_get("normal", normals)
        mesh.polygons.foreach_get("loop_total", counts)
        side = np.repeat(np.abs(normals.reshape(-1, 3)).argmax(1), counts)
        values = np.column_stack((np.where(side == 0, y, x), np.where(side == 2, y, z)))
        uv.data.foreach_set("uv", (values / 1.6).ravel())
    for i, mat in enumerate(mesh.materials):
        mesh.materials[i] = finish(mat, out)
