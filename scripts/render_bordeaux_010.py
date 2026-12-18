import bpy,sys
args=sys.argv[sys.argv.index('--')+1:]
s=bpy.context.scene
test='--test' in args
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
s.render.use_border=False
s.render.filepath=args[0]
bpy.ops.render.render(write_still=True)
