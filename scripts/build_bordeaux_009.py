"""Center the label, isolate studio reflections and form heel stippling."""
import bpy, math, sys
import numpy as np
from pathlib import Path
from mathutils import Vector

dest=Path(sys.argv[sys.argv.index('--')+1]).resolve()
assert not dest.exists(), dest
s=bpy.context.scene

# Keep the sheet and bounce visible to reflection rays. The physical lamp
# housing and its face remain in the studio overview but cannot appear in glass.
for name in ('03 | Softbox housing','03 | Softbox face','03 | Softbox light',
             'Overview | fill'):
    ob=bpy.data.objects[name]
    ob.visible_glossy=False
    ob.visible_transmission=False
    if ob.type=='LIGHT':
        ob.data.specular_factor=0.0

# White camera background with no uniform environment contribution to glass.
world=s.world.node_tree
mix=next(n for n in world.nodes if n.type=='MIX_SHADER')
ambient=mix.inputs[1].links[0].from_node
assert ambient.type=='BACKGROUND'
ambient.inputs['Strength'].default_value=0.0

# Match the existing framing when switching to 100 mm.
target=Vector((0,0,.151))
for ob in s.objects:
    if ob.type=='CAMERA':
        old=ob.data.lens
        ob.location=target+(ob.location-target)*(100.0/old)
        ob.data.lens=100.0

# Rotate both labels around the bottle axis to face the product camera.
cam=s.camera
angle=math.atan2(cam.location.y,cam.location.x)+math.pi/2
for name in ('Bottle_Label','Bottle_BackLabel'):
    ob=bpy.data.objects[name]
    ob.rotation_euler.z+=angle

# The original lathe has 256 vertices per ring. Refine the outer heel only,
# with joined transitions to the original resolution and smooth raised dots.
glass=bpy.data.objects['Bottle_Glass']
old=glass.data
coords=np.empty(len(old.vertices)*3,dtype=np.float32)
old.vertices.foreach_get('co',coords)
coords=coords.reshape(-1,3)
radius=np.hypot(coords[:,0],coords[:,1])
cuts=np.flatnonzero((np.abs(np.diff(radius))>2e-8) |
                    (np.abs(np.diff(coords[:,2]))>2e-8))+1
starts=np.r_[0,cuts]; ends=np.r_[cuts,len(coords)]
assert set(ends-starts)=={1,256}
profile=[(float(radius[i]),float(coords[i,2])) for i in starts]
start=next(i for i,(r,z) in enumerate(profile) if abs(r-.032)<1e-7 and abs(z)<1e-7)
end=next(i for i,(r,z) in enumerate(profile) if i>start and abs(r-.0374)<1e-7 and abs(z-.012)<1e-7)
refined=[(r,z,False) for r,z in profile[:start]]
# Evaluate the original cubic directly to avoid flat bands between old rings.
control=((.032,0),(.035,0),(.0374,.003),(.0374,.012))
for k in range(193):
    t=k/192; u=1-t
    r,z=(u**3*control[0][j]+3*u*u*t*control[1][j]+3*u*t*t*control[2][j]+t**3*control[3][j] for j in range(2))
    refined.append((r,z,True))
refined.extend((r,z,False) for r,z in profile[end+1:])

verts=[]; rings=[]; faces=[]
for r,z,high in refined:
    n=1 if r<1e-8 else (1024 if high else 256)
    start=len(verts)
    if n==1:
        verts.append((0,0,z))
    else:
        theta=np.arange(n)*math.tau/n
        bump=np.zeros(n)
        if high:
            # Twelve groups of three low embossed oval marks around the heel.
            centers=[math.radians(30*g+4.2*j+1.5) for g in range(12) for j in (-1,0,1)]
            for a in centers:
                da=(theta-a+math.pi)%math.tau-math.pi
                d2=(da*r/.00080)**2+((z-.0079)/.00105)**2
                bump+=.00014*np.maximum(0,1-d2)**2
        rr=r+bump
        verts.extend(zip((rr*np.cos(theta)).tolist(),(rr*np.sin(theta)).tolist(),[z]*n))
    rings.append((start,n))

for (a,na),(b,nb) in zip(rings,rings[1:]):
    if na==nb==1: continue
    if na==1:
        for j in range(nb): faces.append((a,b+(j+1)%nb,b+j))
    elif nb==1:
        for j in range(na): faces.append((a+j,a+(j+1)%na,b))
    elif na==nb:
        for j in range(na):
            k=(j+1)%na
            faces.append((a+j,a+k,b+k,b+j))
    elif na==256 and nb==1024:
        for j in range(256):
            k=(j+1)%256
            faces.append((a+j,a+k,b+(4*k)%1024,b+4*j+3))
            for q in (3,2,1):
                faces.append((a+j,b+4*j+q,b+4*j+q-1))
    elif na==1024 and nb==256:
        for j in range(256):
            k=(j+1)%256
            for q in range(3):
                faces.append((a+4*j+q,a+4*j+q+1,b+j))
            faces.append((a+4*j+3,a+(4*k)%1024,b+k,b+j))
    else:
        raise RuntimeError((na,nb))
mesh=bpy.data.meshes.new('Glass | molded heel stippling')
mesh.from_pydata(verts,[],faces); mesh.update()
for mat in old.materials: mesh.materials.append(mat)
mesh.polygons.foreach_set('use_smooth',np.ones(len(mesh.polygons),dtype=bool))
glass.data=mesh

