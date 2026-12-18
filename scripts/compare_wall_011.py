"""Render a small comparison of the left reflection."""
import bpy,sys
from pathlib import Path
out=Path(sys.argv[sys.argv.index('--')+1]).resolve()
out.mkdir(parents=True,exist_ok=True)
s=bpy.context.scene
s.render.engine='CYCLES'; s.cycles.samples=32; s.cycles.use_denoising=True
s.render.resolution_x=1200; s.render.resolution_y=1800; s.render.resolution_percentage=100
s.render.use_border=True; s.render.use_crop_to_border=True
s.render.border_min_x=.33; s.render.border_max_x=.51
s.render.border_min_y=.025; s.render.border_max_y=.30
wall=bpy.data.objects['01 | White bounce wall']
for name,visible in [('on',True),('off',False)]:
    wall.visible_transmission=visible
    s.render.filepath=str(out/('011_wall_transmission_'+name+'.png'))
    bpy.ops.render.render(write_still=True)
