"""Balance transmitted colour and remove panel reflections from the floor."""
import bpy
from pathlib import Path
assert Path(bpy.data.filepath).name=="003_professional_studio.blend"
bpy.data.objects["Rear | diffusion"].visible_glossy=False
for name in ("Glass | Bordeaux optical","Wine | Burgundy optical"):
    n=next(n for n in bpy.data.materials[name].node_tree.nodes if n.type=="GROUP")
    n.inputs["Density"].default_value=55 if name.startswith("Glass") else 45
    if name.startswith("Wine"): n.inputs["Absorption"].default_value=(.52,.015,.045,1)
# Label-specific lights keep their small sources out of the glass reflections.
receivers=bpy.data.collections.new("LINK | label illumination")
receivers.objects.link(bpy.data.objects["Bottle_Label"])
for name in ("Front | label fill","Gold | accent"):
    bpy.data.objects[name].light_linking.receiver_collection=receivers
v=bpy.context.preferences.filepaths.save_version
try:
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
finally: bpy.context.preferences.filepaths.save_version=v
