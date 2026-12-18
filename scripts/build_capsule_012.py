"""Add independent capsule illumination to a product scene."""
import bpy
import sys
from pathlib import Path
from mathutils import Vector

args = sys.argv[sys.argv.index("--") + 1:]
destination = Path(args[0]).resolve()
assert not destination.exists(), destination
scene = bpy.context.scene
capsule = bpy.data.objects["Bottle_Capsule"]
# Prevent the newly illuminated capsule from appearing in secondary glass
# reflections. Its camera visibility and direct lighting remain enabled.
capsule.visible_glossy = False
capsule.visible_transmission = False
studio = bpy.data.collections.new("STUDIO 012 | capsule")
scene.collection.children.link(studio)
receivers = bpy.data.collections.new("LIGHT LINK | capsule only")
receivers.objects.link(capsule)

def area(name, position, target, width, height, power):
    data = bpy.data.lights.new(name, "AREA")
    data.shape = "RECTANGLE"
    data.size = width
    data.size_y = height
    data.energy = power
    obj = bpy.data.objects.new(name, data)
    studio.objects.link(obj)
    obj.location = position
    obj.rotation_euler = (Vector(target) - obj.location).to_track_quat("-Z", "Y").to_euler()
    obj.light_linking.receiver_collection = receivers
    return obj

# The front foam board is represented optically by a broad, low-power area
# emitter. This lets Cycles link the bounced illumination to the capsule.
front = area("CAPSULE | frontal foam bounce", (-.021, -.165, .277),
             (0, 0, .269), .20, .115, .15)
front["Purpose"] = "Illumination returned by the front white foam board"
upper = area("CAPSULE | elevated soft light", (.025, -.17, .438),
             (0, 0, .273), .12, .115, .24)

# White board geometry is available for positioning and studio inspection.
# The linked area emitter represents its reflected radiance.
mesh = bpy.data.meshes.new("Capsule foam board")
mesh.from_pydata([(-.10,-.0575,0),(.10,-.0575,0),(.10,.0575,0),(-.10,.0575,0)], [], [(0,1,2,3)])
mesh.update()
board = bpy.data.objects.new("CAPSULE | white foam board (position guide)", mesh)
studio.objects.link(board)
board.parent = front
board.location = (0,0,-.002)
board.display_type = "WIRE"
board.hide_render = True
board["Purpose"] = "White bounce board, simulated by the linked area light"

scene["Capsule lighting"] = "Capsule-only light linking: elevated light and frontal foam bounce"
scene.render.filepath = "//../renders/012_bordeaux_capsule.png"
scene.render.resolution_x = 2400
scene.render.resolution_y = 3600
scene.render.resolution_percentage = 100
scene.cycles.samples = 128
scene.cycles.use_denoising = True
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(destination), relative_remap=False)
