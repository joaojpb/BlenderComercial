import bpy,sys
from pathlib import Path
args=sys.argv[sys.argv.index('--')+1:]
out=Path(args[0])
test='--test' in args
s=bpy.context.scene
s.render.engine='CYCLES'
cp=bpy.context.preferences.addons['cycles'].preferences
try:
    cp.compute_device_type='OPTIX'; cp.get_devices()
    gpu=any(d.type=='OPTIX' for d in cp.devices)
    for d in cp.devices: d.use=d.type=='OPTIX'
except Exception:
    gpu=False
s.cycles.device='GPU' if gpu else 'CPU'
s.cycles.samples=16 if test else 128
s.cycles.use_denoising=True
s.render.resolution_x=480 if test else 2400
s.render.resolution_y=720 if test else 3600
s.render.resolution_percentage=100
def render(path):
    s.render.filepath=str(path)
    bpy.ops.render.render(write_still=True)
render(out)
if test:
    wall=bpy.data.objects['01 | White bounce wall']
    paper=bpy.data.objects['02 | Tracing paper diffusion']
    wall.visible_glossy=False
    render(out.with_name('009_without_wall_reflection.png'))
    wall.visible_glossy=True; paper.visible_glossy=False
    render(out.with_name('009_without_paper_reflection.png'))
