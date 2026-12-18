"""Apply the final diffusion, edge and background adjustments to 003."""
import bpy, math
from pathlib import Path
from mathutils import Vector
assert Path(bpy.data.filepath).name=="003_professional_studio.blend"
assert not bpy.data.objects["Bottle_Label"].modifiers.get("Crisp paper edges")
p=Path(__file__).with_name("refine_diffusion.py")
ns={"__name__":"studio_diffusion"}
exec(compile(p.read_text(encoding="utf-8"),str(p),"exec"),ns)
ns["apply_diffusion"]()
for o in bpy.data.collections["Diffusion and flags"].objects: o.visible_shadow=False
w=bpy.data.objects["Backdrop | wash"]
w.location=(0,.60,.72)
w.rotation_euler=(Vector((0,1.04,.40))-w.location).to_track_quat("-Z","Y").to_euler()
w.data.energy=8; w.data.size=.75; w.data.size_y=.5
for name in ("Bottle_Label","Bottle_BackLabel"):
    mod=bpy.data.objects[name].modifiers.new("Crisp paper edges","EDGE_SPLIT")
    mod.split_angle=math.radians(30); mod.use_edge_angle=True
for n in ("Left | strip source","Right | strip source"): bpy.data.objects[n].visible_transmission=True
v=bpy.context.preferences.filepaths.save_version
try:
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
finally: bpy.context.preferences.filepaths.save_version=v
