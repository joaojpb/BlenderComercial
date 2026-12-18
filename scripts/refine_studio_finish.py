"""Shorten the capsule sleeve to reveal the meniscus and suppress stray reflections."""
import bpy
from pathlib import Path
assert Path(bpy.data.filepath).name=="003_professional_studio.blend"
scene=bpy.context.scene
assert not scene.get("Studio finish refined",False)
cap=bpy.data.objects["Bottle_Capsule"]
for v in cap.data.vertices:
    z=v.co.z
    if z < .281:
        v.co.z=.270+(z-.258)*(.011/.023)
cap.data.update()
for name in ("Backdrop | wash","Top | capsule"):
    light=bpy.data.objects[name]
    light.visible_glossy=False; light.visible_transmission=False
floor=next(n for n in bpy.data.materials["Studio | charcoal satin"].node_tree.nodes
           if n.type=="BSDF_PRINCIPLED")
floor.inputs["Roughness"].default_value=.34
bpy.data.objects["Backlight | wine"].data.energy=.55
scene["Studio finish refined"]=True
v=bpy.context.preferences.filepaths.save_version
try:
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
finally: bpy.context.preferences.filepaths.save_version=v
