"""Isolate a faint reflection in the unlabelled optical test."""
import bpy
from pathlib import Path
scene=bpy.context.scene
cp=bpy.context.preferences.addons["cycles"].preferences
cp.compute_device_type="OPTIX"; cp.get_devices()
for d in cp.devices: d.use=d.type=="OPTIX"
assert any(d.use for d in cp.devices)
scene.cycles.device="GPU"; scene.cycles.samples=48; scene.cycles.adaptive_threshold=.025
scene.camera=bpy.data.objects["CAM_Photo_Front"]
scene.render.resolution_x=600; scene.render.resolution_y=900; scene.render.resolution_percentage=100
for n in ("Bottle_Label","Bottle_BackLabel","Bottle_Capsule","Bottle_Cork"):
    bpy.data.objects[n].hide_render=True
dest=Path(bpy.data.filepath).resolve().parents[3]/"work"/"refraction_tests"
dest.mkdir(parents=True,exist_ok=True)
key=bpy.data.objects["Key | broad lateral"]
rim=bpy.data.objects["Rim | narrow strip"]
for name,kh,rh in [("key_only",False,True),("rim_only",True,False),("both",False,False)]:
    key.hide_render=kh; rim.hide_render=rh
    scene.render.filepath=str(dest/(name+".png")); bpy.ops.render.render(write_still=True)
    print(name,flush=True)
