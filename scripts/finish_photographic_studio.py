"""Apply the selected optical test and finish the print lighting."""
import bpy
from pathlib import Path
from mathutils import Vector
assert Path(bpy.data.filepath).name=="004_photorealistic_bottle.blend"
def absorption(name):
    return next(n for n in bpy.data.materials[name].node_tree.nodes if n.type=="VOLUME_ABSORPTION")
g=absorption("Optics | glass to air 1.500")
g.inputs["Color"].default_value=(.05,.40,.05,1)
g.inputs["Density"].default_value=220
w=absorption("Optics | wine absorption boundary")
w.inputs["Color"].default_value=(.35,.015,.05,1)
w.inputs["Density"].default_value=235
back=bpy.data.objects["Back | diffused transmission"]
next(n for n in back.data.materials[0].node_tree.nodes if n.type=="EMISSION").inputs["Strength"].default_value=1.5
bpy.data.objects["Background | wash"].data.energy=55

gold=bpy.data.node_groups["Cavallo | gold foil shader"]
bs=next(n for n in gold.nodes if n.type=="BSDF_PRINCIPLED")
bs.inputs["Base Color"].default_value=(.72,.42,.12,1)
fill=bpy.data.objects["Print | frontal fill"]
fill.visible_glossy=False
fill.data.specular_factor=0
fill.data.energy=.65
foil=bpy.data.objects["Foil | oblique accent"]
foil.location=(.23,-.18,.14)
foil.rotation_euler=(Vector((0,-.038,.12))-foil.location).to_track_quat("-Z","Y").to_euler()
foil.data.size=.045; foil.data.size_y=.22; foil.data.energy=.13

rig=bpy.data.collections["STUDIO | Photographic"]
rec=bpy.data.collections.new("LINK | rear paper")
rec.objects.link(bpy.data.objects["Bottle_BackLabel"])
d=bpy.data.lights.new("Rear paper | fill","AREA")
d.shape="RECTANGLE"; d.size=.20; d.size_y=.24; d.energy=.4
ob=bpy.data.objects.new("Rear paper | fill",d); rig.objects.link(ob)
ob.location=(0,.36,.21)
ob.rotation_euler=(Vector((0,.037,.12))-ob.location).to_track_quat("-Z","Y").to_euler()
ob.light_linking.receiver_collection=rec
ob.visible_glossy=False; ob.visible_transmission=False
d.specular_factor=0; d.transmission_factor=0
cap=bpy.data.objects["Bottle_Capsule"].data.materials[0].node_tree
rough=next(n for n in cap.nodes if n.type=="MAP_RANGE")
rough.inputs["To Min"].default_value=.27
rough.inputs["To Max"].default_value=.38
v=bpy.context.preferences.filepaths.save_version
try:
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
finally: bpy.context.preferences.filepaths.save_version=v
print("Selected optical balance saved")