import bmesh
bm=bmesh.new(); bm.from_mesh(mesh)
bad=sum(not e.is_manifold for e in bm.edges)
flipped=sum(e.is_manifold and not e.is_contiguous for e in bm.edges)
vol=bm.calc_volume(signed=True)
bm.free()
assert bad==0 and flipped==0 and vol>0,(bad,flipped,vol)
print('GLASS',len(mesh.vertices),'vertices',bad,'nonmanifold',flipped,'inconsistent',flush=True)
s['Heel stippling']='12 groups of 3 molded dots, 0.14 mm relief'
s['Studio reflections']='Bounce wall and tracing paper; softbox housing and face excluded from glossy rays'
s.render.filepath='//../renders/009_bordeaux_reflections.png'

light=bpy.data.objects['03 | Softbox light']
receivers=bpy.data.collections.new('LIGHT LINK | softbox receivers')
for name in ('01 | White bounce wall','02 | Tracing paper diffusion',
             'Bottle_Label','Bottle_BackLabel','Bottle_Capsule','Bottle_Cork'):
    receivers.objects.link(bpy.data.objects[name])
light.light_linking.receiver_collection=receivers
# The modeled face is a visual representation of the area light. Keep it
# luminous to the overview camera without sampling it as a second emitter.
face=bpy.data.objects['03 | Softbox face']
mat=face.data.materials[0].copy()
face.data.materials[0]=mat
t=mat.node_tree
em=next(n for n in t.nodes if n.type=='EMISSION')
path=t.nodes.new('ShaderNodeLightPath')
mul=t.nodes.new('ShaderNodeMath'); mul.operation='MULTIPLY'
mul.inputs[1].default_value=em.inputs['Strength'].default_value
t.links.new(path.outputs['Is Camera Ray'],mul.inputs[0])
t.links.new(mul.outputs[0],em.inputs['Strength'])

light=bpy.data.objects['03 | Softbox light']
t=light.data.node_tree
em=next(n for n in t.nodes if n.type=='EMISSION')
path=t.nodes.new('ShaderNodeLightPath')
mx=t.nodes.new('ShaderNodeMath'); mx.operation='MAXIMUM'
t.links.new(path.outputs['Is Reflection Ray'],mx.inputs[0])
t.links.new(path.outputs['Is Transmission Ray'],mx.inputs[1])
inv=t.nodes.new('ShaderNodeMath'); inv.operation='SUBTRACT'
inv.inputs[0].default_value=1
t.links.new(mx.outputs[0],inv.inputs[1])
t.links.new(inv.outputs[0],em.inputs['Strength'])

for name in ('01 | White bounce wall','02 | Tracing paper diffusion'):
    ob=bpy.data.objects[name]
    mat=ob.data.materials[0].copy(); ob.data.materials[0]=mat
    t=mat.node_tree
    out=next(n for n in t.nodes if n.type=='OUTPUT_MATERIAL')
    source=out.inputs['Surface'].links[0].from_socket
    path=t.nodes.new('ShaderNodeLightPath')
    trans=t.nodes.new('ShaderNodeMath'); trans.operation='GREATER_THAN'
    t.links.new(path.outputs['Transmission Depth'],trans.inputs[0])
    trans.inputs[1].default_value=.5
    gloss=t.nodes.new('ShaderNodeMath'); gloss.operation='GREATER_THAN'
    t.links.new(path.outputs['Glossy Depth'],gloss.inputs[0])
    gloss.inputs[1].default_value=1.5
    mx=t.nodes.new('ShaderNodeMath'); mx.operation='MAXIMUM'
    t.links.new(trans.outputs[0],mx.inputs[0]); t.links.new(gloss.outputs[0],mx.inputs[1])
    # Fade the filter near the heel to preserve smooth reflections on its curve.
    geo=t.nodes.new('ShaderNodeNewGeometry')
    dist=t.nodes.new('ShaderNodeVectorMath'); dist.operation='SCALE'
    t.links.new(geo.outputs['Incoming'],dist.inputs[0])
    t.links.new(path.outputs['Ray Length'],dist.inputs['Scale'])
    prev=t.nodes.new('ShaderNodeVectorMath'); prev.operation='ADD'
    t.links.new(geo.outputs['Position'],prev.inputs[0]); t.links.new(dist.outputs[0],prev.inputs[1])
    xyz=t.nodes.new('ShaderNodeSeparateXYZ'); t.links.new(prev.outputs[0],xyz.inputs[0])
    fade=t.nodes.new('ShaderNodeMapRange'); fade.interpolation_type='SMOOTHSTEP'
    t.links.new(xyz.outputs['Z'],fade.inputs['Value'])
    fade.inputs['From Min'].default_value=.012
    fade.inputs['From Max'].default_value=.035
    gated=t.nodes.new('ShaderNodeMath'); gated.operation='MULTIPLY'
    t.links.new(mx.outputs[0],gated.inputs[0]); t.links.new(fade.outputs[0],gated.inputs[1])
    black=t.nodes.new('ShaderNodeBsdfDiffuse')
    black.inputs['Color'].default_value=(0,0,0,1)
    mix=t.nodes.new('ShaderNodeMixShader')
    t.links.new(gated.outputs[0],mix.inputs[0])
    faint=t.nodes.new('ShaderNodeMixShader')
    faint.inputs[0].default_value=.90
    t.links.new(source,faint.inputs[1]); t.links.new(black.outputs[0],faint.inputs[2])
    t.links.new(source,mix.inputs[1]); t.links.new(faint.outputs[0],mix.inputs[2])
    t.links.new(mix.outputs[0],out.inputs['Surface'])
    for n in (path,trans,gloss,mx,black,mix): n.label='Suppress repeated studio images'

s.render.resolution_x=2400
s.render.resolution_y=3600
s.render.resolution_percentage=100
s.cycles.samples=128
s.cycles.use_denoising=True
bpy.ops.file.pack_all()
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(dest),relative_remap=False)
print('SCENE_009_SAVED',dest,flush=True)
