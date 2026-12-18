"""Render diagnostics or final views with local Cycles/OptiX."""
import bpy, argparse, sys
from pathlib import Path
from mathutils import Vector

parser=argparse.ArgumentParser()
parser.add_argument("--diagnostics",action="store_true")
parser.add_argument("--final",action="store_true")
parser.add_argument("--preview",action="store_true")
parser.add_argument("--view",choices=("all","full","front","quarter","macro"),default="all")
args=parser.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else [])
root=Path(bpy.data.filepath).resolve().parents[1]
scene=bpy.context.scene
cp=bpy.context.preferences.addons["cycles"].preferences
cp.compute_device_type="OPTIX"
cp.get_devices()
for d in cp.devices: d.use=d.type=="OPTIX"
assert any(d.use for d in cp.devices), "OptiX device unavailable"
scene.render.engine="CYCLES"
scene.cycles.device="GPU"
scene.render.resolution_percentage=100
scene.cycles.samples=32 if args.diagnostics or args.preview else 192
scene.cycles.adaptive_threshold=.04 if args.diagnostics or args.preview else .008
scene.render.image_settings.file_format="PNG"
scene.render.image_settings.color_mode="RGB"

def render(name,cam,res,dest):
    layer_name="Three-quarter" if cam=="CAM_Photo_ThreeQuarter" else "Front and macro"
    if layer_name in scene.view_layers:
        bpy.context.window.view_layer=scene.view_layers[layer_name]
    scene.camera=bpy.data.objects[cam] if isinstance(cam,str) else cam
    scene.render.resolution_x,scene.render.resolution_y=res
    scene.render.filepath=str(dest/(name+".png"))
    print("RENDER",name,flush=True)
    bpy.ops.render.render(write_still=True)

if args.diagnostics:
    dest=root/"renders"/"diagnostics"; dest.mkdir(parents=True,exist_ok=True)
    product_parts=["Bottle_Label","Bottle_BackLabel","Bottle_Capsule","Bottle_Cork"]
    for n in product_parts+["Bottle_Wine"]: bpy.data.objects[n].hide_render=True
    render("01_empty_glass","CAM_Photo_Front",(600,900),dest)
    bpy.data.objects["Bottle_Wine"].hide_render=False
    render("02_filled_glass","CAM_Photo_Front",(600,900),dest)
    mats=[bpy.data.materials["Optics | wine absorption boundary"]]
    def density(value):
        for mat in mats:
            v=next(n for n in mat.node_tree.nodes if n.type=="VOLUME_ABSORPTION")
            v.inputs["Density"].default_value=value
    for value in (95,245):
        density(value)
        render("03_absorption_"+str(value),"CAM_Photo_Front",(600,900),dest)
    density(175)
    rig=bpy.data.collections["STUDIO | Photographic"]
    saved={o.name:o.hide_render for o in rig.objects}
    for o in rig.objects:
        if o.type=="LIGHT" or o.name.startswith(("Key | broad","Rim | narrow")):
            o.hide_render=not o.name.startswith(("Back | ruby","Background | wash"))
    render("04_backlight","CAM_Photo_Front",(600,900),dest)
    for o in rig.objects: o.hide_render=saved[o.name]
    for n in product_parts: bpy.data.objects[n].hide_render=False
    camdata=bpy.data.cameras.new("Capsule diagnostic")
    cam=bpy.data.objects.new("Capsule diagnostic",camdata); rig.objects.link(cam)
    cam.location=(.045,-.20,.30)
    cam.rotation_euler=(Vector((0,0,.285))-cam.location).to_track_quat("-Z","Y").to_euler()
    camdata.lens=95; camdata.sensor_fit="VERTICAL"; camdata.sensor_height=32
    render("05_capsule",cam,(700,875),dest)
    render("06_label_foil","CAM_Photo_Macro",(700,875),dest)
else:
    dest=(root.parents[1]/"work"/"photo_previews") if args.preview else root/"renders"
    dest.mkdir(parents=True,exist_ok=True)
    for key,cam,res in [
        ("front","CAM_Photo_Front",(2400,3600)),
        ("quarter","CAM_Photo_ThreeQuarter",(2400,3600)),
        ("macro","CAM_Photo_Macro",(2400,3000))]:
        if args.view=="full" and key=="macro": continue
        if args.view not in ("all","full",key): continue
        if args.preview: res=(600,900) if key!="macro" else (800,1000)
        render("004_photo_"+key,cam,res,dest)
