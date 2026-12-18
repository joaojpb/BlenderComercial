"""Render the 003 cameras locally. Pass -- --preview or -- --final [--view hero|macro|all]."""
import bpy, argparse, sys
from pathlib import Path
args=argparse.ArgumentParser()
args.add_argument("--preview",action="store_true")
args.add_argument("--final",action="store_true")
args.add_argument("--view",choices=["hero","macro","all"],default="all")
opt=args.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else [])
root=Path(bpy.data.filepath).resolve().parents[1]
scene=bpy.context.scene
cp=bpy.context.preferences.addons["cycles"].preferences
cp.compute_device_type="OPTIX"; cp.get_devices()
for d in cp.devices: d.use=d.type=="OPTIX"
assert any(d.use for d in cp.devices), "OptiX device unavailable"
scene.cycles.device="GPU"
scene.render.resolution_percentage=100
preview=not opt.final
scene.render.resolution_x=800 if preview else 2400
scene.render.resolution_y=1000 if preview else 3000
scene.cycles.samples=48 if preview else 192
scene.cycles.adaptive_threshold=.025 if preview else .008
scene.render.image_settings.file_format="PNG"
dest=(root.parents[1]/"work"/"studio_previews") if preview else root/"renders"
dest.mkdir(parents=True,exist_ok=True)
for key,camera,filename in [("hero","CAM_Hero_Product","003_hero_product.png"),
                            ("macro","CAM_Macro_Label","003_macro_label.png")]:
    if opt.view not in ("all",key): continue
    scene.camera=bpy.data.objects[camera]
    scene.render.filepath=str(dest/filename)
    print("RENDER",key,scene.render.filepath,flush=True)
    bpy.ops.render.render(write_still=True)
