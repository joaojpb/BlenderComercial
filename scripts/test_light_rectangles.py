"""Locate the source of the hard reflections in the finished framing."""
import bpy
from pathlib import Path
scene=bpy.context.scene
cp=bpy.context.preferences.addons["cycles"].preferences
cp.compute_device_type="OPTIX"; cp.get_devices()
for d in cp.devices: d.use=d.type=="OPTIX"
scene.cycles.device="GPU"; scene.cycles.samples=32; scene.cycles.adaptive_threshold=.04
scene.camera=bpy.data.objects["CAM_Photo_Front"]
scene.render.resolution_x=600; scene.render.resolution_y=900; scene.render.resolution_percentage=100
dest=Path(bpy.data.filepath).resolve().parents[3]/"work"/"rectangle_tests"
dest.mkdir(parents=True,exist_ok=True)
names=["Back | ruby","Back | diffused transmission","Key | diffuse","Key | broad lateral","Rim | narrow strip"]
for name,off in [
    ("no_back",names[:2]),("no_area",["Back | ruby","Key | diffuse"]),
    ("no_panels",["Back | diffused transmission","Key | broad lateral","Rim | narrow strip"]),
    ("no_back_area",["Back | ruby"])]:
    for n in names: bpy.data.objects[n].hide_render=n in off
    scene.render.filepath=str(dest/(name+".png")); bpy.ops.render.render(write_still=True)
    print(name,flush=True)
