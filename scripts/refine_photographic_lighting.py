"""Refine the photographic rig after inspecting the isolated optical tests."""
import bpy
from pathlib import Path
from mathutils import Vector

assert Path(bpy.data.filepath).name=="004_photorealistic_bottle.blend"
scene=bpy.context.scene
rig=bpy.data.collections["STUDIO | Photographic"]
for ob in rig.objects:
    if ob.type=="LIGHT":
        ob.visible_transmission=False
        ob.data.transmission_factor=0
    elif ob.name.startswith(("Key | broad","Rim | narrow")):
        ob.visible_transmission=False
back=bpy.data.objects["Back | ruby"]
back.location=(.075,.26,.17)
back.rotation_euler=(Vector((0,0,.15))-back.location).to_track_quat("-Z","Y").to_euler()
back.data.size=.16
back.data.size_y=.46
back.data.energy=.45
back.data.color=(1,.94,.90)
wash=bpy.data.objects["Background | wash"]
wash.data.energy=16
wash.data.size=1.1
wash.data.size_y=.8
bg=next(n for n in scene.world.node_tree.nodes if n.type=="BACKGROUND")
bg.inputs["Strength"].default_value=.28

def card(name,pos,target,w,h,color):
    mat=bpy.data.materials.new(name)
    mat.diffuse_color=(*color,1); mat.use_nodes=True
    bs=next(n for n in mat.node_tree.nodes if n.type=="BSDF_PRINCIPLED")
    bs.inputs["Base Color"].default_value=(*color,1)
    bs.inputs["Roughness"].default_value=.88
    me=bpy.data.meshes.new(name)
    me.from_pydata([(-w/2,-h/2,0),(w/2,-h/2,0),(w/2,h/2,0),(-w/2,h/2,0)],[],[(0,1,2,3)])
    me.update(); me.materials.append(mat)
    ob=bpy.data.objects.new(name,me); rig.objects.link(ob); ob.location=pos
    ob.rotation_euler=(Vector(target)-ob.location).to_track_quat("-Z","Y").to_euler()
    ob.visible_camera=False; ob.visible_transmission=False
    return ob
card("Flag | left",(-.48,.09,.16),(0,0,.15),.20,.65,(.008,.008,.008))
card("Flag | right",(.48,.09,.16),(0,0,.15),.20,.65,(.008,.008,.008))
card("Bounce | left",(-.38,-.09,.16),(0,0,.15),.12,.58,(.72,.72,.70))

v=bpy.context.preferences.filepaths.save_version
try:
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
finally: bpy.context.preferences.filepaths.save_version=v
print("Photographic lighting refined")
