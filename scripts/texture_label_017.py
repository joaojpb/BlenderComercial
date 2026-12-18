"""Give the label a textured cotton-paper finish with independent foil normals."""
import bpy
import sys
from pathlib import Path

args = sys.argv[sys.argv.index("--") + 1:]
destination = Path(args[0]).resolve()
assert not destination.exists()
scene = bpy.context.scene
label = bpy.data.objects["Bottle_Label"]
material = label.data.materials[0].copy()
label.data.materials[0] = material
material.name = "Cavallo | textured cotton paper and independent gold foil"
tree = material.node_tree
nodes, links = tree.nodes, tree.links
paper = next(n for n in nodes if n.type == "BSDF_PRINCIPLED"
             and n.inputs["Base Color"].is_linked
             and n.inputs["Base Color"].links[0].from_node.type == "VALTORGB")
relief = paper.inputs["Normal"].links[0].from_node
fine_bump = relief.inputs["Normal"].links[0].from_node
coarse_bump = fine_bump.inputs["Normal"].links[0].from_node
coarse_noise = coarse_bump.inputs["Height"].links[0].from_node
fine_noise = fine_bump.inputs["Height"].links[0].from_node
tex = next(n for n in nodes if n.type == "TEX_COORD")
stretch = coarse_noise.inputs["Vector"].links[0].from_node
stretch.inputs[1].default_value = (1, 1, .70)

# Felt-marked cotton paper: irregular shallow valleys at roughly 0.4 mm,
# finer microfibers and a subtle directional grain.
coarse_noise.label = "Paper | felt texture"
coarse_noise.inputs["Scale"].default_value = 1700
coarse_noise.inputs["Detail"].default_value = 2.8
coarse_bump.label = "Paper | felt relief"
coarse_bump.inputs["Strength"].default_value = .8
coarse_bump.inputs["Distance"].default_value = .00022
fine_noise.label = "Paper | fine fiber grain"
fine_noise.inputs["Scale"].default_value = 11000
fine_bump.label = "Paper | microrelief"
fine_bump.inputs["Strength"].default_value = .35
fine_bump.inputs["Distance"].default_value = .000035

fiber_stretch = nodes.new("ShaderNodeVectorMath")
fiber_stretch.operation = "MULTIPLY"
fiber_stretch.label = "Paper | directional fibers"
fiber_stretch.inputs[1].default_value = (1, 1, 3.0)
links.new(tex.outputs["Object"], fiber_stretch.inputs[0])
fiber_noise = nodes.new("ShaderNodeTexNoise")
fiber_noise.label = "Paper | pulp fiber pattern"
fiber_noise.inputs["Scale"].default_value = 3300
fiber_noise.inputs["Detail"].default_value = 2
links.new(fiber_stretch.outputs[0], fiber_noise.inputs["Vector"])
fiber_bump = nodes.new("ShaderNodeBump")
fiber_bump.label = "Paper | fiber relief"
fiber_bump.inputs["Strength"].default_value = .40
fiber_bump.inputs["Distance"].default_value = .000055
links.new(fiber_noise.outputs["Fac"], fiber_bump.inputs["Height"])
links.new(fine_bump.outputs["Normal"], fiber_bump.inputs["Normal"])
links.new(fiber_bump.outputs["Normal"], relief.inputs["Normal"])

# A modest paper color variation helps reveal its fibers in diffuse light.
ramp = paper.inputs["Base Color"].links[0].from_node.color_ramp
mid = tuple((a+b)/2 for a,b in zip(ramp.elements[0].color, ramp.elements[-1].color))
ramp.elements[0].color = (*[v*.87 for v in mid[:3]],1)
ramp.elements[-1].color = (*[min(v*1.09,1) for v in mid[:3]],1)
paper.inputs["Specular IOR Level"].default_value = .28
paper.inputs["Sheen Weight"].default_value = .13
paper.inputs["Sheen Roughness"].default_value = .78

# The foil group has its own metal roughness and microrelief. Disconnect
# inherited paper normals and use only the original artwork emboss map.
gold_group = next(n for n in nodes if n.type == "GROUP"
                  and "gold foil" in n.node_tree.name.lower())
gold_bump = gold_group.inputs["Normal"].links[0].from_node
for link in list(gold_bump.inputs["Normal"].links):
    links.remove(link)
links.new(relief.inputs["Height"].links[0].from_socket, gold_bump.inputs["Height"])
gold_bump.inputs["Strength"].default_value = .22
gold_bump.inputs["Distance"].default_value = .000018
gold_bump.label = "Gold foil | independent artwork relief"

# Nonmetallic ink is printed directly onto the textured paper.
ink = next(n for n in nodes if n.type == "BSDF_PRINCIPLED"
           and n.inputs["Normal"].is_linked
           and n.inputs["Normal"].links[0].from_node == fine_bump)
links.new(fiber_bump.outputs["Normal"], ink.inputs["Normal"])

scene["Label paper"] = "Felt-marked cotton paper, with independent metallic foil normals"
scene.render.filepath = "//../renders/017_bordeaux_paper.png"
scene.render.resolution_x = 2400
scene.render.resolution_y = 3600
scene.render.resolution_percentage = 100
scene.cycles.samples = 128
scene.cycles.use_denoising = True
scene.render.use_border = False
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(destination), relative_remap=False)
