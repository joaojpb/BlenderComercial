"""Create a floor-free optical study from phase 004. Run in a separate Blender process."""
import bpy
import math
import sys
from pathlib import Path
from mathutils import Vector

args=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
preview="--test" in args
scene=bpy.context.scene
bpy.context.window.view_layer=scene.view_layers["Front and macro"]
scene.camera=bpy.data.objects["CAM_Photo_Front"]
scene.render.engine="CYCLES"
cp=bpy.context.preferences.addons["cycles"].preferences
cp.compute_device_type="OPTIX"; cp.get_devices()
assert any(d.type=="OPTIX" for d in cp.devices)
for d in cp.devices: d.use=d.type=="OPTIX"
scene.cycles.device="GPU"
scene.cycles.use_denoising=True
scene.cycles.samples=32 if preview else 96
scene.render.resolution_x=600 if preview else 1200
scene.render.resolution_y=900 if preview else 1800
scene.render.resolution_percentage=100
scene.render.image_settings.file_format="PNG"
scene.render.image_settings.color_mode="RGB"

for name in ("Seamless | satin sweep","Seamless | contact surface",
             "Background | wash","Backdrop | wash"):
    ob=bpy.data.objects.get(name)
    if ob: ob.hide_render=True

# White for primary camera rays only. Other rays see a dim neutral world.
world=bpy.data.worlds.new("Optics study | camera white")
scene.world=world
world.use_nodes=True
t=world.node_tree
t.nodes.clear()
path=t.nodes.new("ShaderNodeLightPath")
dark=t.nodes.new("ShaderNodeBackground")
dark.inputs["Color"].default_value=(.18,.18,.18,1)
dark.inputs["Strength"].default_value=.12
white=t.nodes.new("ShaderNodeBackground")
white.inputs["Color"].default_value=(1,1,1,1)
white.inputs["Strength"].default_value=20
mix=t.nodes.new("ShaderNodeMixShader")
t.links.new(path.outputs["Is Camera Ray"],mix.inputs[0])
t.links.new(dark.outputs[0],mix.inputs[1])
t.links.new(white.outputs[0],mix.inputs[2])
out=t.nodes.new("ShaderNodeOutputWorld")
t.links.new(mix.outputs[0],out.inputs["Surface"])

glass=bpy.data.objects["Bottle_Glass"].data.materials[0]
absorb=next(n for n in glass.node_tree.nodes if n.type=="VOLUME_ABSORPTION")
absorb.inputs["Color"].default_value=(.28,.40,.16,1)
absorb.inputs["Density"].default_value=140
for name,factor in [("Key | broad lateral",.65),("Rim | narrow strip",.3),
                    ("Back | diffused transmission",3.0)]:
    ob=bpy.data.objects[name]
    n=next(n for n in ob.data.materials[0].node_tree.nodes if n.type=="EMISSION")
    n.inputs["Strength"].default_value*=factor
key=bpy.data.objects["Key | broad lateral"]
key.location=(.12,-.24,.16)
key.rotation_euler=(Vector((0,0,.16))-key.location).to_track_quat("-Z","Y").to_euler()
key.scale.x*=.75
key.scale.y*=.8
back=bpy.data.objects["Back | diffused transmission"]
back.location=(.025,.28,.20)
back.rotation_euler=(Vector((0,0,.20))-back.location).to_track_quat("-Z","Y").to_euler()

rig=bpy.data.collections.new("Optics study | black flags")
scene.collection.children.link(rig)
mat=bpy.data.materials.new("Optics study | matte black flag")
mat.use_nodes=True
p=next(n for n in mat.node_tree.nodes if n.type=="BSDF_PRINCIPLED")
p.inputs["Base Color"].default_value=(.002,.002,.002,1)
p.inputs["Roughness"].default_value=1
for x in (-.095,.095):
    mesh=bpy.data.meshes.new("Flag plane")
    mesh.from_pydata([(-.29,-.10,0),(.29,-.10,0),(.29,.10,0),(-.29,.10,0)],[],[(0,1,2,3)])
    mesh.update()
    ob=bpy.data.objects.new("Optics flag | "+("left" if x<0 else "right"),mesh)
    rig.objects.link(ob)
    ob.location=(x,.08,.15)
    ob.rotation_euler=(0,math.pi/2,0)
    ob.data.materials.append(mat)
    ob.visible_camera=False; ob.visible_diffuse=False; ob.visible_shadow=False
    ob.visible_glossy=True; ob.visible_transmission=True

for name in ("Seamless | satin sweep","Seamless | contact surface"):
    ob=bpy.data.objects.get(name)
    if ob: ob.hide_set(True)
if bpy.context.screen:
    for area in bpy.context.screen.areas:
        if area.type=="VIEW_3D":
            space=area.spaces.active
            space.region_3d.view_perspective="CAMERA"
            space.overlay.show_overlays=False
            space.shading.type="RENDERED"

if preview:
    scene.render.filepath=str(Path(__file__).resolve().parent/"dark_no_floor_test.png")
else:
    # Explicit destination arguments keep the source scene untouched.
    dest=Path(args[0]).resolve()
    image=Path(args[1]).resolve()
    assert not dest.exists(), f"Destination already exists: {dest}"
    image.parent.mkdir(parents=True,exist_ok=True)
    scene.render.filepath="//../renders/005_dark_glass_no_floor.png"
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(dest),relative_remap=False)
    scene.render.filepath=str(image)
print("RENDER floor-free optical study",flush=True)
bpy.ops.render.render(write_still=True)
