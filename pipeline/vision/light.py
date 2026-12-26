"""Sun, sky and air over Lakki. Needs only Blender.

Skies are photographs (CC0, Poly Haven) whose brightness was recorded in full.
Each one is used only when Lakki's sun stands close to the height it had when the
sky was photographed. prepare() measures the sun in the photograph and takes it
out. A lamp gives that light back, never stronger than clear_sun() allows, since
some of the photographs overstate it. Sunlight and shade then keep a true balance.
"""

import json
from datetime import date
from math import acos, asin, cos, degrees, exp, pi, radians, sin, sqrt
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

import veil

LAT = 37.13
LUM = np.array([0.2126, 0.7152, 0.0722])
DAY = "1939-03-28"
SKIES = {
    "clear low": "mpumalanga_veld_puresky", "clear": "syferfontein_18d_clear_puresky", "blue": "rustig_koppie_puresky",
    "blue soft": "qwantani_puresky", "high": "drakensberg_solitary_mountain_puresky", "cirrus": "rocky_ridge_puresky",
    "cloud low": "table_mountain_1_puresky", "cloud": "kloofendal_48d_partly_cloudy_puresky",
    "first": "syferfontein_6d_clear_puresky", "sunset": "qwantani_sunset_puresky", "dusk": "qwantani_dusk_2_puresky",
    "marsh": "mpumalanga_veld_puresky",       # "clear low" as it was photographed, for the reeds of lago-02, which the owner has passed
}
# "clear low" was photographed with a cold white balance: 90 degrees from a sun at 9 its blue stands at 2.1 of its green. A computed clear sky has 1.0 to 1.2
# there, "first" 1.5. And beside the sun it is white and too bright, where a clear evening sky is gold. So: a little less blue in what it lights, less again
# as the camera sees it, and gold and held back within 40 degrees of the sun.
RIGHT = {"clear low": dict(lit=(1.08, 1.0, 0.85), seen=(1.0, 1.0, 0.80), near=(0.84, 0.62, 0.46))}


def sun_at(day, hour):
    """Return the sun's height and compass bearing in degrees, by local solar time."""
    n = date.fromisoformat(day).timetuple().tm_yday
    d = radians(23.45) * sin(radians(360 * (284 + n) / 365))
    lat, h = radians(LAT), radians(15 * (hour - 12))
    up = asin(sin(lat) * sin(d) + cos(lat) * cos(d) * cos(h))
    c = (sin(d) - sin(up) * sin(lat)) / (cos(up) * cos(lat))
    az = degrees(acos(max(-1, min(1, c))))
    return degrees(up), az if hour < 12 else 360 - az


def clear_sun(up):
    """Sunlight against skylight on level ground under a clear sky, and the sun's colour.

    The ratio is the IES clear-sky illuminance model. The colour is sunlight after
    Rayleigh scattering, a light sea haze and ozone, balanced for noon daylight."""
    s = sin(radians(max(up, 0.5)))
    ratio = 127.5 * exp(-0.21 / s) * s / (0.8 + 15.5 * sqrt(s))
    mass = 1 / (s + 0.50572 * (max(up, 0.5) + 6.07995) ** -1.6364)
    c = np.array([1.06, 1.0, 0.95]) * np.exp(-np.array([0.153, 0.215, 0.323]) * (mass - 1.05))
    return ratio, c / (c @ LUM)


def write_hdr(path, rgb):
    """Save linear light, bottom row first, as a plain Radiance picture.

    Blender's own save applies the screen curve to a new picture, which would
    lift every shadow in the scene."""
    top = np.maximum(rgb.max(2), 1e-32)
    m, e = np.frexp(top)
    out = np.empty(rgb.shape[:2] + (4,), np.uint8)
    out[..., :3] = np.clip(rgb * (m * 256 / top)[..., None], 0, 255)
    out[..., 3] = np.clip(e + 128, 0, 255)
    h, w = rgb.shape[:2]
    path.write_bytes(f"#?RADIANCE\nFORMAT=32-bit_rle_rgbe\n\n-Y {h} +X {w}\n".encode() + out[::-1].tobytes())


