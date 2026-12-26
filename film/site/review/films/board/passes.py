"""Write lossless colour and true coverage, in the same render as the lighting study.
Uses the same depth, scene-linear EXR and Cryptomatte convention as overlay.draw.
This entry accepts a staged parcel and never changes the Cycles device.
"""
from stage import s, shoot, develop, out, bpy, Matrix, np, Image


def capture(name, eye, target, lens, fstop, trim):
    folder = out / name
    masks = folder / "masks"
    masks.mkdir(parents=True, exist_ok=True)
    assert s.cycles.device == 'CPU' and s.render.threads == 3
    layer = s.view_layers[0]
    layer.use_pass_z = True
    layer.pass_alpha_threshold = .02
    layer.use_pass_cryptomatte_object = layer.use_pass_cryptomatte_material = True
    layer.pass_cryptomatte_depth = 6
    s.use_nodes = True
    tree = s.node_tree
    tree.nodes.clear()
    new = tree.nodes.new
    src = new("CompositorNodeRLayers")
    tree.links.new(src.outputs['Image'], new("CompositorNodeComposite").inputs[0])

    def channel(label, socket):
        node = new("CompositorNodeOutputFile")
        node.base_path = str(masks)
        node.format.file_format = "OPEN_EXR"
        node.format.color_mode = "RGB"
        node.format.color_depth = "32" if label == "depth" else "16"
        node.file_slots[0].path = label + "_"
        tree.links.new(socket, node.inputs[0])

    def matte(label, prefixes, material=False):
        source = bpy.data.materials if material else s.objects
        names = [o.name for o in source if o.name.startswith(prefixes)]
        if not names or any(',' in i for i in names):
            raise ValueError((label,names))
        m = new("CompositorNodeCryptomatteV2")
        m.source, m.scene = "RENDER", s
        m.layer_name = layer.name + (".CryptoMaterial" if material else ".CryptoObject")
        m.matte_id = ",".join(names)
        tree.links.new(src.outputs['Image'], m.inputs["Image"])
        channel(label, m.outputs["Matte"])
        print("IDs", label, len(names), flush=True)

    channel("depth", src.outputs["Depth"])
    matte("green", ("Date palm leaflets", "Date palm dead leaflets"), True)
    matte("table", ("A place at supper", "Coffee left on the table", "The bill under a glass", "Open wine"))
    matte("columns", ("16 • market_column_",))
    matte("trunks", ("Date palm boots", "Date palm cuts", "Date palm fibre"), True)
    shoot.aim(shoot.camera(s), Matrix(), eye, target, lens, fstop, False)
    s.render.filepath = str(folder / "plate.exr")
    bpy.ops.render.render(write_still=True)
    im = develop.develop(shoot.read(s.render.filepath), trim=trim, warmth=.32, colour=1.05)
    Image.fromarray(im).save(folder / "plate.png")
    for label in ("depth", "green", "table", "columns", "trunks"):
        path = masks / f"{label}_{s.frame_current:04d}.exr"
        plane = shoot.read(path)[...,0]
        if plane.shape != im.shape[:2]:
            raise ValueError(label)
        if label == "depth":
            np.save(folder / "depth.npy",plane)
            continue
        mask = np.round(np.clip(plane,0,1)*255).astype(np.uint8)
        Image.fromarray(mask).save(masks / f"{label}.png")
        print("MASK", label, "total visible area in pixels", round(mask.sum()/255),flush=True)
