"""Restore collar shadow contrast on the key-light-facing side of the foil."""
import bpy
import sys
from pathlib import Path
from mathutils import Vector

destination = Path(sys.argv[sys.argv.index("--") + 1]).resolve()
assert not destination.exists()
scene = bpy.context.scene
capsule = bpy.data.objects["Bottle_Capsule"]
capsule.data.materials[0] = capsule.data.materials[0].copy()
tree = capsule.data.materials[0].node_tree
nodes, links = tree.nodes, tree.links
tex = next(n for n in nodes if n.type == "TEX_COORD")
lower, upper = nodes["Math.001"], nodes["Math.007"]
assert lower.operation == upper.operation == "MULTIPLY_ADD"

# The right-hand softbox washes out the relief. Apply a smooth contrast
# compensation to the already existing circumferential foil bands, limited
# to the side facing the key light. The skirt, grain and other side retain
# their existing material response.
radial = nodes.new("ShaderNodeVectorMath")
radial.operation = "MULTIPLY"
links.new(tex.outputs["Object"], radial.inputs[0])
radial.inputs[1].default_value = (1, 1, 0)
unit = nodes.new("ShaderNodeVectorMath")
unit.operation = "NORMALIZE"
links.new(radial.outputs[0], unit.inputs[0])
projection = nodes.new("ShaderNodeVectorMath")
projection.operation = "DOT_PRODUCT"
links.new(unit.outputs[0], projection.inputs[0])
right = scene.camera.matrix_world.to_quaternion() @ Vector((1, 0, 0))
right.z = 0
projection.inputs[1].default_value = right.normalized()
fade = nodes.new("ShaderNodeMapRange")
fade.interpolation_type = "SMOOTHSTEP"
fade.label = "Soft transition into illuminated side"
fade.inputs["From Min"].default_value = -.08
fade.inputs["From Max"].default_value = .42
fade.inputs["To Min"].default_value = 0
fade.inputs["To Max"].default_value = 1
links.new(projection.outputs["Value"], fade.inputs["Value"])
for band, gain in ((lower, -.50), (upper, -.44)):
    strength = nodes.new("ShaderNodeMath")
    strength.operation = "MULTIPLY_ADD"
    strength.label = "Bead shadow on key-light side"
    links.new(fade.outputs["Result"], strength.inputs[0])
    strength.inputs[1].default_value = gain
    strength.inputs[2].default_value = band.inputs[1].default_value
    links.new(strength.outputs[0], band.inputs[1])

scene["Capsule bead contrast"] = "Directional soft contrast compensation on the existing circular finish bands"
scene.render.filepath = "//../renders/015_bordeaux_capsule_bead.png"
scene.render.resolution_x = 2400
scene.render.resolution_y = 3600
scene.render.resolution_percentage = 100
scene.cycles.samples = 128
scene.cycles.use_denoising = True
scene.render.use_border = False
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(destination), relative_remap=False)
