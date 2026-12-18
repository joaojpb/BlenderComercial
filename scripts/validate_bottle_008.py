import bpy
import bmesh
import sys
from mathutils import Vector
args=sys.argv[sys.argv.index("--")+1:]
out=args[0]
test="--test" in args
s=bpy.context.scene
print("CAMERA",s.camera.name,"LAYER",bpy.context.view_layer.name,flush=True)
for name in ("Bottle_Glass","Bottle_Wine","Bottle_Cork","Bottle_Capsule"):
    ob=bpy.data.objects[name]
    bm=bmesh.new(); bm.from_mesh(ob.data)
    bad=sum(not e.is_manifold for e in bm.edges)
    inconsistent=sum(e.is_manifold and not e.is_contiguous for e in bm.edges)
    vol=bm.calc_volume(signed=True)*1e6
    print("MESH",name,"nonmanifold",bad,"inconsistent",inconsistent,"volume_mL",round(vol,4),flush=True)
    assert bad==0 and inconsistent==0 and vol>0
    if name=="Bottle_Wine": assert abs(vol-750)<1
    if name=="Bottle_Glass":
        assert abs(max(v.co.z for v in bm.verts)-.302)<1e-5
        assert abs(max((v.co.x**2+v.co.y**2)**.5 for v in bm.verts)-.0377)<1e-5
        assert min(v.co.z for v in bm.verts)>=-1e-7
    bm.free()
assert "LabelUV" in bpy.data.objects["Bottle_Label"].data.uv_layers
s.render.engine="CYCLES"
cp=bpy.context.preferences.addons["cycles"].preferences
cp.compute_device_type="OPTIX"; cp.get_devices()
gpu=any(d.type=="OPTIX" for d in cp.devices)
for d in cp.devices: d.use=d.type=="OPTIX"
s.cycles.device="GPU" if gpu else "CPU"
s.cycles.samples=32 if test else 96
s.cycles.use_denoising=True
s.render.resolution_x=600 if test else 1200
s.render.resolution_y=900 if test else 1800
s.render.resolution_percentage=100
s.render.filepath=out
print("RENDER_008",flush=True)
bpy.ops.render.render(write_still=True)
