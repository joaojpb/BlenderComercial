"""Build a lowered curved bounce reflector with label-only light linking."""
import bpy
import math
import sys
from pathlib import Path
from mathutils import Vector

args = sys.argv[sys.argv.index("--") + 1:]
destination = Path(args[0]).resolve()
assert not destination.exists()
scene = bpy.context.scene
label = bpy.data.objects["Bottle_Label"]
studio = bpy.data.collections.new("STUDIO 016 | label")
scene.collection.children.link(studio)
receivers = bpy.data.collections.new("LIGHT LINK | label only")
receivers.objects.link(label)

front = scene.camera.matrix_world.translation.copy()
front.z = 0
front.normalize()
right = scene.camera.matrix_world.to_quaternion() @ Vector((1, 0, 0))
right.z = 0
right.normalize()
verts, faces = [], []
segments = 48
for i in range(segments + 1):
    theta = math.radians(-112 + 224 * i / segments)
    radial = math.cos(theta) * front + math.sin(theta) * right
    # An inclined sheet, front edge lower and farther out. The curved
    # reflector covers the changing reflection angles of the gold foil.
    for z, radius in ((.025, .25), (.184, .145)):
        p = radial * radius
        p.z = z
        verts.append(p)
    if i:
        a = (i - 1) * 2
        faces.append((a, a + 1, a + 3, a + 2))
mesh = bpy.data.meshes.new("Label curved reflector")
mesh.from_pydata(verts, [], faces)
mesh.update()
reflector = bpy.data.objects.new("LABEL | curved lowered reflector", mesh)
studio.objects.link(reflector)
reflector.display_type = "WIRE"
mat = bpy.data.materials.new("Label | neutral bounce radiance")
mat.use_nodes = True
tree = mat.node_tree
tree.nodes.clear()
emission = tree.nodes.new("ShaderNodeEmission")
emission.inputs["Color"].default_value = (1, 1, 1, 1)
emission.inputs["Strength"].default_value = .40
output = tree.nodes.new("ShaderNodeOutputMaterial")
tree.links.new(emission.outputs["Emission"], output.inputs["Surface"])
mesh.materials.append(mat)
reflector.visible_camera = False
reflector.visible_diffuse = False
reflector.visible_volume_scatter = False
reflector.visible_transmission = False
reflector.visible_shadow = False
reflector.light_linking.receiver_collection = receivers
reflector["Purpose"] = "Curved white reflector, simulated as calibrated neutral bounce"

# In Cycles, light linking limits direct illumination, but specular
# traversal can still hit the emitter geometry. Identify the previous hit
# on the physical label surface and route only its glossy reflection to
# this reflector. The other surfaces retain their original ray paths.
def label_reflection_mask(tree):
    nodes, links = tree.nodes, tree.links
    def math_node(op, a, b=None):
        n = nodes.new("ShaderNodeMath")
        n.operation = op
        for index, value in enumerate((a, b)):
            if value is None:
                continue
            if isinstance(value, (int, float)):
                n.inputs[index].default_value = value
            else:
                links.new(value, n.inputs[index])
        return n.outputs[0]
    path = nodes.new("ShaderNodeLightPath")
    geom = nodes.new("ShaderNodeNewGeometry")
    step = nodes.new("ShaderNodeVectorMath")
    step.operation = "SCALE"
    links.new(geom.outputs["Incoming"], step.inputs[0])
    links.new(path.outputs["Ray Length"], step.inputs["Scale"])
    prev = nodes.new("ShaderNodeVectorMath")
    prev.operation = "ADD"
    links.new(geom.outputs["Position"], prev.inputs[0])
    links.new(step.outputs[0], prev.inputs[1])
    xyz = nodes.new("ShaderNodeSeparateXYZ")
    links.new(prev.outputs[0], xyz.inputs[0])
    radial = nodes.new("ShaderNodeVectorMath")
    radial.operation = "MULTIPLY"
    links.new(prev.outputs[0], radial.inputs[0])
    radial.inputs[1].default_value = (1, 1, 0)
    length = nodes.new("ShaderNodeVectorMath")
    length.operation = "LENGTH"
    links.new(radial.outputs[0], length.inputs[0])
    unit = nodes.new("ShaderNodeVectorMath")
    unit.operation = "NORMALIZE"
    links.new(radial.outputs[0], unit.inputs[0])
    dot = nodes.new("ShaderNodeVectorMath")
    dot.operation = "DOT_PRODUCT"
    links.new(unit.outputs[0], dot.inputs[0])
    dot.inputs[1].default_value = front
    z_range = math_node("MULTIPLY", math_node("GREATER_THAN", xyz.outputs["Z"], .0749),
                        math_node("LESS_THAN", xyz.outputs["Z"], .1651))
    r_range = math_node("MULTIPLY", math_node("GREATER_THAN", length.outputs["Value"], .03744),
                        math_node("LESS_THAN", length.outputs["Value"], .0379))
    face = math_node("GREATER_THAN", dot.outputs["Value"], math.cos(math.radians(66)))
    label_mask = math_node("MULTIPLY", math_node("MULTIPLY", z_range, r_range), face)
    return label_mask, path.outputs["Is Glossy Ray"], math_node

