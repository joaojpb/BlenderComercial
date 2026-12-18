"""Render three local validation views from 002 using OptiX. Does not save scene changes."""
import bpy, os
from mathutils import Vector
from pathlib import Path
root=Path(__file__).resolve().parents[1]
scene=bpy.context.scene
prefs=bpy.context.preferences.addons["cycles"].preferences
prefs.compute_device_type="OPTIX"
prefs.get_devices()
for d in prefs.devices: d.use=(d.type=="OPTIX")
assert any(d.use and d.type=="OPTIX" for d in prefs.devices), "OptiX device unavailable"
scene.render.engine="CYCLES"; scene.cycles.device="GPU"; scene.cycles.samples=48
scene.cycles.use_denoising=True
scene.render.image_settings.file_format="PNG"
scene.render.resolution_percentage=100
print("OPTIX",[(d.name,d.type,d.use) for d in prefs.devices],flush=True)

def aim(obj,target):
    obj.rotation_euler=(Vector(target)-obj.location).to_track_quat("-Z","Y").to_euler()
def render(camera,width,height,name):
    scene.camera=bpy.data.objects[camera]
    scene.render.resolution_x=width; scene.render.resolution_y=height
    scene.render.filepath=str(root/"renders"/name)
    print("RENDER",name,flush=True)
    bpy.ops.render.render(write_still=True)

render("Product camera",1000,1250,"002_01_front.png")
render("Label close",1250,1308,"002_02_label.png")
soft=bpy.data.objects["Foil softbox"]
soft.location=(-.12,-.27,.14); aim(soft,(0,-.03765,.12))
soft.data.size=.23; soft.data.size_y=.25; soft.data.energy=.22
for name in ("Key strip","Fill","Rim strip"):
    bpy.data.objects[name].data.energy *= .45
render("Foil side close",1250,1308,"002_03_foil_side.png")
