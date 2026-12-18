"""Apply reflection visibility controls to the manually adjusted scene."""
import bpy,sys
from pathlib import Path
dest=Path(sys.argv[sys.argv.index('--')+1]).resolve()
assert not dest.exists()
wall=bpy.data.objects['01 | White bounce wall']
paper=bpy.data.objects['02 | Tracing paper diffusion']
wall.visible_transmission=False
paper.visible_transmission=False
for ob in (wall,paper):
    ob.visible_camera=False
    assert ob.visible_glossy
# The overview fill is not needed for the opaque red-wine product.
fill=bpy.data.objects['Overview | fill']
fill.hide_render=True
fill.hide_viewport=True
for name in ('03 | Softbox housing','03 | Softbox face'):
    ob=bpy.data.objects[name]
    ob.hide_render=True; ob.hide_viewport=True; ob.hide_set(True)
assert not bpy.data.objects['03 | Softbox light'].hide_render
s=bpy.context.scene
s['Reflection visibility']='Wall and paper glossy on, transmission off'
s['Product lighting']='Side area light only; overview fill disabled'
s.render.filepath='//../renders/011_bordeaux_reflections.png'
s.render.resolution_x=2400; s.render.resolution_y=3600
s.render.resolution_percentage=100
s.cycles.samples=128; s.cycles.use_denoising=True
bpy.ops.file.pack_all()
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(dest),relative_remap=False)
