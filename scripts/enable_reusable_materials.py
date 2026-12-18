"""Expose a reusable gold shader and a direct client-artwork mode in 002."""
import bpy
from pathlib import Path
assert Path(bpy.data.filepath).name=="002_premium_wine_bottle.blend"
mat=bpy.data.materials["Cavallo | paper, ink and gold foil"]
t=mat.node_tree
assert "Cavallo | gold foil shader" not in bpy.data.node_groups
old_gold=next(n for n in t.nodes if n.label=="Gold foil")
raised=old_gold.inputs["Normal"].links[0].from_socket
mix=old_gold.outputs[0].links[0].to_socket
# Remove the previous, private gold network, stopping at the shared paper/emboss normal.
remove=set()
def visit(n):
    if n==raised.node or n in remove: return
    remove.add(n)
    for socket in n.inputs:
        for link in socket.links: visit(link.from_node)
visit(old_gold)
g=bpy.data.node_groups.new("Cavallo | gold foil shader","ShaderNodeTree")
g.interface.new_socket(name="Normal",in_out="INPUT",socket_type="NodeSocketVector")
g.interface.new_socket(name="Shader",in_out="OUTPUT",socket_type="NodeSocketShader")
nodes=g.nodes; links=g.links
inp=nodes.new("NodeGroupInput"); inp.location=(-500,-200)
coord=nodes.new("ShaderNodeTexCoord"); coord.location=(-900,300)
noise=nodes.new("ShaderNodeTexNoise"); noise.location=(-680,300)
noise.inputs["Scale"].default_value=14500; noise.inputs["Detail"].default_value=2
links.new(coord.outputs["Object"],noise.inputs["Vector"])
r=nodes.new("ShaderNodeValToRGB"); r.location=(-440,400)
r.color_ramp.elements[0].position=.18; r.color_ramp.elements[0].color=(.20,.20,.20,1)
r.color_ramp.elements[1].position=.82; r.color_ramp.elements[1].color=(.33,.33,.33,1)
links.new(noise.outputs["Fac"],r.inputs[0])
b=nodes.new("ShaderNodeBump"); b.location=(-220,-100)
b.inputs["Distance"].default_value=.000008; b.inputs["Strength"].default_value=.16
links.new(noise.outputs["Fac"],b.inputs["Height"]); links.new(inp.outputs["Normal"],b.inputs["Normal"])
p=nodes.new("ShaderNodeBsdfPrincipled"); p.location=(0,250)
p.inputs["Base Color"].default_value=(.83,.53,.19,1); p.inputs["Metallic"].default_value=1
links.new(r.outputs["Color"],p.inputs["Roughness"]); links.new(b.outputs["Normal"],p.inputs["Normal"])
out=nodes.new("NodeGroupOutput"); out.location=(340,250); links.new(p.outputs[0],out.inputs["Shader"])
group=t.nodes.new("ShaderNodeGroup"); group.node_tree=g; group.location=(280,-430)
group.label="Gold foil"; t.links.new(raised,group.inputs["Normal"]); t.links.new(group.outputs[0],mix)
for n in remove: t.nodes.remove(n)
goldmat=bpy.data.materials.new("Gold foil | reusable"); goldmat.use_nodes=True; goldmat.use_fake_user=True
gt=goldmat.node_tree; gt.nodes.clear()
gn=gt.nodes.new("ShaderNodeGroup"); gn.node_tree=g
geo=gt.nodes.new("ShaderNodeNewGeometry"); geo.location=(-220,0)
gt.links.new(geo.outputs["Normal"],gn.inputs["Normal"])
go=gt.nodes.new("ShaderNodeOutputMaterial"); go.location=(260,0); gt.links.new(gn.outputs[0],go.inputs["Surface"])

# Direct mode preserves the supplied artwork's colors. The foil mode remains the default.
preview=next(n for n in t.nodes if n.type=="TEX_IMAGE" and n.label.startswith("Artwork preview"))
preview.label="Client artwork / viewport preview"
uv=next(n for n in t.nodes if n.type=="UVMAP")
t.links.new(uv.outputs["UV"],preview.inputs["Vector"])
paper_bs=next(n for n in t.nodes if n.type=="BSDF_PRINCIPLED" and not n.label)
client=t.nodes.new("ShaderNodeBsdfPrincipled"); client.label="Original client artwork"; client.location=(600,800)
client.inputs["Roughness"].default_value=.72
t.links.new(preview.outputs["Color"],client.inputs["Base Color"])
t.links.new(paper_bs.inputs["Normal"].links[0].from_socket,client.inputs["Normal"])
output=next(n for n in t.nodes if n.type=="OUTPUT_MATERIAL")
layered=output.inputs["Surface"].links[0].from_socket
switch=t.nodes.new("ShaderNodeValue"); switch.label="Client artwork mode (0 = foil, 1 = original)"; switch.location=(580,1100)
switch.outputs[0].default_value=0
blend=t.nodes.new("ShaderNodeMixShader"); blend.location=(1080,600)
t.links.new(switch.outputs[0],blend.inputs[0]); t.links.new(layered,blend.inputs[1])
t.links.new(client.outputs[0],blend.inputs[2]); t.links.new(blend.outputs[0],output.inputs["Surface"])
output.location=(1320,600); t.nodes.active=preview
versions=bpy.context.preferences.filepaths.save_version
try:
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
finally: bpy.context.preferences.filepaths.save_version=versions
