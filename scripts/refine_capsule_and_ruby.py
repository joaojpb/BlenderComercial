"""Extend the formed sleeve and tune the off-axis transmitted light."""
import bpy
from pathlib import Path
assert Path(bpy.data.filepath).name=="004_photorealistic_bottle.blend"
cap=bpy.data.objects["Bottle_Capsule"]
for v in cap.data.vertices:
    z=v.co.z
    t=max(0,min(1,(z-.270)/.012))
    v.co.z-=.016*(1-t*t*(3-2*t))
cap.data.update()
back=bpy.data.objects["Back | diffused transmission"]
back.location.x=.21
em=next(n for n in back.data.materials[0].node_tree.nodes if n.type=="EMISSION")
em.inputs["Strength"].default_value=4
v=bpy.context.preferences.filepaths.save_version
try:
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
finally: bpy.context.preferences.filepaths.save_version=v
print("Sleeve and transmitted light refined")