def routing(material, label_only):
    t = material.node_tree
    out = next(n for n in t.nodes if n.type == "OUTPUT_MATERIAL")
    original = out.inputs["Surface"].links[0].from_socket
    mask, glossy, math_node = label_reflection_mask(t)
    if label_only:
        mask = math_node("SUBTRACT", 1, mask)
    hide = math_node("MULTIPLY", mask, glossy)
    transparent = t.nodes.new("ShaderNodeBsdfTransparent")
    mix = t.nodes.new("ShaderNodeMixShader")
    mix.label = "Route label foil reflection"
    t.links.new(hide, mix.inputs[0])
    t.links.new(original, mix.inputs[1])
    t.links.new(transparent.outputs[0], mix.inputs[2])
    t.links.new(mix.outputs[0], out.inputs["Surface"])

routing(mat, True)
for name in ("01 | White bounce wall", "02 | Tracing paper diffusion"):
    ob = bpy.data.objects[name]
    ob.data.materials[0] = ob.data.materials[0].copy()
    routing(ob.data.materials[0], False)

# A lower, grazing component represents the underside of the reflector.
# It illuminates the paper fibers without adding another hard foil highlight.
grazing = bpy.data.lights.new("LABEL | lower grazing bounce", "AREA")
grazing.shape = "RECTANGLE"
grazing.size = .18
grazing.size_y = .045
grazing.energy = .10
grazing.specular_factor = 0
light = bpy.data.objects.new("LABEL | lower grazing bounce", grazing)
studio.objects.link(light)
light.location = front * .105 + Vector((0, 0, .035))
light.rotation_euler = (Vector((0, 0, .125)) - light.location).to_track_quat("-Z", "Y").to_euler()
light.light_linking.receiver_collection = receivers
light.visible_glossy = False
light.visible_transmission = False

# The label is photographed with the new bounce. The studio light already
# has a dedicated receiver collection; leave its other receivers untouched.
existing_light = bpy.data.objects["03 | Softbox light"]
existing_receivers = existing_light.light_linking.receiver_collection
if existing_receivers and label.name in existing_receivers.objects:
    existing_receivers.objects.unlink(label)
scene["Label lighting"] = "Curved inclined reflector linked exclusively to Bottle_Label"
scene.render.filepath = "//../renders/016_bordeaux_label.png"
scene.render.resolution_x = 2400
scene.render.resolution_y = 3600
scene.render.resolution_percentage = 100
scene.cycles.samples = 128
scene.cycles.use_denoising = True
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(destination), relative_remap=False)
