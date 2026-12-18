"""Replace the visible direct backlight with a broad physical diffusion panel."""
import bpy
from mathutils import Vector
from pathlib import Path
assert Path(bpy.data.filepath).name=="003_professional_studio.blend"
assert "Rear | diffusion" not in bpy.data.objects
lamp=bpy.data.objects["Backlight | wine"]
lamp.location=(0,.34,.18)
lamp.rotation_euler=(Vector((0,.13,.17))-lamp.location).to_track_quat("-Z","Y").to_euler()
lamp.data.size=.18; lamp.data.size_y=.43; lamp.data.energy=1.2
lamp.data.color=(1,.89,.79)
lamp.visible_transmission=False; lamp.visible_glossy=False
lamp.data.specular_factor=0
mat=bpy.data.materials.new("Studio | rear diffusion"); mat.use_nodes=True
t=mat.node_tree; t.nodes.clear()
bs=t.nodes.new("ShaderNodeBsdfTranslucent"); bs.inputs["Color"].default_value=(.82,.82,.82,1)
out=t.nodes.new("ShaderNodeOutputMaterial"); t.links.new(bs.outputs[0],out.inputs["Surface"])
me=bpy.data.meshes.new("Rear diffusion panel")
me.from_pydata([(-.105,-.23,0),(.105,-.23,0),(.105,.23,0),(-.105,.23,0)],[],[(0,1,2,3)])
me.update(); me.materials.append(mat)
ob=bpy.data.objects.new("Rear | diffusion",me)
bpy.data.collections["Diffusion and flags"].objects.link(ob)
ob.location=(0,.14,.17)
ob.rotation_euler=(Vector((0,0,.17))-ob.location).to_track_quat("-Z","Y").to_euler()
ob.visible_camera=False
v=bpy.context.preferences.filepaths.save_version
try:
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
finally: bpy.context.preferences.filepaths.save_version=v
