"""Compare off-axis diffusion positions in a temporary render session."""
import bpy
from pathlib import Path
from mathutils import Vector
scene=bpy.context.scene
cp=bpy.context.preferences.addons["cycles"].preferences
cp.compute_device_type="OPTIX"; cp.get_devices()
for d in cp.devices: d.use=d.type=="OPTIX"
assert any(d.use for d in cp.devices)
scene.cycles.device="GPU"; scene.cycles.samples=48; scene.cycles.adaptive_threshold=.03
scene.camera=bpy.data.objects["CAM_Photo_Front"]
scene.render.resolution_x=600; scene.render.resolution_y=900; scene.render.resolution_percentage=100
dest=Path(bpy.data.filepath).resolve().parents[3]/"work"/"light_tests"
dest.mkdir(parents=True,exist_ok=True)
back=bpy.data.objects["Back | diffused transmission"]
em=next(n for n in back.data.materials[0].node_tree.nodes if n.type=="EMISSION")
for name,pos,power in [("A",(.13,.23,.19),2),("B",(.13,.23,.19),8),("C",(.09,.25,.20),3)]:
    back.location=pos
    back.rotation_euler=(Vector((0,0,.15))-back.location).to_track_quat("-Z","Y").to_euler()
    em.inputs["Strength"].default_value=power
    scene.render.filepath=str(dest/(name+".png"))
    bpy.ops.render.render(write_still=True)
    print("Rendered",name,flush=True)
