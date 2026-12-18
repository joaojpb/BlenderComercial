"""Compare the heel with paper visible and invisible to transmission rays."""
import bpy,sys
from pathlib import Path
out=Path(sys.argv[sys.argv.index('--')+1]).resolve()
out.mkdir(parents=True,exist_ok=True)
s=bpy.context.scene
s.render.engine='CYCLES'
s.cycles.samples=32
s.cycles.use_denoising=True
# Render only the heel at a reduced sampling rate for quick inspection.
s.render.resolution_x=1200; s.render.resolution_y=1800
s.render.resolution_percentage=100
s.render.use_border=True; s.render.use_crop_to_border=True
s.render.border_min_x=.33; s.render.border_max_x=.68
s.render.border_min_y=.025; s.render.border_max_y=.19
paper=bpy.data.objects['02 | Tracing paper diffusion']
for name,visible in [('transmission_on',True),('transmission_off',False)]:
    paper.visible_transmission=visible
    s.render.filepath=str(out/('010_'+name+'.png'))
    bpy.ops.render.render(write_still=True)
