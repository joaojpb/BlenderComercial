"""Compare absorption and backdrop lighting without altering the saved scene."""
import bpy
from pathlib import Path
scene=bpy.context.scene
cp=bpy.context.preferences.addons["cycles"].preferences
cp.compute_device_type="OPTIX"; cp.get_devices()
for d in cp.devices: d.use=d.type=="OPTIX"
assert any(d.use for d in cp.devices)
scene.cycles.device="GPU"; scene.cycles.samples=32; scene.cycles.adaptive_threshold=.04
scene.render.resolution_x=480; scene.render.resolution_y=720; scene.render.resolution_percentage=100
dest=Path(bpy.data.filepath).resolve().parents[3]/"work"/"optical_tests"
dest.mkdir(parents=True,exist_ok=True)
def absorption(name):
    return next(n for n in bpy.data.materials[name].node_tree.nodes if n.type=="VOLUME_ABSORPTION")
g=absorption("Optics | glass to air 1.500")
w=absorption("Optics | wine absorption boundary")
g.inputs["Color"].default_value=(.05,.40,.05,1)
w.inputs["Color"].default_value=(.55,.015,.05,1)
back=bpy.data.objects["Back | diffused transmission"]
em=next(n for n in back.data.materials[0].node_tree.nodes if n.type=="EMISSION")
scene.camera=bpy.data.objects["CAM_Photo_Front"]
bpy.data.objects["Background | wash"].data.energy=55
for name,gd,wd,power in [("G",220,120,2),("H",220,160,4),("I",220,190,6)]:
    g.inputs["Density"].default_value=gd
    w.inputs["Density"].default_value=wd
    em.inputs["Strength"].default_value=power
    scene.render.filepath=str(dest/(name+".png"))
    bpy.ops.render.render(write_still=True)
    print("Rendered",name,flush=True)
