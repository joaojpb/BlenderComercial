"""Build the side-lit tracing-paper studio from a saved bottle scene."""
import bpy
import sys
from mathutils import Vector
from pathlib import Path

args=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
test="--test" in args
scene=bpy.context.scene
layer=scene.view_layers["Front and macro"]
bpy.context.window.view_layer=layer
for other in list(scene.view_layers):
    if other != layer:
        scene.view_layers.remove(other)

keep={"Bottle_Glass","Bottle_Wine","Bottle_Cork","Bottle_Capsule",
      "Bottle_Label","Bottle_BackLabel"}
for name in list(keep):
    ob=bpy.data.objects.get(name)
    if ob:
        parent=ob.parent
        while parent:
            keep.add(parent.name)
            parent=parent.parent
for ob in list(scene.objects):
    if ob.name not in keep:
        bpy.data.objects.remove(ob,do_unlink=True)
for col in list(bpy.data.collections):
    if not col.objects and not col.children:
        bpy.data.collections.remove(col)

rig=bpy.data.collections.new("STUDIO 006 | wall and tracing paper")
scene.collection.children.link(rig)
def material(name,color):
    m=bpy.data.materials.new(name)
    m.diffuse_color=(*color,1)
    m.use_nodes=True
    p=next(n for n in m.node_tree.nodes if n.type=="BSDF_PRINCIPLED")
    p.inputs["Base Color"].default_value=(*color,1)
    p.inputs["Roughness"].default_value=.8
    return m
def quad(name,points,mat):
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata(points,[],[(0,1,2,3)])
    mesh.update()
    ob=bpy.data.objects.new(name,mesh)
    rig.objects.link(ob)
    ob.data.materials.append(mat)
    return ob
def vertical_panel(name,a,b,z0,z1,mat):
    return quad(name,[(a[0],a[1],z0),(b[0],b[1],z0),
                      (b[0],b[1],z1),(a[0],a[1],z1)],mat)
wallmat=material("Studio | matte white bounce",(.82,.82,.82))
wall=vertical_panel("01 | White bounce wall",(-.22,-.30),(-.22,.38),-.13,.48,wallmat)

paper=bpy.data.materials.new("Studio | tracing paper diffusion")
paper.diffuse_color=(.88,.88,.88,1)
paper.use_nodes=True
t=paper.node_tree; t.nodes.clear()
diff=t.nodes.new("ShaderNodeBsdfDiffuse")
diff.inputs["Color"].default_value=(.88,.88,.88,1)
diff.inputs["Roughness"].default_value=.6
trans=t.nodes.new("ShaderNodeBsdfTranslucent")
trans.inputs["Color"].default_value=(.9,.9,.9,1)
mix=t.nodes.new("ShaderNodeMixShader")
mix.inputs[0].default_value=.72
t.links.new(diff.outputs[0],mix.inputs[1]); t.links.new(trans.outputs[0],mix.inputs[2])
out=t.nodes.new("ShaderNodeOutputMaterial")
t.links.new(mix.outputs[0],out.inputs["Surface"])
a=Vector((.065,-.28,0)); b=Vector((.34,.15,0))
sheet=vertical_panel("02 | Tracing paper diffusion",a,b,-.10,.43,paper)
center=(a+b)/2; center.z=.165
direction=(b-a).normalized()
normal=Vector((direction.y,-direction.x,0)).normalized()
source=center+normal*.27
rotation=(center-source).to_track_quat("-Z","Y").to_euler()

light=bpy.data.lights.new("03 | Softbox light","AREA")
light.shape="RECTANGLE"; light.size=.32; light.size_y=.48; light.energy=12
lamp=bpy.data.objects.new("03 | Softbox light",light)
rig.objects.link(lamp); lamp.location=source; lamp.rotation_euler=rotation

housingmat=material("Studio | softbox housing",(.045,.027,.018))
# The housing sits behind the light emitting plane.
bpy.ops.mesh.primitive_cube_add(size=1)
housing=bpy.context.object
for col in list(housing.users_collection): col.objects.unlink(housing)
rig.objects.link(housing)
housing.name="03 | Softbox housing"
housing.location=source+normal*.048
housing.rotation_euler=rotation
housing.scale=(.34,.50,.08)
housing.data.materials.append(housingmat)
bevel=housing.modifiers.new("Soft edges","BEVEL"); bevel.width=.025; bevel.segments=3