def prepare(name, folder):
    """Split a photographed sky into a sky without its sun and the sunlight itself."""
    folder = Path(folder)
    note, clean = folder / f"{name}.json", folder / f"{name}_nosun.hdr"
    if note.exists() and clean.exists():
        return json.loads(note.read_text()), clean
    im = bpy.data.images.load(str(folder / f"{name}.hdr"))
    w, h = im.size
    a = np.empty(w * h * 4, np.float32)
    im.pixels.foreach_get(a)
    a = a.reshape(h, w, 4)
    rgb = a[..., :3]
    y = rgb @ np.array([0.2126, 0.7152, 0.0722], np.float32)
    lat = (np.arange(h) + 0.5) / h * pi - pi / 2
    lon = (np.arange(w) + 0.5) / w * 2 * pi
    j, i = np.unravel_index(np.argmax(y), y.shape)
    far = lambda up, az: np.arccos(np.clip(np.sin(lat)[:, None] * sin(up) + np.cos(lat)[:, None] * cos(up) * np.cos(lon[None] - az), -1, 1))
    # Settle on the centre of the brightest degree, then of the sun itself.
    up, az = lat[j], lon[i]
    solid = (2 * pi / w) * (pi / h) * np.cos(lat)[:, None]
    for reach in (0.03, 0.015):
        near = (far(up, az) < reach) * y * solid
        up = float((near.sum(1) * lat).sum() / near.sum())
        az = float(az + (near.sum(0) * np.angle(np.exp(1j * (lon - az)))).sum() / near.sum())
    d = far(up, az)
    r0, r1 = radians(1.6), radians(2.6)
    ring = rgb[(d > r0) & (d < r1)].mean(0)
    sun = ((rgb - ring) * (d < r0)[..., None] * solid[..., None]).sum((0, 1)).clip(0)
    low = np.sin(lat)[:, None].clip(0)
    k = np.clip((r1 - d) / (r1 - r0), 0, 1)[..., None]
    rgb[:] = rgb * (1 - k) + ring * k
    sky = (rgb * (low * solid)[..., None]).sum((0, 1))
    half = rgb[int(h * 0.5) + 1:int(h * 0.53)].reshape(-1, 3)
    write_hdr(clean, rgb)
    info = dict(up=degrees(up), az=degrees(az), sun=[float(x) for x in sun], sky=[float(x) for x in sky], horizon=[float(x) for x in np.median(half, 0)])
    note.write_text(json.dumps(info))
    bpy.data.images.remove(im)
    return info, clean


def seen(up):
    """How much of its colour the sky keeps, and how much brighter it is, as the camera sees it with the sun so many degrees up.

    Measured on daylight photographs of Leros. Against white plaster or pale cement in the sun the sky stands at 0.30 to 0.45, most often,
    and at 0.6 near the horizon on the sun's side; its colour is half to two thirds of full strength. That is the sky as it was photographed
    for us, nearly untouched. Once it was thinned to 0.72 and lifted by 1.70 at every hour. By day it then stood at 0.7 to 1.0, and white
    buildings looked grey before it. Towards evening the lens faces the light, and the paler sky is right."""
    k = min(max((up - 8) / 14, 0.0), 1.0)
    return 0.72 + 0.28 * k, 1.70 - 0.62 * k


def setup(scene, folder=None):
    """Make one photographed sky and one sun, which light() then sets."""
    w = bpy.data.worlds.new("Aegean sky")
    w.use_nodes = True
    n, l = w.node_tree.nodes, w.node_tree.links
    at = n.new("ShaderNodeTexCoord")
    turn = n.new("ShaderNodeMapping")
    turn.name = "Turn"
    tex = n.new("ShaderNodeTexEnvironment")
    tex.name, tex.interpolation = "Sky", "Cubic"
    tint = n.new("ShaderNodeMix")
    tint.name, tint.data_type, tint.blend_type = "Tint", "RGBA", "MULTIPLY"
    tint.inputs[0].default_value, tint.inputs[7].default_value = 1, (1, 1, 1, 1)
    l.new(at.outputs["Generated"], turn.inputs[0])
    l.new(turn.outputs[0], tex.inputs[0])
    l.new(tex.outputs[0], tint.inputs[6])
    # The camera sees the sky as photographed. Its light on the ground is a little less blue,
    # because a camera set for daylight does not record open shade as blue as it measures.
    ray, plain = n.new("ShaderNodeLightPath"), n.new("ShaderNodeHueSaturation")
    plain.name, plain.inputs["Saturation"].default_value = "Shade", 0.68
    see = n.new("ShaderNodeMix")
    see.data_type = "RGBA"
    l.new(tint.outputs[2], plain.inputs["Color"])
    l.new(ray.outputs["Is Camera Ray"], see.inputs[0])
    l.new(plain.outputs[0], see.inputs[6])
    # A photographed blue sky is paler than it measures, because the lens and the air between add light. seen() says by how much.
    pale = n.new("ShaderNodeHueSaturation")
    pale.name, pale.inputs["Saturation"].default_value, pale.inputs["Value"].default_value = "Seen", *seen(90)
    l.new(tint.outputs[2], pale.inputs["Color"])
    cast, glow = n.new("ShaderNodeMix"), n.new("ShaderNodeMix")
    for node, name in ((cast, "Cast"), (glow, "Glow")):
        node.name, node.data_type, node.blend_type = name, "RGBA", "MULTIPLY"
        node.inputs[0].default_value, node.inputs[7].default_value = 1, (1, 1, 1, 1)
    near, ease = n.new("ShaderNodeVectorMath"), n.new("ShaderNodeMapRange")
    near.name, near.operation, ease.interpolation_type = "Near", "DOT_PRODUCT", "SMOOTHSTEP"
    ease.inputs["From Min"].default_value, ease.inputs["From Max"].default_value = 0.643, 1.0      # 50 degrees from the sun, and the sun
    l.new(at.outputs["Generated"], near.inputs[0])
    l.new(near.outputs["Value"], ease.inputs["Value"])
    l.new(ease.outputs["Result"], glow.inputs[0])
    l.new(pale.outputs[0], cast.inputs[6])
    l.new(cast.outputs[2], glow.inputs[6])
    l.new(glow.outputs[2], see.inputs[7])
    l.new(see.outputs[2], n["Background"].inputs[0])
    w["folder"] = str(folder or Path(__file__).resolve().parents[2] / "work" / "vision" / "assets" / "skies")
    scene.world = w
    w.cycles.sampling_method, w.cycles.sample_map_resolution = "MANUAL", 1024
    sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", "SUN"))
    sun.data.angle = radians(0.53)
    scene.collection.objects.link(sun)


