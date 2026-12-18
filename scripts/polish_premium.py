"""Refresh artwork and balance softboxes after the first visual review of 002."""
import bpy
from pathlib import Path
root=Path(bpy.data.filepath).resolve().parents[1]
assert Path(bpy.data.filepath).name=="002_premium_wine_bottle.blend"
scene=bpy.context.scene
assert not scene.get("Premium lighting balanced",False), "Already balanced"
mat=bpy.data.materials["Cavallo | paper, ink and gold foil"]
for node in mat.node_tree.nodes:
    if node.type=="TEX_IMAGE" and node.image:
        stem=Path(node.image.filepath).stem
        path=root/"assets"/"labels"/(stem+".png")
        if not path.exists(): continue
        previous=node.image
        image=bpy.data.images.load(str(path),check_existing=False)
        if stem.endswith("Mask"): image.colorspace_settings.name="Non-Color"
        image.pack(); node.image=image
        if previous.users==0: bpy.data.images.remove(previous)
for ob in bpy.data.objects:
    if ob.type=="LIGHT": ob.data.energy /= 12
for name in ("Paper | ivory cotton fibre","Cavallo | paper, ink and gold foil"):
    for n in bpy.data.materials[name].node_tree.nodes:
        if n.type=="VECT_MATH" and n.operation=="MULTIPLY":
            n.inputs[1].default_value=(1,1,.55)
        if n.type=="BUMP":
            d=n.inputs["Distance"].default_value
            if abs(d-.000035)<1e-8 and abs(n.inputs["Strength"].default_value-.23)<.001:
                n.inputs["Strength"].default_value=.15
            if abs(d-.000012)<1e-8: n.inputs["Strength"].default_value=.13
        if n.type=="VALTORGB" and abs(n.color_ramp.elements[0].color[0]-.70)<.001:
            n.color_ramp.elements[0].color=(.76,.66,.49,1)
            n.color_ramp.elements[1].color=(.85,.76,.59,1)
scene["Premium lighting balanced"]=True
versions=bpy.context.preferences.filepaths.save_version
try:
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(root/"scenes"/"002_premium_wine_bottle.blend"))
finally: bpy.context.preferences.filepaths.save_version=versions
