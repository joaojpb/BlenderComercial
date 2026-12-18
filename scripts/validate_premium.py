"""Check 002 against 001 without saving changes to either scene."""
import bpy, bmesh, hashlib, json
from pathlib import Path
from mathutils.bvhtree import BVHTree
root=Path(__file__).resolve().parents[1]
assert Path(bpy.data.filepath).name=="002_premium_wine_bottle.blend"
def fingerprint(mesh):
    return hashlib.sha256(b"".join(bytes(str(tuple(v.co)),"ascii") for v in mesh.vertices)).hexdigest()
with bpy.data.libraries.load(str(root/"scenes"/"001_base_wine_bottle.blend")) as (src,dst):
    dst.objects=["Bottle_Glass"]
original=dst.objects[0]
unchanged=fingerprint(original.data)==fingerprint(bpy.data.objects["Bottle_Glass"].data)
assert unchanged
dg=bpy.context.evaluated_depsgraph_get()
def tree(name):
    ob=bpy.data.objects[name].evaluated_get(dg); me=ob.to_mesh()
    b=BVHTree.FromPolygons([ob.matrix_world @ v.co for v in me.vertices],
                           [tuple(p.vertices) for p in me.polygons])
    ob.to_mesh_clear()
    return b
glass=tree("Bottle_Glass")
intersections={n:len(glass.overlap(tree(n))) for n in
    ("Bottle_Wine","Bottle_Cork","Bottle_Capsule","Bottle_Label","Bottle_BackLabel")}
bm=bmesh.new(); bm.from_mesh(bpy.data.objects["Bottle_Wine"].data)
volume=bm.calc_volume(signed=True)*1e6
open_edges=sum(not e.is_manifold for e in bm.edges); bm.free()
report={"glass_vertices_unchanged":unchanged,"glass_surface_intersections":intersections,
    "wine_volume_ml":round(volume,2),"wine_nonmanifold_edges":open_edges,
    "air_gap_mm":bpy.context.scene["Air gap to cork mm"],
    "label_uv":bpy.data.objects["Bottle_Label"].data.uv_layers.active.name,
    "packed_images":[i.name for i in bpy.data.images if i.packed_file]}
assert not any(intersections.values()) and open_edges==0
(root/"references"/"premium_validation.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
print(json.dumps(report))
