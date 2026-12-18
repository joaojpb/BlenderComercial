"""Create a white-wine study from the approved red-wine product scene."""
import bpy
import sys
from pathlib import Path
from mathutils import Vector

args = sys.argv[sys.argv.index("--") + 1:]
destination = Path(args[0]).resolve()
assets = Path(args[1]).resolve()
assert not destination.exists()
scene = bpy.context.scene

glass = bpy.data.objects["Bottle_Glass"]
wine = bpy.data.objects["Bottle_Wine"]
for ob in (glass, wine):
    ob.data.materials[0] = ob.data.materials[0].copy()
glass.data.materials[0].name = "Optics | clear flint glass"
wine.data.materials[0].name = "Optics | pale straw white wine"
glass_abs = next(n for n in glass.data.materials[0].node_tree.nodes
                 if n.type == "VOLUME_ABSORPTION")
glass_abs.inputs["Color"].default_value = (.86,.99,.91,1)
glass_abs.inputs["Density"].default_value = 28
wine_abs = next(n for n in wine.data.materials[0].node_tree.nodes
                if n.type == "VOLUME_ABSORPTION")
wine_abs.inputs["Color"].default_value = (.98,.83,.12,1)
wine_abs.inputs["Density"].default_value = 30

# New varietal ink and fallback artwork; reuse the foil art and its relief.
label = bpy.data.objects["Bottle_Label"]
label.data.materials[0] = label.data.materials[0].copy()
label.data.materials[0].name = "Cavallo Chardonnay | paper and gold foil"
for node in label.data.materials[0].node_tree.nodes:
    if node.type != "TEX_IMAGE" or not node.image:
        continue
    if "InkMask" in node.image.name:
        filename = "Cavallo_Chardonnay_InkMask.png"
    elif "Artwork" in node.image.name:
        filename = "Cavallo_Chardonnay_Artwork.png"
    else:
        continue
    color_space = node.image.colorspace_settings.name
    image = bpy.data.images.load(str(assets / filename), check_existing=False)
    image.colorspace_settings.name = color_space
    image.pack()
    node.image = image

studio = bpy.data.collections.new("STUDIO 020 | white wine backlight")
scene.collection.children.link(studio)
front = scene.camera.matrix_world.translation.copy()
front.z = 0
front.normalize()
right = scene.camera.matrix_world.to_quaternion() @ Vector((1,0,0))
right.z = 0
right.normalize()
z_axis = Vector((0,0,1))
center = -front*.18 + z_axis*.15
width, height = .75, .65
verts = [center + right*x + z_axis*z
         for x,z in ((-width/2,-height/2),(width/2,-height/2),
                     (width/2,height/2),(-width/2,height/2))]
mesh = bpy.data.meshes.new("White wine rear diffusion")
mesh.from_pydata(verts, [], [(0,1,2,3)])
mesh.update()
screen = bpy.data.objects.new("WHITE WINE | rear diffusion panel", mesh)
studio.objects.link(screen)
screen.display_type = "WIRE"
screen.visible_camera = False
screen.visible_glossy = True
screen.visible_diffuse = False
screen.visible_volume_scatter = False
screen.visible_transmission = True
screen.visible_shadow = False
material = bpy.data.materials.new("Studio | white rear diffusion")
material.use_nodes = True
t = material.node_tree
t.nodes.clear()
translucent = t.nodes.new("ShaderNodeBsdfTranslucent")
translucent.inputs["Color"].default_value = (.9,.9,.9,1)
output = t.nodes.new("ShaderNodeOutputMaterial")
t.links.new(translucent.outputs[0],output.inputs["Surface"])
mesh.materials.append(material)

data = bpy.data.lights.new("WHITE WINE | rear area light", "AREA")
data.shape = "RECTANGLE"
data.size = .68
data.size_y = .56
data.energy = 4.5
lamp = bpy.data.objects.new("WHITE WINE | rear area light", data)
studio.objects.link(lamp)
lamp.location = -front*.34 + z_axis*.15
lamp.rotation_euler = (center - lamp.location).to_track_quat("-Z","Y").to_euler()
lamp.visible_glossy = False
lamp.visible_transmission = False
receivers = bpy.data.collections.new("LIGHT LINK | white wine rear diffusion")
receivers.objects.link(screen)
lamp.light_linking.receiver_collection = receivers
world = scene.world.copy()
scene.world = world
world_tree = world.node_tree
world_mix = next(n for n in world_tree.nodes if n.type == "MIX_SHADER")
ambient = world_mix.inputs[1].links[0].from_node
assert ambient.type == "BACKGROUND"
ambient.inputs["Color"].default_value = (1,1,1,1)
ambient.inputs["Strength"].default_value = .12

# Alternative passive white paper mode, ready to select and compare.
passive = bpy.data.materials.new("Studio | rear white paper (passive)")
passive.use_nodes = True
pt = passive.node_tree
pt.nodes.clear()
diffuse = pt.nodes.new("ShaderNodeBsdfDiffuse")
diffuse.inputs["Color"].default_value = (.90,.90,.90,1)
po = pt.nodes.new("ShaderNodeOutputMaterial")
pt.links.new(diffuse.outputs[0], po.inputs["Surface"])
passive.use_fake_user = True
mesh.materials.append(passive)
if "--paper-only" in args:
    for polygon in mesh.polygons:
        polygon.material_index = 1
    lamp.hide_render = True
    lamp.hide_viewport = True
    side_receivers = bpy.data.objects["03 | Softbox light"].light_linking.receiver_collection
    if screen.name not in side_receivers.objects:
        side_receivers.objects.link(screen)
scene["Wine variant"] = "Chardonnay — clear glass, pale straw liquid and rear diffusion"
scene["Product stage"] = "White wine optical study"
scene.render.filepath = ("//../renders/020b_white_wine_paper.png" if "--paper-only" in args
                         else "//../renders/020_bordeaux_white_wine.png")
scene.render.resolution_x = 2400
scene.render.resolution_y = 3600
scene.render.resolution_percentage = 100
scene.render.use_border = False
scene.cycles.samples = 128
scene.cycles.use_adaptive_sampling = True
scene.cycles.adaptive_threshold = .02
scene.cycles.use_denoising = True
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(destination),relative_remap=False)
