"""Refine punt, fill volume, capsule and transmitted backlight after diagnostics."""
import bpy, math, numpy as np
from pathlib import Path
from mathutils import Vector
assert Path(bpy.data.filepath).name=="004_photorealistic_bottle.blend"

def smooth(x):
    x=np.clip(x,0,1)
    return x*x*(3-2*x)
def coordinates(ob):
    a=np.empty(len(ob.data.vertices)*3,dtype=np.float32)
    ob.data.vertices.foreach_get("co",a)
    return a.reshape((-1,3)).astype(np.float64)
def set_coordinates(ob,a):
    ob.data.vertices.foreach_set("co",a.astype(np.float32).ravel())
    ob.data.update()
def volume(mesh,co):
    mesh.calc_loop_triangles()
    ids=np.empty(len(mesh.loop_triangles)*3,dtype=np.int32)
    mesh.loop_triangles.foreach_get("vertices",ids)
    tri=co[ids.reshape((-1,3))]
    return np.einsum("ij,ij->i",tri[:,0],np.cross(tri[:,1],tri[:,2])).sum()/6

objects=[bpy.data.objects[n] for n in ("Bottle_Glass","Bottle_Wine")]
base=[]
for ob in objects:
    co=coordinates(ob)
    r=np.hypot(co[:,0],co[:,1])
    # Deepen the punt while keeping the contact ring at zero.
    co[:,2]+=.004*(1-smooth(r/.032))*(1-smooth((co[:,2]-.030)/.010))
    base.append(co)
def shoulder(co,delta):
    result=co.copy()
    z=co[:,2]
    weight=smooth((z-.165)/(.1824726531-.165))*(1-smooth((z-.2424726531)/(.259-.2424726531)))
    result[:,2]+=delta*weight
    return result
lo,hi=-.003,.003
for _ in range(32):
    mid=(lo+hi)/2
    if volume(objects[1].data,shoulder(base[1],mid))<.000750: lo=mid
    else: hi=mid
delta=(lo+hi)/2
for ob,co in zip(objects,base): set_coordinates(ob,shoulder(co,delta))
wine_volume=volume(objects[1].data,coordinates(objects[1]))*1e6

# Slightly stronger forming beads, shared by the inner and outer sleeve.
cap=bpy.data.objects["Bottle_Capsule"]
co=coordinates(cap)
r=np.hypot(co[:,0],co[:,1])
z=co[:,2]
extra=.000045*np.exp(-((z-.2857)/.00055)**2)+.000035*np.exp(-((z-.2880)/.00050)**2)
fac=np.where(r>1e-8,(r+extra)/np.maximum(r,1e-8),1)
co[:,0]*=fac; co[:,1]*=fac
set_coordinates(cap,co)
mat=cap.data.materials[0]
t=mat.node_tree
p=next(n for n in t.nodes if n.type=="BSDF_PRINCIPLED")
p.inputs["Metallic"].default_value=.93
noise=next(n for n in t.nodes if n.type=="TEX_NOISE")
coord=next(n for n in t.nodes if n.type=="TEX_COORD")
stretch=t.nodes.new("ShaderNodeVectorMath"); stretch.operation="MULTIPLY"; stretch.location=(-800,-220)
stretch.inputs[1].default_value=(1,1,.16)
t.links.new(coord.outputs["Object"],stretch.inputs[0]); t.links.new(stretch.outputs[0],noise.inputs["Vector"])
rough=next(n for n in t.nodes if n.type=="MAP_RANGE")
rough.inputs["To Min"].default_value=.19; rough.inputs["To Max"].default_value=.30

# An off-axis diffusing card is visible in transmission, giving a broad ruby edge.
src=bpy.data.objects["Key | broad lateral"]
ob=src.copy(); ob.data=src.data.copy()
src.users_collection[0].objects.link(ob); ob.name="Back | diffused transmission"
ob.location=(.16,.24,.17)
ob.rotation_euler=(Vector((0,0,.15))-ob.location).to_track_quat("-Z","Y").to_euler()
ob.scale=(.18/.32,.50/.72,1)
ob.visible_camera=False; ob.visible_transmission=True; ob.visible_glossy=False
mat=src.data.materials[0].copy(); mat.name="Back | soft transmission diffusion"
ob.data.materials.clear(); ob.data.materials.append(mat)
next(n for n in mat.node_tree.nodes if n.type=="EMISSION").inputs["Strength"].default_value=2.2

cam=bpy.data.objects["CAM_Photo_Macro"]
cam.location=(0,-.405,.120)
cam.rotation_euler=(Vector((0,-.03765,.120))-cam.location).to_track_quat("-Z","Y").to_euler()
scene=bpy.context.scene
scene["Wine fill measured mL"]=wine_volume
scene["Punt center depth mm"]=20
scene["Shoulder adjustment mm"]=delta*1000
v=bpy.context.preferences.filepaths.save_version
try:
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
finally: bpy.context.preferences.filepaths.save_version=v
print("Assembly refined. Wine volume",wine_volume,"mL; shoulder shift",delta*1000,"mm")
