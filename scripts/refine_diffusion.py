"""Route the strip sources through physical diffusion panels."""
import bpy
def apply_diffusion():
    for side in ("Left","Right"):
        source=bpy.data.objects[side+" | strip source"]
        panel=bpy.data.objects[side+" | diffusion"]
        receiver=bpy.data.collections.new("LINK | "+side+" diffusion")
        receiver.objects.link(panel)
        source.light_linking.receiver_collection=receiver
        source.visible_transmission=False
        source.visible_glossy=False
        source.data.energy *= 2.0

if __name__=="__main__":
    import sys
    from pathlib import Path
    apply_diffusion()
    if "--test" in sys.argv:
        s=bpy.context.scene
        p=bpy.context.preferences.addons["cycles"].preferences
        p.compute_device_type="OPTIX"; p.get_devices()
        for d in p.devices: d.use=d.type=="OPTIX"
        s.render.resolution_x=800; s.render.resolution_y=1000
        s.cycles.samples=48; s.cycles.adaptive_threshold=.025
        s.camera=bpy.data.objects["CAM_Hero_Product"]
        root=Path(bpy.data.filepath).resolve().parents[1]
        s.render.filepath=str(root.parents[1]/"work"/"studio_previews"/"diffusion_test.png")
        bpy.ops.render.render(write_still=True)
