"""Remove the paper's secondary image through the glass and hide box geometry."""
import bpy,sys
from pathlib import Path
dest=Path(sys.argv[sys.argv.index('--')+1]).resolve()
assert not dest.exists()
for name in ('03 | Softbox housing','03 | Softbox face'):
    ob=bpy.data.objects[name]
    ob.hide_render=True
    ob.hide_viewport=True
    ob.hide_set(True)
paper=bpy.data.objects['02 | Tracing paper diffusion']
paper.visible_transmission=False
# Glossy visibility stays enabled for the intended right-hand reflection.
assert paper.visible_glossy
assert not bpy.data.objects['03 | Softbox light'].hide_render
s=bpy.context.scene
s['Paper reflection control']='Glossy on, transmission off to suppress the secondary image at the heel'
s.render.filepath='//../renders/010_bordeaux_heel.png'
s.render.resolution_x=2400; s.render.resolution_y=3600
s.render.resolution_percentage=100
s.cycles.samples=128; s.cycles.use_denoising=True
bpy.ops.file.pack_all()
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(dest),relative_remap=False)
