"""Soften capsule highlight boundaries while balancing the frontal fill."""
import bpy
import sys
from pathlib import Path

destination = Path(sys.argv[sys.argv.index("--") + 1]).resolve()
assert not destination.exists(), destination
scene = bpy.context.scene
capsule = bpy.data.objects["Bottle_Capsule"]
capsule.data.materials[0] = capsule.data.materials[0].copy()
material = capsule.data.materials[0]
shader = next(node for node in material.node_tree.nodes if node.type == "BSDF_PRINCIPLED")
roughness = shader.inputs["Roughness"].links[0].from_node
assert roughness.type == "MAP_RANGE"
roughness.inputs["To Min"].default_value = .39
roughness.inputs["To Max"].default_value = .50
bpy.data.objects["CAPSULE | frontal foam bounce"].data.energy = .17
scene["Capsule reflection fade"] = "Roughness 0.39–0.50; frontal bounce 0.17 W"
scene.render.filepath = "//../renders/013_bordeaux_capsule_fade.png"
scene.render.resolution_x = 2400
scene.render.resolution_y = 3600
scene.render.resolution_percentage = 100
scene.cycles.samples = 128
scene.cycles.use_denoising = True
scene.render.use_border = False
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(destination), relative_remap=False)
