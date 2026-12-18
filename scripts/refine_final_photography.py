"""Finish optical calibration and prepare centered label orientations."""
import bpy, math
from mathutils import Matrix, Vector
from pathlib import Path
assert Path(bpy.data.filepath).name == "004_photorealistic_bottle.blend"
scene = bpy.context.scene
assert not bpy.data.collections.get("LABEL | Quarter orientation")

def absorption(name, density, color):
    n = next(n for n in bpy.data.materials[name].node_tree.nodes if n.type == "VOLUME_ABSORPTION")
    n.inputs["Density"].default_value = density
    n.inputs["Color"].default_value = (*color, 1)
absorption("Optics | glass to air 1.500", 50, (.45, .47, .40))
absorption("Optics | wine absorption boundary", 300, (.52, .015, .05))
bpy.data.objects["Bottle_BackLabel"].hide_render = True
bpy.data.objects["Bottle_BackLabel"].hide_viewport = True
bpy.data.objects["Bottle_BackLabel"]["Use"] = "Optional rear label; disabled for the photographic views."

for name in ("Key | broad lateral", "Rim | narrow strip", "Back | diffused transmission"):
    t = bpy.data.objects[name].data.materials[0].node_tree
    mix = next(n for n in t.nodes if n.type == "MIX_SHADER")
    previous = mix.inputs[0].links[0].from_socket
    geo = t.nodes.new("ShaderNodeNewGeometry")
    sep = t.nodes.new("ShaderNodeSeparateXYZ")
    t.links.new(geo.outputs["Position"], sep.inputs[0])
    ramp = t.nodes.new("ShaderNodeMapRange")
    ramp.interpolation_type = "SMOOTHERSTEP"
    ramp.inputs["From Min"].default_value = .005
    ramp.inputs["From Max"].default_value = .19
    t.links.new(sep.outputs["Z"], ramp.inputs["Value"])
    mul = t.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    t.links.new(previous, mul.inputs[0])
    t.links.new(ramp.outputs[0], mul.inputs[1])
    t.links.new(mul.outputs[0], mix.inputs[0])
back = bpy.data.objects["Back | diffused transmission"]
next(n for n in back.data.materials[0].node_tree.nodes if n.type == "EMISSION").inputs["Strength"].default_value = 1.5
for o in bpy.data.collections["STUDIO | Photographic"].objects:
    if o.name.startswith(("Flag |", "Bounce |")):
        o.visible_glossy = False
        o.visible_transmission = False
        o.visible_shadow = False

label = bpy.data.objects["Bottle_Label"]
linked = list(label.users_collection)
front = bpy.data.collections.new("LABEL | Front orientation")
quarter = bpy.data.collections.new("LABEL | Quarter orientation")
scene.collection.children.link(front)
scene.collection.children.link(quarter)
asset = bpy.data.collections["ASSET | Bordeaux 750"]
asset.objects.unlink(label)
front.objects.link(label)
copy = label.copy()
copy.name = "Bottle_Label | Quarter"
quarter.objects.link(copy)
copy.matrix_world = Matrix.Rotation(math.atan2(.56, 1), 4, "Z") @ label.matrix_world
for coll in linked:
    if coll != asset and coll.name in ("LINK | label illumination", "LINK | paper grazing", "LINK | print and capsule"):
        coll.objects.link(copy)
cam = bpy.data.objects["CAM_Photo_ThreeQuarter"]
cam.location.z = .245
cam.rotation_euler = (Vector((0, 0, .15)) - cam.location).to_track_quat("-Z", "Y").to_euler()
base_layer = scene.view_layers[0]
base_layer.name = "Front and macro"
other = scene.view_layers.new("Three-quarter")
base_layer.layer_collection.children[quarter.name].exclude = True
other.layer_collection.children[front.name].exclude = True
scene.render.use_single_layer = True
scene.camera = bpy.data.objects["CAM_Photo_Front"]
bpy.context.window.view_layer = base_layer
v = bpy.context.preferences.filepaths.save_version
try:
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
finally:
    bpy.context.preferences.filepaths.save_version = v
print("Photographic calibration and label orientations saved")
