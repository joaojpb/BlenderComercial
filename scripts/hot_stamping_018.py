"""Refine the metallic foil independently of the paper material."""
import bpy
import sys
import numpy as np
from pathlib import Path
from mathutils import Vector

args = sys.argv[sys.argv.index("--") + 1:]
destination = Path(args[0]).resolve()
assert not destination.exists()
scene = bpy.context.scene
label = bpy.data.objects["Bottle_Label"]
label.data.materials[0] = label.data.materials[0].copy()
tree = label.data.materials[0].node_tree
group = next(n for n in tree.nodes if n.type == "GROUP"
             and "gold foil" in n.node_tree.name.lower())
group.node_tree = group.node_tree.copy()
foil = group.node_tree
shader = next(n for n in foil.nodes if n.type == "BSDF_PRINCIPLED")
rough = shader.inputs["Roughness"].links[0].from_node
assert rough.type == "VALTORGB"
rough.color_ramp.elements[0].color = (.09,.09,.09,1)
rough.color_ramp.elements[-1].color = (.17,.17,.17,1)
shader.inputs["Base Color"].default_value = (.81,.47,.115,1)
shader.inputs["Metallic"].default_value = 1
micro = next(n for n in foil.nodes if n.type == "BUMP")
micro.inputs["Strength"].default_value = .14
micro.inputs["Distance"].default_value = .000006

# The mask defines the raised foil edge. Its own normal stays independent
# of paper fibers and the original foil microtexture.
mask = next(n for n in tree.nodes if n.type == "TEX_IMAGE" and
            "FoilMask" in n.image.name)
stamp_bump = group.inputs["Normal"].links[0].from_node
assert stamp_bump.type == "BUMP"
# Generate a softly beveled height image from the supplied foil mask.
# The original sharp foil coverage mask is kept intact.
width, height = mask.image.size
pixels = np.empty(width * height * 4, dtype=np.float32)
mask.image.pixels.foreach_get(pixels)
height_map = pixels.reshape(height, width, 4)[:, :, 0].copy()
del pixels
weights = np.exp(-.5 * (np.arange(-5, 6) / 2.1) ** 2)
weights /= weights.sum()
for axis in (0, 1):
    padded = np.pad(height_map, [(5,5) if i == axis else (0,0) for i in (0,1)], mode="edge")
    result = np.zeros_like(height_map)
    for i, weight in enumerate(weights):
        if axis == 0:
            result += weight * padded[i:i + height, :]
        else:
            result += weight * padded[:, i:i + width]
    height_map = result
image = bpy.data.images.new("Cavallo | bevel height from foil mask", width=width, height=height, alpha=False)
image.colorspace_settings.name = "Non-Color"
rgba = np.ones((height, width, 4), dtype=np.float32)
rgba[:, :, :3] = height_map[:, :, None]
image.pixels.foreach_set(rgba.ravel())
image.update()
image.pack()
bevel = tree.nodes.new("ShaderNodeTexImage")
bevel.label = "Foil | soft bevel height"
bevel.image = image
tree.links.new(mask.inputs["Vector"].links[0].from_socket, bevel.inputs["Vector"])
tree.links.new(bevel.outputs["Color"], stamp_bump.inputs["Height"])
for link in list(stamp_bump.inputs["Normal"].links):
    tree.links.remove(link)
stamp_bump.inputs["Strength"].default_value = .55
stamp_bump.inputs["Distance"].default_value = .000070
stamp_bump.label = "Foil | shallow stamped edge"

# Small waviness from the hot-pressed foil, independent of the paper.
tex = next(n for n in foil.nodes if n.type == "TEX_COORD")
waviness = foil.nodes.new("ShaderNodeTexNoise")
waviness.label = "Foil | microscopic pressed undulations"
waviness.inputs["Scale"].default_value = 1700
waviness.inputs["Detail"].default_value = 2
foil.links.new(tex.outputs["Object"], waviness.inputs["Vector"])
waviness_bump = foil.nodes.new("ShaderNodeBump")
waviness_bump.label = "Foil | shallow undulations"
waviness_bump.inputs["Strength"].default_value = .40
waviness_bump.inputs["Distance"].default_value = .000025
foil.links.new(waviness.outputs["Fac"], waviness_bump.inputs["Height"])
foil.links.new(micro.inputs["Normal"].links[0].from_socket, waviness_bump.inputs["Normal"])
foil.links.new(waviness_bump.outputs["Normal"], micro.inputs["Normal"])

# A softly graded white reflector gives the polished foil metallic
# variation across its curvature without completely dark reflections.
reflector = bpy.data.objects["LABEL | curved lowered reflector"]
reflector.data.materials[0] = reflector.data.materials[0].copy()
rt = reflector.data.materials[0].node_tree
emission = next(n for n in rt.nodes if n.type == "EMISSION")
geom = rt.nodes.new("ShaderNodeNewGeometry")
xy = rt.nodes.new("ShaderNodeVectorMath")
xy.operation = "MULTIPLY"
xy.inputs[1].default_value = (1,1,0)
rt.links.new(geom.outputs["Position"], xy.inputs[0])
direction = rt.nodes.new("ShaderNodeVectorMath")
direction.operation = "NORMALIZE"
rt.links.new(xy.outputs[0], direction.inputs[0])
right = scene.camera.matrix_world.to_quaternion() @ Vector((1,0,0))
right.z = 0
dot = rt.nodes.new("ShaderNodeVectorMath")
dot.operation = "DOT_PRODUCT"
dot.inputs[1].default_value = right.normalized()
rt.links.new(direction.outputs[0], dot.inputs[0])
remap = rt.nodes.new("ShaderNodeMapRange")
remap.inputs["From Min"].default_value = -1
remap.inputs["From Max"].default_value = 1
rt.links.new(dot.outputs["Value"], remap.inputs["Value"])
gradient = rt.nodes.new("ShaderNodeValToRGB")
gradient.label = "Foil | broad graded bounce"
gradient.color_ramp.interpolation = "EASE"
stops = [(0,.33),(.13,.40),(.24,1.25),(.37,.55),(.52,.33),
         (.64,.59),(.73,1.20),(.83,.52),(1,.36)]
for element, (position, value) in zip(
        list(gradient.color_ramp.elements), (stops[0], stops[-1])):
    element.position = position
    element.color = (value,value,value,1)
for position, value in stops[1:-1]:
    element = gradient.color_ramp.elements.new(position)
    element.color = (value,value,value,1)
rt.links.new(remap.outputs["Result"], gradient.inputs["Fac"])
rt.links.new(gradient.outputs["Color"], emission.inputs["Strength"])

scene["Gold foil finish"] = "Polished metallic foil; independent shallow artwork relief, graded curved reflector"
scene.render.filepath = "//../renders/018_bordeaux_hot_stamping.png"
scene.render.resolution_x = 2400
scene.render.resolution_y = 3600
scene.render.resolution_percentage = 100
scene.cycles.samples = 128
scene.cycles.use_denoising = True
scene.render.use_border = False
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(destination), relative_remap=False)
