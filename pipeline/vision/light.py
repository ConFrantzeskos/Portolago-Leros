"""Sun, sky and air over Lakki. Needs only Blender."""

from datetime import date
from math import acos, asin, cos, degrees, radians, sin

import bpy
from mathutils import Vector

LAT = 37.13


def sun_at(day, hour):
    """Return the sun's height and compass bearing in degrees, by local solar time."""
    n = date.fromisoformat(day).timetuple().tm_yday
    d = radians(23.45) * sin(radians(360 * (284 + n) / 365))
    lat, h = radians(LAT), radians(15 * (hour - 12))
    up = asin(sin(lat) * sin(d) + cos(lat) * cos(d) * cos(h))
    c = (sin(d) - sin(up) * sin(lat)) / (cos(up) * cos(lat))
    az = degrees(acos(max(-1, min(1, c))))
    return degrees(up), az if hour < 12 else 360 - az


def setup(scene):
    """Make one sky and one sun, which light() then moves."""
    w = bpy.data.worlds.new("Aegean sky")
    w.use_nodes = True
    n, l = w.node_tree.nodes, w.node_tree.links
    sky = n.new("ShaderNodeTexSky")
    sky.name, sky.sky_type, sky.sun_disc = "Sky", "NISHITA", False
    sky.altitude, sky.air_density, sky.ozone_density = 5, 1.0, 1.3
    # Thin high cloud, drawn on a flat layer overhead.
    at = n.new("ShaderNodeTexCoord")
    part = n.new("ShaderNodeSeparateXYZ")
    l.new(at.outputs["Generated"], part.inputs[0])
    lift = n.new("ShaderNodeMath")
    lift.operation, lift.inputs[1].default_value = "ADD", 0.10
    l.new(part.outputs["Z"], lift.inputs[0])
    flat = n.new("ShaderNodeCombineXYZ")
    for i, k in enumerate((0.55, 1.5)):
        q = n.new("ShaderNodeMath")
        q.operation = "DIVIDE"
        l.new(part.outputs[i], q.inputs[0])
        l.new(lift.outputs[0], q.inputs[1])
        m = n.new("ShaderNodeMath")
        m.operation, m.inputs[1].default_value = "MULTIPLY", k
        l.new(q.outputs[0], m.inputs[0])
        l.new(m.outputs[0], flat.inputs[i])
    cloud = n.new("ShaderNodeTexNoise")
    cloud.name = "Cloud"
    cloud.noise_dimensions = "4D"
    for k, v in (("Scale", 1.15), ("Detail", 9.0), ("Roughness", 0.62), ("Distortion", 0.55)):
        cloud.inputs[k].default_value = v
    l.new(flat.outputs[0], cloud.inputs["Vector"])
    band = n.new("ShaderNodeMapRange")
    band.name, band.interpolation_type = "Cloud cover", "SMOOTHSTEP"
    band.inputs["From Min"].default_value, band.inputs["From Max"].default_value = 0.50, 0.82
    band.inputs["To Max"].default_value = 0.62
    l.new(cloud.outputs[0], band.inputs[0])
    fade = n.new("ShaderNodeMapRange")
    fade.inputs["From Min"].default_value, fade.inputs["From Max"].default_value = 0.02, 0.22
    l.new(part.outputs["Z"], fade.inputs[0])
    share = n.new("ShaderNodeMath")
    share.operation = "MULTIPLY"
    l.new(band.outputs[0], share.inputs[0])
    l.new(fade.outputs[0], share.inputs[1])
    mix = n.new("ShaderNodeMix")
    mix.name, mix.data_type = "Cloud mix", "RGBA"
    l.new(share.outputs[0], mix.inputs[0])
    l.new(sky.outputs[0], mix.inputs[6])
    l.new(mix.outputs[2], n["Background"].inputs[0])
    scene.world = w
    sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", "SUN"))
    sun.data.angle = radians(0.53)
    scene.collection.objects.link(sun)
    v = scene.view_settings
    v.view_transform, v.look = "AgX", "AgX - Medium High Contrast"


def light(scene, day="1938-04-21", hour=15.5, haze=0.7, exposure=-0.75, sky=0.20, sun=5.4, turn=0.0):
    """Set the time of day. The sun reddens and weakens as it drops.

    turn is the angle in degrees from the scene's x axis to its true east."""
    up, bearing = sun_at(day, hour)
    bearing += turn
    n = scene.world.node_tree.nodes
    n["Sky"].sun_elevation, n["Sky"].sun_rotation = radians(max(up, -4)), radians(bearing)
    n["Sky"].dust_density = haze
    n["Background"].inputs[1].default_value = sky
    low = max(0.0, min(1.0, 1 - up / 28)) ** 1.6
    glow = (7.6 * (1 - 0.25 * low), 7.2 * (1 - 0.55 * low), 6.9 * (1 - 0.72 * low), 1)
    n["Cloud mix"].inputs[7].default_value = glow
    o = next(o for o in scene.objects if o.name.startswith("Sun") and o.type == "LIGHT")
    a, b = radians(max(up, 0.3)), radians(bearing)
    o.rotation_euler = Vector((sin(b) * cos(a), cos(b) * cos(a), sin(a))).to_track_quat("Z", "Y").to_euler()
    o.data.energy = sun * max(0.0, min(1.0, (up + 0.5) / 14)) ** 0.7
    o.data.color = (1, 0.93 - 0.42 * low, 0.83 - 0.66 * low)
    scene.view_settings.exposure = exposure
    return up, bearing
