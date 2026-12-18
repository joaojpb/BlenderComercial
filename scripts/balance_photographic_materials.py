"""Balance absorption and reflected sources after the unified-volume tests."""
import bpy
from pathlib import Path
assert Path(bpy.data.filepath).name=="004_photorealistic_bottle.blend"
wine=bpy.data.materials["Optics | wine absorption boundary"]
v=next(n for n in wine.node_tree.nodes if n.type=="VOLUME_ABSORPTION")
v.inputs["Color"].default_value=(.48,.03,.07,1)
v.inputs["Density"].default_value=115
for name,power in (("Key | broad lateral",5.0),("Rim | narrow strip",3.0)):
    mat=bpy.data.objects[name].data.materials[0]
    next(n for n in mat.node_tree.nodes if n.type=="EMISSION").inputs["Strength"].default_value=power
back=bpy.data.objects["Back | diffused transmission"]
back.location.x=.24
mat=back.data.materials[0]
next(n for n in mat.node_tree.nodes if n.type=="EMISSION").inputs["Strength"].default_value=3.5

cork=bpy.data.objects["Bottle_Cork"]
for v in cork.data.vertices:
    v.co.x*=9.495/9.3
    v.co.y*=9.495/9.3
cork.data.update()
mat=bpy.data.materials.new("Cork | fine natural cells")
mat.use_nodes=True
t=mat.node_tree
p=next(n for n in t.nodes if n.type=="BSDF_PRINCIPLED")
uv=t.nodes.new("ShaderNodeTexCoord"); uv.location=(-850,0)
noise=t.nodes.new("ShaderNodeTexNoise"); noise.location=(-650,0)
noise.inputs["Scale"].default_value=1800
noise.inputs["Detail"].default_value=3
t.links.new(uv.outputs["Object"],noise.inputs["Vector"])
r=t.nodes.new("ShaderNodeValToRGB"); r.location=(-420,180)
r.color_ramp.elements[0].position=.25; r.color_ramp.elements[0].color=(.10,.045,.015,1)
r.color_ramp.elements[1].position=.75; r.color_ramp.elements[1].color=(.38,.21,.085,1)
t.links.new(noise.outputs["Fac"],r.inputs[0]); t.links.new(r.outputs[0],p.inputs["Base Color"])
p.inputs["Roughness"].default_value=.78
b=t.nodes.new("ShaderNodeBump"); b.location=(-180,-100)
b.inputs["Distance"].default_value=.00004; b.inputs["Strength"].default_value=.20
t.links.new(noise.outputs["Fac"],b.inputs["Height"]); t.links.new(b.outputs[0],p.inputs["Normal"])
cork.data.materials.clear(); cork.data.materials.append(mat)
v=bpy.context.preferences.filepaths.save_version
try:
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
finally: bpy.context.preferences.filepaths.save_version=v
print("Photographic materials balanced")
