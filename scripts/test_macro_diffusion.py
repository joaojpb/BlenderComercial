"""Check the transmitted source's edge softness in a macro view."""
import bpy
from pathlib import Path
scene=bpy.context.scene
cp=bpy.context.preferences.addons["cycles"].preferences
cp.compute_device_type="OPTIX"; cp.get_devices()
for d in cp.devices: d.use=d.type=="OPTIX"
scene.cycles.device="GPU"; scene.cycles.samples=48; scene.cycles.adaptive_threshold=.03
scene.camera=bpy.data.objects["CAM_Photo_Macro"]
scene.render.resolution_x=800; scene.render.resolution_y=1000; scene.render.resolution_percentage=100
dest=Path(bpy.data.filepath).resolve().parents[3]/"work"/"macro_diffusion"
dest.mkdir(parents=True,exist_ok=True)
mat=bpy.data.objects["Back | diffused transmission"].data.materials[0]
for n in mat.node_tree.nodes:
    if n.type=="MAP_RANGE" and abs(n.inputs["From Max"].default_value-.18)<.001:
        n.inputs["From Max"].default_value=.46
scene.render.filepath=str(dest/"soft.png"); bpy.ops.render.render(write_still=True)