def light(scene, day=DAY, hour=16.5, sky="blue", exposure=0.0, turn=0.0, sun=1.0, air=1.0):
    """Set the day and hour, using the named photographed sky.

    Brightness is scaled so that a level white card in the open reads 1.0, which is
    how an incident light meter would set the camera. Exposure is then in stops.
    turn is the angle in degrees from the scene's x axis to its true east. air is how much haze lies between the camera and far things."""
    up, bearing = sun_at(day, hour)
    name = SKIES.get(sky, sky)
    info, clean = prepare(name, scene.world["folder"])
    if up > 3 and abs(up - info["up"]) > 14:
        print(f"SKY {name} was photographed with the sun at {info['up']:.0f} degrees, not {up:.0f}")
    n = scene.world.node_tree.nodes
    im = n["Sky"].image
    if not im or im.filepath != str(clean):
        n["Sky"].image = bpy.data.images.load(str(clean), check_existing=True)
        n["Sky"].image.colorspace_settings.name = "Linear Rec.709"
    b = bearing + turn
    # Longitude in the picture runs clockwise, starting from -x.
    here = degrees(np.arctan2(cos(radians(b)), sin(radians(b))))
    n["Turn"].inputs["Rotation"].default_value[2] = radians(180 - info["az"] - here)
    e_sky = float(np.array(info["sky"]) @ LUM)
    shone = float(np.array(info["sun"]) @ LUM) * sin(radians(max(info["up"], 1))) / e_sky
    clear, colour = clear_sun(up)
    ratio = min(shone, clear) * sun if up > 0 else 0.0
    k = pi / (e_sky * (1 + ratio))
    n["Background"].inputs[1].default_value = k
    o = next(o for o in scene.objects if o.name.startswith("Sun") and o.type == "LIGHT")
    a, r = radians(max(up, 0.2)), radians(b)
    o.rotation_euler = Vector((sin(r) * cos(a), cos(r) * cos(a), sin(a))).to_track_quat("Z", "Y").to_euler()
    if "Glow" in n:      # towns built before 26 December have none
        n["Near"].inputs[1].default_value = (sin(r) * cos(a), cos(r) * cos(a), sin(a))
        for node, key in (("Tint", "lit"), ("Cast", "seen"), ("Glow", "near")):
            n[node].inputs[7].default_value = (*RIGHT.get(sky, {}).get(key, (1, 1, 1)), 1)
    o.data.color = tuple(colour / colour.max())
    o.data.energy = float(k * ratio * e_sky / sin(a) * colour.max())
    for key, value in zip(("Saturation", "Value"), seen(up)):
        if abs(n["Seen"].inputs[key].default_value - value) > 1e-6:
            n["Seen"].inputs[key].default_value = value
    veil.tune(scene, name, air)
    v = scene.view_settings
    v.view_transform, v.look, v.exposure = "AgX", "AgX - Medium High Contrast", exposure
    return up, bearing
