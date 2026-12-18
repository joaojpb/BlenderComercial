"""Keep one volume shader per closed optical object for Cycles' volume stack."""
import bpy
from pathlib import Path
assert Path(bpy.data.filepath).name=="004_photorealistic_bottle.blend"

def node(t,typ,xy):
    n=t.nodes.new(typ); n.location=xy
    return n
def calc(t,op,a,b,xy):
    n=node(t,"ShaderNodeMath",xy); n.operation=op
    for i,v in enumerate((a,b)):
        if isinstance(v,(int,float)): n.inputs[i].default_value=v
        else: t.links.new(v,n.inputs[i])
    return n.outputs[0]
def local_geometry(t):
    uv=node(t,"ShaderNodeTexCoord",(-1400,700))
    pos=node(t,"ShaderNodeSeparateXYZ",(-1200,700)); t.links.new(uv.outputs["Object"],pos.inputs[0])
    geo=node(t,"ShaderNodeNewGeometry",(-1400,300))
    tr=node(t,"ShaderNodeVectorTransform",(-1200,300))
    tr.vector_type="NORMAL"; tr.convert_from="WORLD"; tr.convert_to="OBJECT"
    t.links.new(geo.outputs["True Normal"],tr.inputs["Vector"])
    norm=node(t,"ShaderNodeSeparateXYZ",(-1000,300)); t.links.new(tr.outputs[0],norm.inputs[0])
    return uv.outputs["Object"],pos,norm,tr.outputs[0]

glass=bpy.data.materials["Optics | glass to air 1.500"]
t=glass.node_tree
pos,xyz,norm,normal=local_geometry(t)
dot=node(t,"ShaderNodeVectorMath",(-980,560)); dot.operation="DOT_PRODUCT"
rad=node(t,"ShaderNodeVectorMath",(-1170,900)); rad.operation="MULTIPLY"
t.links.new(pos,rad.inputs[0]); rad.inputs[1].default_value=(1,1,0)
t.links.new(rad.outputs[0],dot.inputs[0]); t.links.new(normal,dot.inputs[1])
radial=calc(t,"LESS_THAN",dot.outputs["Value"],0,(-760,560))
base_up=calc(t,"GREATER_THAN",norm.outputs["Z"],0,(-760,260))
length=node(t,"ShaderNodeVectorMath",(-980,820)); length.operation="LENGTH"
t.links.new(rad.outputs[0],length.inputs[0])
base_z=calc(t,"LESS_THAN",xyz.outputs["Z"],.032,(-760,850))
base_r=calc(t,"LESS_THAN",length.outputs["Value"],.032,(-760,1050))
base=calc(t,"MULTIPLY",base_z,base_r,(-550,920))
not_base=calc(t,"SUBTRACT",1,base,(-350,850))
side=calc(t,"MULTIPLY",radial,not_base,(-150,700))
bottom=calc(t,"MULTIPLY",base_up,base,(-150,460))
inside=calc(t,"MAXIMUM",side,bottom,(50,650))
wet=calc(t,"LESS_THAN",xyz.outputs["Z"],.25946,(-350,1100))
interface=calc(t,"MULTIPLY",inside,wet,(250,650))
ior=node(t,"ShaderNodeMapRange",(450,650))
ior.inputs["To Min"].default_value=1.50
ior.inputs["To Max"].default_value=1.50/1.345
t.links.new(interface,ior.inputs["Value"])
bs=next(n for n in t.nodes if n.type=="BSDF_GLASS")
t.links.new(ior.outputs["Result"],bs.inputs["IOR"])
mesh=bpy.data.objects["Bottle_Glass"].data
mesh.materials.clear(); mesh.materials.append(glass)
for p in mesh.polygons: p.material_index=0

wine=bpy.data.materials["Optics | wine absorption boundary"]
t=wine.node_tree
pos,xyz,norm,normal=local_geometry(t)
up=calc(t,"GREATER_THAN",norm.outputs["Z"],.05,(-760,300))
high=calc(t,"GREATER_THAN",xyz.outputs["Z"],.2589,(-760,650))
top=calc(t,"MULTIPLY",up,high,(-540,460))
transparent=next(n for n in t.nodes if n.type=="BSDF_TRANSPARENT")
surface=node(t,"ShaderNodeBsdfGlass",(-300,180))
surface.inputs["Color"].default_value=(1,1,1,1)
surface.inputs["IOR"].default_value=1.345
surface.inputs["Roughness"].default_value=.006
mix=node(t,"ShaderNodeMixShader",(-50,200))
t.links.new(top,mix.inputs[0]); t.links.new(transparent.outputs[0],mix.inputs[1])
t.links.new(surface.outputs[0],mix.inputs[2])
out=next(n for n in t.nodes if n.type=="OUTPUT_MATERIAL")
t.links.new(mix.outputs[0],out.inputs["Surface"])
mesh=bpy.data.objects["Bottle_Wine"].data
mesh.materials.clear(); mesh.materials.append(wine)
for p in mesh.polygons: p.material_index=0

v=bpy.context.preferences.filepaths.save_version
try:
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
finally: bpy.context.preferences.filepaths.save_version=v
print("Optical volumes unified")
