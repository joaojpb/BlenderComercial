"""Apply the selected wine absorption and smooth the seamless sweep."""
import bpy, math
from pathlib import Path
from mathutils import Vector
assert Path(bpy.data.filepath).name=="004_photorealistic_bottle.blend"
wine=bpy.data.materials["Optics | wine absorption boundary"]
v=next(n for n in wine.node_tree.nodes if n.type=="VOLUME_ABSORPTION")
v.inputs["Color"].default_value=(.55,.015,.05,1)
v.inputs["Density"].default_value=175
back=bpy.data.objects["Back | diffused transmission"]
back.location=(.13,.23,.19)
back.rotation_euler=(Vector((0,0,.15))-back.location).to_track_quat("-Z","Y").to_euler()
next(n for n in back.data.materials[0].node_tree.nodes if n.type=="EMISSION").inputs["Strength"].default_value=3

cap=bpy.data.objects["Bottle_Capsule"]
for v in cap.data.vertices:
    x,y,z=v.co
    r=math.hypot(x,y)
    if r>.01:
        bead=.000032*math.exp(-((z-.260)/.00045)**2)+.000023*math.exp(-((z-.262)/.00045)**2)
        v.co.x*=1+bead/r; v.co.y*=1+bead/r
cap.data.update()

stage=bpy.data.objects["Seamless | contact surface"]
profile=[(-2+2.18*j/16,-.00004) for j in range(17)]
for j in range(1,97):
    a=math.pi*.5*j/96
    profile.append((.18+.45*math.sin(a),.44996-.45*math.cos(a)))
profile.append((.63,2))
verts=[(x,y,z) for y,z in profile for x in (-2,2)]
faces=[(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(profile)-1)]
old=stage.data
me=bpy.data.meshes.new("Seamless | continuous sweep")
me.from_pydata(verts,[],faces); me.update()
me.materials.append(old.materials[0]); stage.data=me
for f in me.polygons: f.use_smooth=True
if old.users==0: bpy.data.meshes.remove(old)
wash=bpy.data.objects["Background | wash"]
wash.location=(0,.28,.65)
wash.rotation_euler=(Vector((0,.63,.45))-wash.location).to_track_quat("-Z","Y").to_euler()

rig=bpy.data.collections["STUDIO | Photographic"]
d=bpy.data.lights.new("Paper | grazing fill","AREA")
d.shape="RECTANGLE"; d.size=.035; d.size_y=.20; d.energy=.15
ob=bpy.data.objects.new("Paper | grazing fill",d); rig.objects.link(ob)
ob.location=(-.22,-.075,.13)
ob.rotation_euler=(Vector((0,-.038,.12))-ob.location).to_track_quat("-Z","Y").to_euler()
rec=bpy.data.collections.new("LINK | paper grazing")
rec.objects.link(bpy.data.objects["Bottle_Label"])
ob.light_linking.receiver_collection=rec
ob.visible_glossy=False; ob.visible_transmission=False
d.specular_factor=0; d.transmission_factor=0

v=bpy.context.preferences.filepaths.save_version
try:
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
finally: bpy.context.preferences.filepaths.save_version=v
print("Photographic scene finalized")
