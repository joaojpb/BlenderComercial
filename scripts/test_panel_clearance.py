"""Check reflections with diffusion panels clear of the studio floor."""
import bpy
from pathlib import Path
from mathutils import Vector
scene=bpy.context.scene
cp=bpy.context.preferences.addons["cycles"].preferences
cp.compute_device_type="OPTIX"; cp.get_devices()
for d in cp.devices: d.use=d.type=="OPTIX"
scene.cycles.device="GPU"; scene.cycles.samples=48; scene.cycles.adaptive_threshold=.03
scene.render.resolution_x=900; scene.render.resolution_y=1350; scene.render.resolution_percentage=100
dest=Path(bpy.data.filepath).resolve().parents[3]/"work"/"panel_tests"
dest.mkdir(parents=True,exist_ok=True)
def panels():
    for name,pos,scale in [
        ("Key | broad lateral",(.27,-.12,.28),(1,.54/.72,1)),
        ("Rim | narrow strip",(-.23,.07,.27),(1,.52/.66,1)),
        ("Back | diffused transmission",(.13,.23,.27),(.18/.32,.52/.72,1))]:
        ob=bpy.data.objects[name]; ob.location=pos; ob.scale=scale
        ob.rotation_euler=(Vector((0,0,pos[2]))-ob.location).to_track_quat("-Z","Y").to_euler()
        for n in ob.data.materials[0].node_tree.nodes:
            if n.type=="MAP_RANGE" and abs(n.inputs["From Max"].default_value-.18)<.001:
                n.inputs["From Max"].default_value=.46
panels()
scene.camera=bpy.data.objects["CAM_Photo_Front"]
scene.render.filepath=str(dest/"clearance_front.png"); bpy.ops.render.render(write_still=True)
scene.camera=bpy.data.objects["CAM_Photo_ThreeQuarter"]
scene.render.filepath=str(dest/"clearance_quarter.png"); bpy.ops.render.render(write_still=True)