emit=bpy.data.materials.new("Studio | softbox face")
emit.use_nodes=True
et=emit.node_tree; et.nodes.clear()
en=et.nodes.new("ShaderNodeEmission"); en.inputs["Strength"].default_value=1.5
eo=et.nodes.new("ShaderNodeOutputMaterial"); et.links.new(en.outputs[0],eo.inputs["Surface"])
me=bpy.data.meshes.new("Softbox face")
me.from_pydata([(-.16,-.24,0),(.16,-.24,0),(.16,.24,0),(-.16,.24,0)],[],[(0,1,2,3)])
me.update()
face=bpy.data.objects.new("03 | Softbox face",me); rig.objects.link(face)
face.location=source+(-normal)*.001
face.rotation_euler=rotation; face.data.materials.append(emit)
face.visible_diffuse=False; face.visible_shadow=False

def camera(name,loc,target):
    data=bpy.data.cameras.new(name)
    ob=bpy.data.objects.new(name,data); rig.objects.link(ob)
    ob.location=loc
    ob.rotation_euler=(Vector(target)-ob.location).to_track_quat("-Z","Y").to_euler()
    data.clip_start=.005
    return ob
product=camera("CAM_006_Product",(-.13,-1.02,.16),(0,0,.15))
product.data.lens=92; product.data.sensor_fit="VERTICAL"; product.data.sensor_height=32
overview=camera("CAM_006_Studio_Overview",(.65,-.85,2.15),(.08,-.02,.15))
overview.data.type="ORTHO"; overview.data.ortho_scale=1.65
overview_rig=bpy.data.collections.new("STUDIO 006 | overview lighting")
scene.collection.children.link(overview_rig)
filldata=bpy.data.lights.new("Overview | fill","AREA")
filldata.energy=35; filldata.shape="DISK"; filldata.size=1.0
fill=bpy.data.objects.new("Overview | fill",filldata)
overview_rig.objects.link(fill)
fill.location=(0,-.3,1.15)
fill.rotation_euler=(Vector((.08,-.02,.15))-fill.location).to_track_quat("-Z","Y").to_euler()
overview_layer=scene.view_layers.new("Studio overview")
layer.layer_collection.children[overview_rig.name].exclude=True
bpy.context.window.view_layer=layer
scene.camera=product
scene.render.engine="CYCLES"
cp=bpy.context.preferences.addons["cycles"].preferences
cp.compute_device_type="OPTIX"; cp.get_devices()
gpu=any(d.type=="OPTIX" for d in cp.devices)
for d in cp.devices: d.use=d.type=="OPTIX"
scene.cycles.device="GPU" if gpu else "CPU"
scene.cycles.samples=32 if test else 96
scene.cycles.use_denoising=True
scene.render.resolution_x=600 if test else 1200
scene.render.resolution_y=900 if test else 1800
scene.render.resolution_percentage=100
scene.render.image_settings.file_format="PNG"
scene.render.image_settings.color_mode="RGB"
scene.render.filepath="//../renders/006_studio_product.png"
if bpy.context.screen:
    for area in bpy.context.screen.areas:
        if area.type=="VIEW_3D":
            area.spaces.active.region_3d.view_perspective="CAMERA"
            area.spaces.active.overlay.show_overlays=False
            area.spaces.active.shading.type="RENDERED"
if not test:
    dest=Path(args[0]).resolve()
    assert not dest.exists(), f"Scene already exists: {dest}"
    bpy.ops.file.pack_all()
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(dest),relative_remap=False)
outdir=Path(args[1] if not test else Path(__file__).resolve().parent).resolve()
outdir.mkdir(parents=True,exist_ok=True)
scene.render.filepath=str(outdir/("006_test_product.png" if test else "006_studio_product.png"))
print("RENDER PRODUCT",flush=True)
bpy.ops.render.render(write_still=True)
scene.camera=overview
bpy.context.window.view_layer=overview_layer
scene.render.resolution_x=800 if test else 1600
scene.render.resolution_y=650 if test else 1300
scene.render.filepath=str(outdir/("006_test_overview.png" if test else "006_studio_overview.png"))
print("RENDER OVERVIEW",flush=True)
bpy.ops.render.render(write_still=True)
