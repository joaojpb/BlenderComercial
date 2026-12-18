"""Create a centered, white-background product photography setup from 003."""
import bpy
from pathlib import Path
from mathutils import Vector

assert Path(bpy.data.filepath).name == "003_professional_studio.blend"
root = Path(bpy.data.filepath).resolve().parents[1]
scene = bpy.context.scene
old = bpy.data.collections["STUDIO | Professional"]
old.hide_render = True
old.hide_viewport = True

rig = bpy.data.collections.new("STUDIO | White reference")
scene.collection.children.link(rig)
def aim(obj, target):
    obj.rotation_euler = (Vector(target)-obj.location).to_track_quat("-Z","Y").to_euler()

def camera(name, pos, target, lens):
    data = bpy.data.cameras.new(name)
    obj = bpy.data.objects.new(name, data)
    rig.objects.link(obj)
    obj.location = pos
    aim(obj, target)
    data.lens = lens
    data.sensor_fit = "VERTICAL"
    data.sensor_height = 32
    data.clip_start = .005
    data.clip_end = 30
    data.dof.use_dof = False
    return obj

hero = camera("CAM_Reference_Product",(0,-1.05,.15),(0,0,.15),95)
macro = camera("CAM_Reference_Label",(0,-.40,.120),(0,-.03765,.120),110)

def node(tree, kind, xy):
    n = tree.nodes.new(kind)
    n.location = xy
    return n

# The white sweep is represented by the camera-facing world background.
world = bpy.data.worlds.new("World | white background and dark studio")
scene.world = world
world.use_nodes = True
t = world.node_tree
t.nodes.clear()
lp = node(t,"ShaderNodeLightPath",(-600,300))
ambient = node(t,"ShaderNodeBackground",(-350,0))
ambient.inputs["Color"].default_value = (.12,.14,.17,1)
ambient.inputs["Strength"].default_value = .12
white = node(t,"ShaderNodeBackground",(-350,160))
white.inputs["Color"].default_value = (1,1,1,1)
white.inputs["Strength"].default_value = 12
mix = node(t,"ShaderNodeMixShader",(-80,120))
t.links.new(lp.outputs["Is Camera Ray"],mix.inputs[0])
t.links.new(ambient.outputs[0],mix.inputs[1])
t.links.new(white.outputs[0],mix.inputs[2])
out = node(t,"ShaderNodeOutputWorld",(150,120))
t.links.new(mix.outputs[0],out.inputs["Surface"])

def diffusion_material(name, power, color, vertical_fade=.045):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    t = mat.node_tree
    t.nodes.clear()
    uv = node(t,"ShaderNodeTexCoord",(-1000,0))
    sep = node(t,"ShaderNodeSeparateXYZ",(-820,0))
    t.links.new(uv.outputs["Generated"],sep.inputs[0])
    def math(op,a,b,xy):
        n = node(t,"ShaderNodeMath",xy)
        n.operation = op
        for i,v in enumerate((a,b)):
            if isinstance(v,(int,float)): n.inputs[i].default_value = v
            else: t.links.new(v,n.inputs[i])
        return n.outputs[0]
    def fade(axis,width,y):
        inv = math("SUBTRACT",1,axis,(-650,y))
        edge = math("MINIMUM",axis,inv,(-470,y))
        n = node(t,"ShaderNodeMapRange",(-280,y))
        n.interpolation_type = "SMOOTHERSTEP"
        n.clamp = True
        n.inputs["From Max"].default_value = width
        t.links.new(edge,n.inputs["Value"])
        return n.outputs["Result"]
    x = fade(sep.outputs["X"],.46,220)
    y = fade(sep.outputs["Y"],vertical_fade,-120)
    fac = math("MULTIPLY",x,y,(-60,160))
    tr = node(t,"ShaderNodeBsdfTransparent",(-50,-80))
    em = node(t,"ShaderNodeEmission",(-50,-240))
    em.inputs["Color"].default_value = (*color,1)
    em.inputs["Strength"].default_value = power
    m = node(t,"ShaderNodeMixShader",(180,80))
    t.links.new(fac,m.inputs[0])
    t.links.new(tr.outputs[0],m.inputs[1])
    t.links.new(em.outputs[0],m.inputs[2])
    out = node(t,"ShaderNodeOutputMaterial",(400,80))
    t.links.new(m.outputs[0],out.inputs["Surface"])
    return mat

def panel(name,pos,target,width,height,mat):
    w,h = width/2,height/2
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata([(-w,-h,0),(w,-h,0),(w,h,0),(-w,h,0)],[],[(0,1,2,3)])
    mesh.update()
    obj = bpy.data.objects.new(name,mesh)
    rig.objects.link(obj)
    mesh.materials.append(mat)
    obj.location = pos
    aim(obj,target)
    obj.visible_camera = False
    obj.visible_shadow = False
    return obj

right = diffusion_material("Reference | right softbox",.85,(.93,.96,1))
left = diffusion_material("Reference | left softbox",.22,(1,.97,.93))
panel("Softbox | right",(.24,-.10,.15),(0,0,.15),.48,.66,right)
panel("Softbox | left",(-.25,-.045,.15),(0,0,.15),.20,.66,left)

receivers = bpy.data.collections.new("LINK | reference label")
receivers.objects.link(bpy.data.objects["Bottle_Label"])
def label_light(name,pos,target,power,width,height,color):
    data = bpy.data.lights.new(name,"AREA")
    data.shape = "RECTANGLE"
    data.size = width
    data.size_y = height
    data.energy = power
    data.color = color
    obj = bpy.data.objects.new(name,data)
    rig.objects.link(obj)
    obj.location = pos
    aim(obj,target)
    obj.light_linking.receiver_collection = receivers
label_light("Label | frontal fill",(0,-.46,.24),(0,-.035,.12),.9,.28,.25,(1,1,1))
label_light("Label | foil accent",(-.11,-.32,.17),(0,-.038,.12),.22,.10,.22,(1,.93,.81))
receivers.objects.link(bpy.data.objects["Bottle_Capsule"])
label_light("Capsule | soft fill",(.07,-.23,.42),(0,0,.27),.5,.16,.18,(1,.96,.91))

scene.camera = hero
scene.render.engine = "CYCLES"
scene.cycles.device = "GPU"
scene.cycles.samples = 192
scene.render.resolution_x = 1440
scene.render.resolution_y = 3200
scene.render.resolution_percentage = 100
scene.view_settings.exposure = 0
scene["Studio version"] = "004 | white reference"
scene["Composition"] = "Centered product; CAM_Reference_Label provides centered label detail."
v = bpy.context.preferences.filepaths.save_version
try:
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(root/"scenes"/"004_reference_studio.blend"))
finally:
    bpy.context.preferences.filepaths.save_version = v
print("Saved reference studio 004")
