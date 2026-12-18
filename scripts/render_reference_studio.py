"""Render the two centered reference views in a background Blender process."""
import bpy, sys, argparse
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument("--final",action="store_true")
parser.add_argument("--optix",action="store_true")
parser.add_argument("--view",choices=["all","product","label"],default="all")
args = parser.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else [])
root = Path(bpy.data.filepath).resolve().parents[1]
scene = bpy.context.scene
scene.render.engine = "CYCLES"
if args.optix:
    cp = bpy.context.preferences.addons["cycles"].preferences
    cp.compute_device_type = "OPTIX"
    cp.get_devices()
    for device in cp.devices: device.use = device.type == "OPTIX"
    assert any(d.use for d in cp.devices), "OptiX unavailable"
    scene.cycles.device = "GPU"
else:
    scene.cycles.device = "CPU"
    scene.render.threads_mode = "FIXED"
    scene.render.threads = 4
scene.render.resolution_percentage = 100
scene.cycles.samples = 128 if args.final else 32
scene.cycles.adaptive_threshold = .01 if args.final else .035
dest = root/"renders" if args.final else root.parents[1]/"work"/"reference_previews"
dest.mkdir(parents=True,exist_ok=True)
for name,cam,preview,full in [
    ("004_reference_product","CAM_Reference_Product",(480,1067),(1440,3200)),
    ("004_reference_label","CAM_Reference_Label",(640,800),(2400,3000))]:
    if args.view != "all" and not name.endswith(args.view): continue
    scene.camera = bpy.data.objects[cam]
    scene.render.resolution_x,scene.render.resolution_y = full if args.final else preview
    scene.render.filepath = str(dest/(name+".png"))
    print("RENDER",name,scene.render.filepath,flush=True)
    bpy.ops.render.render(write_still=True)
