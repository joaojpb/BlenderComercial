"""Validate a saved bottle scene and render a local preview in a separate process."""
import bpy, bmesh, os, json
from mathutils import Vector
root=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
scene=bpy.context.scene
report={}
for name in ("Bottle_Glass","Bottle_Wine","Bottle_Capsule","Bottle_Cork","Bottle_Label","Bottle_BackLabel"):
    ob=bpy.data.objects[name]
    bm=bmesh.new(); bm.from_mesh(ob.data)
    report[name]={"dimensions_mm":[round(x*1000,3) for x in ob.dimensions],
        "min_z_mm":round(min((ob.matrix_world @ v.co).z for v in bm.verts)*1000,4),
        "nonmanifold_edges":sum(not e.is_manifold for e in bm.edges),
        "vertices":len(bm.verts)}
    bm.free()
assert abs(bpy.data.objects["Bottle_Glass"].dimensions.z-.3)<1e-6
assert report["Bottle_Glass"]["min_z_mm"] == 0
assert report["Bottle_Glass"]["nonmanifold_edges"] == 0
report["nominal_wine_ml"]=scene["Nominal wine volume mL"]
report["blender"]=bpy.app.version_string
report["engine"]=scene.render.engine
report["device"]=scene.cycles.device
with open(os.path.join(root,"references","validation.json"),"w",encoding="utf-8") as f:
    json.dump(report,f,indent=2)
print("VALIDATION",json.dumps(report))
scene.render.resolution_x=540; scene.render.resolution_y=660
scene.render.resolution_percentage=100
scene.cycles.samples=24
scene.render.image_settings.file_format="PNG"
scene.render.filepath=os.path.join(root,"renders","001_preview.png")
bpy.ops.render.render(write_still=True)
