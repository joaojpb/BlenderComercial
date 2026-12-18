"""Rebuild the optical assembly and studio from the 004 reference scene."""
import bpy, math
from pathlib import Path
from mathutils import Vector

assert Path(bpy.data.filepath).name == "004_reference_studio.blend"
root = Path(bpy.data.filepath).resolve().parents[1]
scene = bpy.context.scene
for name in ("STUDIO | Professional", "STUDIO | White reference"):
    coll = bpy.data.collections[name]
    coll.hide_render = True
    coll.hide_viewport = True
rig = bpy.data.collections.new("STUDIO | Photographic")
scene.collection.children.link(rig)

def node(t, typ, xy):
    n = t.nodes.new(typ)
    n.location = xy
    return n

def material(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.node_tree.nodes.clear()
    return m, m.node_tree

def mapped_noise(t, coord, scale, lo, hi, xy):
    n = node(t,"ShaderNodeTexNoise",xy)
    n.inputs["Scale"].default_value = scale
    n.inputs["Detail"].default_value = 2
    t.links.new(coord,n.inputs["Vector"])
    r = node(t,"ShaderNodeMapRange",(xy[0]+180,xy[1]))
    r.inputs["To Min"].default_value = lo
    r.inputs["To Max"].default_value = hi
    t.links.new(n.outputs["Fac"],r.inputs["Value"])
    return n.outputs["Fac"],r.outputs["Result"]

def optical_glass(name, ior):
    m,t = material(name)
    uv = node(t,"ShaderNodeTexCoord",(-1000,100))
    slow,_ = mapped_noise(t,uv.outputs["Object"],135,0,1,(-800,300))
    micro,rough = mapped_noise(t,uv.outputs["Object"],4200,.008,.020,(-800,-80))
    b1 = node(t,"ShaderNodeBump",(-320,300))
    b1.inputs["Distance"].default_value = .000018
    b1.inputs["Strength"].default_value = .12
    t.links.new(slow,b1.inputs["Height"])
    b2 = node(t,"ShaderNodeBump",(-100,200))
    b2.inputs["Distance"].default_value = .000002
    b2.inputs["Strength"].default_value = .10
    t.links.new(micro,b2.inputs["Height"])
    t.links.new(b1.outputs["Normal"],b2.inputs["Normal"])
    p = node(t,"ShaderNodeBsdfGlass",(130,200))
    p.inputs["Color"].default_value = (1,1,1,1)
    p.inputs["IOR"].default_value = ior
    t.links.new(rough,p.inputs["Roughness"])
    t.links.new(b2.outputs["Normal"],p.inputs["Normal"])
    v = node(t,"ShaderNodeVolumeAbsorption",(130,-120))
    v.inputs["Color"].default_value = (.40,.70,.35,1)
    v.inputs["Density"].default_value = 7
    out = node(t,"ShaderNodeOutputMaterial",(390,180))
    t.links.new(p.outputs[0],out.inputs["Surface"])
    t.links.new(v.outputs[0],out.inputs["Volume"])
    return m

glass_air = optical_glass("Optics | glass to air 1.500",1.50)
# On the inward-facing wall, front medium is wine, back medium is glass.
glass_wine = optical_glass("Optics | glass to wine 1.115",1.50/1.345)

def wine_material(name, top):
    m,t = material(name)
    if top:
        p = node(t,"ShaderNodeBsdfGlass",(-180,150))
        p.inputs["Color"].default_value = (1,1,1,1)
        p.inputs["IOR"].default_value = 1.345
        p.inputs["Roughness"].default_value = .006
    else:
        p = node(t,"ShaderNodeBsdfTransparent",(-180,150))
    v = node(t,"ShaderNodeVolumeAbsorption",(-180,-120))
    v.inputs["Color"].default_value = (.65,.03,.07,1)
    v.inputs["Density"].default_value = 85
    out = node(t,"ShaderNodeOutputMaterial",(100,120))
    t.links.new(p.outputs[0],out.inputs["Surface"])
    t.links.new(v.outputs[0],out.inputs["Volume"])
    return m
wine_boundary = wine_material("Optics | wine absorption boundary",False)
wine_top = wine_material("Optics | wine to air meniscus",True)

# Profiles are cubic Bezier curves in millimetres. Every join has a shared tangent.
def bez(a,b,c,d,n):
    return [tuple((1-u)**3*a[k]+3*(1-u)**2*u*b[k]+3*(1-u)*u*u*c[k]+u**3*d[k]
                  for k in range(2)) for u in (j/n for j in range(n+1))]
def join(*parts):
    return parts[0] + [p for part in parts[1:] for p in part[1:]]
def line(a,b,n=1):
    return [tuple(a[k]+(b[k]-a[k])*j/n for k in range(2)) for j in range(n+1)]
def outer(s):
    return join(
        bez((0,16),(12,16),(22,0),(32,0),32),
        bez((32,0),(34.5,0),(36.7,1.5),(37.25,5),16),
        bez((37.25,5),(37.48,6.5),(37.5,9),(37.5,13),12),
        line((37.5,13),(37.5,s),24),
        bez((37.5,s),(37.5,s+20),(12.2,s+40),(12.2,s+60),56),
        line((12.2,s+60),(12.2,282),12),
        bez((12.2,282),(12.2,285),(13.8,285),(13.8,289),16),
        line((13.8,289),(13.8,296),6),
        bez((13.8,296),(13.8,298.5),(13.6,300),(12.8,300),12))
def inner_low(s):
    return join(
        bez((0,22),(12,22),(21,7.5),(30,7.5),32),
        bez((30,7.5),(33,7.5),(34.5,10),(34.5,14),16),
        line((34.5,14),(34.5,s),24),
        bez((34.5,s),(34.5,s+20),(9.5,s+40),(9.5,s+60),56),
        line((9.5,s+60),(9.5,259.45),10))
def vol(p):
    return sum(math.pi*(z1-z0)*(r0*r0+r0*r1+r1*r1)/3
               for (r0,z0),(r1,z1) in zip(p,p[1:]))
lo,hi = 165.,198.
for _ in range(45):
    s = (lo+hi)/2
    if vol(inner_low(s)) < 750000: lo = s
    else: hi = s
s = (lo+hi)/2
assert s+60 < 259.45 and abs(vol(inner_low(s))-750000)<1
op = outer(s)
il = inner_low(s)
iu = join(line((9.5,259.45),(9.5,297),12),
          bez((9.5,297),(9.5,299),(9.8,300),(10.5,300),12))
rim = bez((12.8,300),(12.1,300),(11.2,300),(10.5,300),8)
glass_profile = join(op,rim,list(reversed(iu)),list(reversed(il)))
split = len(op)-1+len(rim)-1+len(iu)-1

def lathe_mesh(name, profile, sides=256, boundary=None, wave=None):
    verts, rings, faces, indices = [],[],[],[]
    for i,(r,z) in enumerate(profile):
        if i == len(profile)-1 and (r,z)==profile[0] and r>0:
            rings.append(rings[0])
        elif r < 1e-8:
            rings.append([len(verts)])
            verts.append((0,0,z*.001))
        else:
            ring=[]
            for j in range(sides):
                a=2*math.pi*j/sides
                rr = r+(wave(z,a) if wave else 0)
                ring.append(len(verts))
                verts.append((rr*.001*math.cos(a),rr*.001*math.sin(a),z*.001))
            rings.append(ring)
    for i,(a,b) in enumerate(zip(rings,rings[1:])):
        if len(a)==len(b)==1: continue
        for j in range(sides):
            k=(j+1)%sides
            if len(a)==1: f=(a[0],b[k],b[j])
            elif len(b)==1: f=(a[j],a[k],b[0])
            else: f=(a[j],a[k],b[k],b[j])
            faces.append(f)
            indices.append(boundary(i) if boundary else 0)
    me=bpy.data.meshes.new(name)
    me.from_pydata(verts,[],faces)
    me.update()
    for p,mi in zip(me.polygons,indices):
        p.use_smooth=True
        p.material_index=mi
    return me

def replace(name, mesh, mats):
    ob=bpy.data.objects[name]
    old=ob.data
    ob.data=mesh
    for m in mats: mesh.materials.append(m)
    if old.users==0: bpy.data.meshes.remove(old)
    return ob
replace("Bottle_Glass",lathe_mesh("Glass | rebuilt profile",glass_profile,
        boundary=lambda i: int(i>=split)),[glass_air,glass_wine])

# Expand the closed absorption volume 8 micrometres into the glass.
# Its side boundary is transparent, so only the glass wall refracts there.
wet=[]
for i,(r,z) in enumerate(il):
    a=il[max(0,i-1)]; b=il[min(len(il)-1,i+1)]
    dr,dz=b[0]-a[0],b[1]-a[1]
    length=math.hypot(dr,dz)
    wet.append((max(0,r+.008*dz/length),z-.008*dr/length))
wet[0]=(0,wet[0][1])
wall_r,wall_z=wet[-1]
top=[(wall_r*(1-j/48),259+.45*math.exp(-(wall_r*j/48)/.65))
     for j in range(1,49)]
top[-1]=(0,259)
wet_profile=wet+top
replace("Bottle_Wine",lathe_mesh("Wine | closed absorption volume",wet_profile,
        boundary=lambda i: int(i>=len(wet)-1)),[wine_boundary,wine_top])

# Thin formed aluminium sleeve follows the actual neck profile.
def radius_at(z):
    for (r0,z0),(r1,z1) in zip(op,op[1:]):
        if z0<=z<=z1 and z1>z0:
            return r0+(r1-r0)*(z-z0)/(z1-z0)
    return 12.8
def bead(z):
    return .035*math.exp(-((z-285.7)/.55)**2)+.025*math.exp(-((z-288.0)/.5)**2)
cz=[270+j*30/200 for j in range(201)]
cap_outer=[(radius_at(z)+.25+bead(z),z) for z in cz]
cap_top=bez(cap_outer[-1],(9,300.55),(3,300.55),(0,300.55),16)
cap_inner_top=bez((0,300.42),(3,300.42),(9,300.42),
                  (cap_outer[-1][0]-.13,300),16)
cap_inner=[(r-.13,z) for r,z in reversed(cap_outer)]
cap_profile=cap_outer+cap_top[1:]+cap_inner_top+cap_inner[1:]+[cap_outer[0]]
def cap_wave(z,a):
    return .009*math.sin(5*a+z*.15)+.004*math.sin(13*a-z*.28)
cap,t=material("Capsule | satin formed burgundy aluminium")
uv=node(t,"ShaderNodeTexCoord",(-800,0))
grain,rough=mapped_noise(t,uv.outputs["Object"],7800,.25,.38,(-600,0))
p=node(t,"ShaderNodeBsdfPrincipled",(0,160))
p.inputs["Base Color"].default_value=(.095,.013,.026,1)
p.inputs["Metallic"].default_value=.82
t.links.new(rough,p.inputs["Roughness"])
b=node(t,"ShaderNodeBump",(-160,-80))
b.inputs["Distance"].default_value=.000003
b.inputs["Strength"].default_value=.14
t.links.new(grain,b.inputs["Height"]); t.links.new(b.outputs[0],p.inputs["Normal"])
out=node(t,"ShaderNodeOutputMaterial",(240,160)); t.links.new(p.outputs[0],out.inputs["Surface"])
replace("Bottle_Capsule",lathe_mesh("Capsule | formed shell",cap_profile,wave=cap_wave),[cap])

# Camera and physical seamless.
def aim(ob,point):
    ob.rotation_euler=(Vector(point)-ob.location).to_track_quat("-Z","Y").to_euler()
def camera(name,pos,target,lens):
    d=bpy.data.cameras.new(name); ob=bpy.data.objects.new(name,d); rig.objects.link(ob)
    ob.location=pos; aim(ob,target)
    d.lens=lens; d.sensor_fit="VERTICAL"; d.sensor_height=32; d.clip_start=.005
    d.dof.use_dof=False
    return ob
front=camera("CAM_Photo_Front",(0,-1.15,.153),(0,0,.15),105)
quarter=camera("CAM_Photo_ThreeQuarter",(.56,-1.00,.17),(0,0,.15),105)
macro=camera("CAM_Photo_Macro",(.035,-.405,.128),(0,-.03765,.12),110)

floor,t=material("Studio | warm neutral seamless")
p=node(t,"ShaderNodeBsdfPrincipled",(0,0))
p.inputs["Base Color"].default_value=(.79,.79,.77,1)
p.inputs["Roughness"].default_value=.43
out=node(t,"ShaderNodeOutputMaterial",(220,0)); t.links.new(p.outputs[0],out.inputs["Surface"])
profile=[(-2,-.00004),(.65,-.00004)]
for j in range(1,65):
    a=math.pi*.5*j/64
    profile.append((.65+.45*math.sin(a),.44996-.45*math.cos(a)))
profile.append((1.10,2))
verts=[(x,y,z) for y,z in profile for x in (-2,2)]
faces=[(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(profile)-1)]
me=bpy.data.meshes.new("Seamless"); me.from_pydata(verts,[],faces); me.update()
ob=bpy.data.objects.new("Seamless | contact surface",me); rig.objects.link(ob); me.materials.append(floor)
for f in me.polygons: f.use_smooth=True

def area(name,pos,target,power,w,h,color=(1,1,1)):
    d=bpy.data.lights.new(name,"AREA"); d.shape="RECTANGLE"; d.size=w; d.size_y=h
    d.energy=power; d.color=color
    ob=bpy.data.objects.new(name,d); rig.objects.link(ob); ob.location=pos; aim(ob,target)
    ob.visible_glossy=False
    d.specular_factor=0
    return ob

def diffusion(name,pos,target,w,h,power,color):
    m,t=material(name+" | diffusion")
    uv=node(t,"ShaderNodeTexCoord",(-1000,0))
    sep=node(t,"ShaderNodeSeparateXYZ",(-820,0)); t.links.new(uv.outputs["Generated"],sep.inputs[0])
    def calc(op,a,b,xy):
        n=node(t,"ShaderNodeMath",xy); n.operation=op
        for i,v in enumerate((a,b)):
            if isinstance(v,(int,float)): n.inputs[i].default_value=v
            else: t.links.new(v,n.inputs[i])
        return n.outputs[0]
    def feather(axis,width,y):
        inv=calc("SUBTRACT",1,axis,(-650,y))
        edge=calc("MINIMUM",axis,inv,(-470,y))
        n=node(t,"ShaderNodeMapRange",(-280,y)); n.interpolation_type="SMOOTHERSTEP"
        n.inputs["From Max"].default_value=width; t.links.new(edge,n.inputs["Value"])
        return n.outputs["Result"]
    x=feather(sep.outputs["X"],.45,250)
    y=feather(sep.outputs["Y"],.18,-100)
    f=calc("MULTIPLY",x,y,(-70,220))
    gradient=calc("MULTIPLY_ADD",sep.outputs["Y"],.35,(-260,-360))
    # The third input defaults to .5, giving a gentle vertical falloff.
    f=calc("MULTIPLY",f,gradient,(100,220))
    tr=node(t,"ShaderNodeBsdfTransparent",(100,0))
    em=node(t,"ShaderNodeEmission",(100,-160))
    em.inputs["Color"].default_value=(*color,1); em.inputs["Strength"].default_value=power
    mix=node(t,"ShaderNodeMixShader",(320,120)); t.links.new(f,mix.inputs[0])
    t.links.new(tr.outputs[0],mix.inputs[1]); t.links.new(em.outputs[0],mix.inputs[2])
    out=node(t,"ShaderNodeOutputMaterial",(520,120)); t.links.new(mix.outputs[0],out.inputs["Surface"])
    me=bpy.data.meshes.new(name)
    me.from_pydata([(-w/2,-h/2,0),(w/2,-h/2,0),(w/2,h/2,0),(-w/2,h/2,0)],[],[(0,1,2,3)])
    me.update(); me.materials.append(m)
    ob=bpy.data.objects.new(name,me); rig.objects.link(ob); ob.location=pos; aim(ob,target)
    ob.visible_camera=False; ob.visible_shadow=False
    return ob
diffusion("Key | broad lateral",(.27,-.12,.19),(0,0,.15),.32,.72,1.7,(.94,.97,1))
diffusion("Rim | narrow strip",(-.23,.07,.17),(0,0,.15),.075,.66,1.25,(1,.94,.86))
area("Key | diffuse",(.36,-.17,.30),(0,0,.15),2.4,.22,.48)
area("Back | ruby",(.015,.24,.17),(0,0,.15),2.0,.035,.36,(1,.88,.80))
area("Top | capsule",(0,-.04,.53),(0,0,.26),.8,.17,.17)
area("Background | wash",(0,.42,.65),(0,1.1,.45),5,.55,.4)
rec=bpy.data.collections.new("LINK | print and capsule")
for n in ("Bottle_Label","Bottle_Capsule"): rec.objects.link(bpy.data.objects[n])
for ob in [area("Print | frontal fill",(0,-.48,.24),(0,-.035,.12),.9,.30,.27),
           area("Foil | oblique accent",(-.12,-.32,.17),(0,-.038,.12),.25,.10,.22,(1,.93,.81))]:
    ob.light_linking.receiver_collection=rec
    ob.visible_glossy=True
    ob.data.specular_factor=1

world=bpy.data.worlds.new("World | neutral studio"); scene.world=world; world.use_nodes=True
bg=next(n for n in world.node_tree.nodes if n.type=="BACKGROUND")
bg.inputs["Color"].default_value=(.55,.60,.68,1); bg.inputs["Strength"].default_value=.18
scene.camera=front
scene.render.engine="CYCLES"; scene.cycles.device="GPU"
scene.cycles.samples=192; scene.cycles.use_denoising=True
scene.cycles.max_bounces=20; scene.cycles.transmission_bounces=16
scene.cycles.transparent_max_bounces=24; scene.cycles.volume_bounces=2
scene.cycles.use_adaptive_sampling=True; scene.cycles.adaptive_threshold=.008
scene.render.resolution_x=2400; scene.render.resolution_y=3600; scene.render.resolution_percentage=100
scene.render.image_settings.file_format="PNG"; scene.render.image_settings.color_mode="RGB"
scene.view_settings.view_transform="AgX"
try: scene.view_settings.look="AgX - Medium High Contrast"
except TypeError: pass
scene.view_settings.exposure=0
scene["Optical interface"]="Glass/wine IOR ratio at inner wall; transparent overlapping absorption boundary."
scene["Wine fill nominal mL"]=750
scene["Shoulder start mm"]=s
v=bpy.context.preferences.filepaths.save_version
try:
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(root/"scenes"/"004_photorealistic_bottle.blend"))
finally: bpy.context.preferences.filepaths.save_version=v
print("Saved photorealistic assembly. Shoulder",s,"mm, volume",vol(wet_profile)/1000,"mL")
