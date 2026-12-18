"""Audit the closed optical meshes and reusable label setup."""
import bpy, bmesh, json
from pathlib import Path
root = Path(bpy.data.filepath).resolve().parents[1]
scene = bpy.context.scene
result = {"scene": "scenes/" + Path(bpy.data.filepath).name, "meshes": {}}
for name in ("Bottle_Glass", "Bottle_Wine", "Bottle_Cork", "Bottle_Capsule"):
    obj = bpy.data.objects[name]
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    volume = bm.calc_volume(signed=True) * abs(obj.matrix_world.to_3x3().determinant())
    result["meshes"][name] = {
        "non_manifold_edges": sum(not e.is_manifold for e in bm.edges),
        "inconsistent_edges": sum(e.is_manifold and not e.is_contiguous for e in bm.edges),
        "signed_volume_mL": round(volume * 1e6, 4),
    }
    bm.free()
glass = bpy.data.objects["Bottle_Glass"]
result["glass_dimensions_mm"] = [round(v * 1000, 3) for v in glass.dimensions]
result["wine_to_cork_gap_mm"] = round(
    (min((bpy.data.objects["Bottle_Cork"].matrix_world @ __import__("mathutils").Vector(v)).z
         for v in bpy.data.objects["Bottle_Cork"].bound_box)
     - max((bpy.data.objects["Bottle_Wine"].matrix_world @ __import__("mathutils").Vector(v)).z
           for v in bpy.data.objects["Bottle_Wine"].bound_box)) * 1000, 3)
result["label_uv"] = [uv.name for uv in bpy.data.objects["Bottle_Label"].data.uv_layers]
result["label_images_packed"] = {i.name: bool(i.packed_file) for i in bpy.data.images if i.name.startswith("Cavallo_")}
result["view_layers"] = [v.name for v in scene.view_layers]
result["optical_note"] = "The closed wine absorption volume overlaps the glass by 8 micrometres to prevent an artificial air gap. Interface IOR is selected in the glass shader."
assert all(m["non_manifold_edges"] == 0 and m["inconsistent_edges"] == 0 and m["signed_volume_mL"] > 0 for m in result["meshes"].values())
assert abs(result["meshes"]["Bottle_Wine"]["signed_volume_mL"] - 750) < 1
assert 14.5 <= result["wine_to_cork_gap_mm"] <= 25
(root / "references").mkdir(exist_ok=True)
(root / "references" / "photorealistic_validation.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
print(json.dumps(result, indent=2))
