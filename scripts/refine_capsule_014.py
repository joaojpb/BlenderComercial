"""Model the formed foil finish and the circumferential neck bead."""
import bpy
import sys
import numpy as np
from pathlib import Path
from mathutils import Vector

args = sys.argv[sys.argv.index("--") + 1:]
destination = Path(args[0]).resolve()
assert not destination.exists()
scene = bpy.context.scene
capsule = bpy.data.objects["Bottle_Capsule"]
capsule.data = capsule.data.copy()
vertices = capsule.data.vertices
coords = np.empty(len(vertices) * 3, dtype=np.float32)
vertices.foreach_get("co", coords)
coords = coords.reshape(-1, 3)
radius = np.hypot(coords[:, 0], coords[:, 1])
z = coords[:, 2] * 1000
angle = np.arctan2(coords[:, 1], coords[:, 0])
# Formed metal follows the existing bead around the finish. The two
# rounded edges add small circumferential ridges without a painted stripe.
ridge = (
    .28 * np.exp(-((z - 289.25) / .78) ** 2)
    + .19 * np.exp(-((z - 297.65) / .75) ** 2)
)
side = (radius > .011) & (z < 301.5)
# Low-amplitude forming creases, tapered away from the rim and skirt edges.
wrinkle = .014 * (np.sin(17 * angle + .18 * (z - 240))
                  + .35 * np.sin(29 * angle - .11 * z))
wrinkle *= np.clip((z - 239) / 3, 0, 1) * np.clip((301 - z) / 5, 0, 1)
delta = (ridge + wrinkle) * .001
coords[side, 0] *= (radius[side] + delta[side]) / radius[side]
coords[side, 1] *= (radius[side] + delta[side]) / radius[side]
vertices.foreach_set("co", coords.ravel())
capsule.data.update()

material = capsule.data.materials[0].copy()
capsule.data.materials[0] = material
material.name = "Capsule | satin aluminium polylaminate"
tree = material.node_tree
nodes, links = tree.nodes, tree.links
shader = next(n for n in nodes if n.type == "BSDF_PRINCIPLED")
tex = next(n for n in nodes if n.type == "TEX_COORD")
roughness = shader.inputs["Roughness"].links[0].from_node
base_bump = next(n for n in nodes if n.type == "BUMP")
base_bump.inputs["Strength"].default_value = .24
base_bump.inputs["Distance"].default_value = .000007
# Fine orange-peel texture in the coloured lacquer, at physical scale.
grain = nodes.new("ShaderNodeTexNoise")
grain.label = "Fine lacquer microtexture"
grain.inputs["Scale"].default_value = 5500
grain.inputs["Detail"].default_value = 2
links.new(tex.outputs["Object"], grain.inputs["Vector"])
micro = nodes.new("ShaderNodeBump")
micro.label = "Lacquer microrelief"
micro.inputs["Strength"].default_value = .27
micro.inputs["Distance"].default_value = .000014
links.new(grain.outputs["Fac"], micro.inputs["Height"])
links.new(base_bump.outputs["Normal"], micro.inputs["Normal"])
links.new(micro.outputs["Normal"], shader.inputs["Normal"])
# A small local reduction in roughness follows the formed circular bead,
# making the specular response of the bend legible under the softbox.
xyz = nodes.new("ShaderNodeSeparateXYZ")
links.new(tex.outputs["Object"], xyz.inputs[0])
mask = nodes.new("ShaderNodeMapRange")
mask.interpolation_type = "SMOOTHSTEP"
mask.inputs["From Min"].default_value = .285
mask.inputs["From Max"].default_value = .289
mask.inputs["To Min"].default_value = 0
mask.inputs["To Max"].default_value = .11
links.new(xyz.outputs["Z"], mask.inputs["Value"])
sub = nodes.new("ShaderNodeMath")
sub.operation = "SUBTRACT"
links.new(roughness.outputs["Result"], sub.inputs[0])
links.new(mask.outputs["Result"], sub.inputs[1])
links.new(sub.outputs[0], shader.inputs["Roughness"])

# The coating on a rolled foil can vary slightly where it stretches around
# the two radiused bends. Soft tonal variations complement the actual relief.
def gaussian(center, width):
    difference = nodes.new("ShaderNodeMath")
    difference.operation = "SUBTRACT"
    links.new(xyz.outputs["Z"], difference.inputs[0])
    difference.inputs[1].default_value = center
    normalize = nodes.new("ShaderNodeMath")
    normalize.operation = "DIVIDE"
    links.new(difference.outputs[0], normalize.inputs[0])
    normalize.inputs[1].default_value = width
    square = nodes.new("ShaderNodeMath")
    square.operation = "MULTIPLY"
    links.new(normalize.outputs[0], square.inputs[0])
    links.new(normalize.outputs[0], square.inputs[1])
    negative = nodes.new("ShaderNodeMath")
    negative.operation = "MULTIPLY"
    links.new(square.outputs[0], negative.inputs[0])
    negative.inputs[1].default_value = -1
    exp = nodes.new("ShaderNodeMath")
    exp.operation = "EXPONENT"
    links.new(negative.outputs[0], exp.inputs[0])
    return exp.outputs[0]

shade = nodes.new("ShaderNodeMath")
shade.operation = "MULTIPLY_ADD"
links.new(gaussian(.2888, .0008), shade.inputs[0])
shade.inputs[1].default_value = -.19
shade.inputs[2].default_value = 1
upper_shade = nodes.new("ShaderNodeMath")
upper_shade.operation = "MULTIPLY_ADD"
links.new(gaussian(.29725, .00085), upper_shade.inputs[0])
upper_shade.inputs[1].default_value = -.11
links.new(shade.outputs[0], upper_shade.inputs[2])
variation = nodes.new("ShaderNodeMapRange")
links.new(grain.outputs["Fac"], variation.inputs["Value"])
variation.inputs["To Min"].default_value = .94
variation.inputs["To Max"].default_value = 1.06
combined = nodes.new("ShaderNodeMath")
combined.operation = "MULTIPLY"
links.new(upper_shade.outputs[0], combined.inputs[0])
links.new(variation.outputs["Result"], combined.inputs[1])
color = nodes.new("ShaderNodeMixRGB")
color.blend_type = "MULTIPLY"
color.inputs[0].default_value = 1
color.inputs[1].default_value = shader.inputs["Base Color"].default_value
links.new(combined.outputs[0], color.inputs[2])
links.new(color.outputs[0], shader.inputs["Base Color"])

upper = bpy.data.objects["CAPSULE | elevated soft light"]
upper.data.size = .13
upper.data.size_y = .055
upper.data.energy = .65
upper.location = (.22, -.025, .385)
upper.rotation_euler = (Vector((0, 0, .292)) - upper.location).to_track_quat("-Z", "Y").to_euler()

scene["Capsule finish"] = "Satin polylaminate Al/PE/Al; formed neck bead, fine lacquer microtexture"
scene.render.filepath = "//../renders/014_bordeaux_capsule_texture.png"
scene.render.resolution_x = 2400
scene.render.resolution_y = 3600
scene.render.resolution_percentage = 100
scene.cycles.samples = 128
scene.cycles.use_denoising = True
scene.render.use_border = False
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(destination), relative_remap=False)
