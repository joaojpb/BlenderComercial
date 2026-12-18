"""Rebuild a 302 mm Bordeaux profile from the supplied dimensional drawing."""
import bpy
import math
import sys
from pathlib import Path

args=sys.argv[sys.argv.index("--")+1:]
dest=Path(args[0]).resolve()
assert not dest.exists(), f"Destination exists: {dest}"

def bez(a,b,c,d,n):
    return [tuple((1-t)**3*a[k]+3*(1-t)**2*t*b[k]+3*(1-t)*t*t*c[k]+t**3*d[k]
                  for k in range(2)) for t in (j/n for j in range(n+1))]
def join(*parts):
    return parts[0]+[p for part in parts[1:] for p in part[1:]]
def line(a,b,n=1):
    return [tuple(a[k]+(b[k]-a[k])*j/n for k in range(2)) for j in range(n+1)]
def integral(profile):
    return sum(math.pi*(z1-z0)*(r0*r0+r0*r1+r1*r1)/3
               for (r0,z0),(r1,z1) in zip(profile,profile[1:]))

# All profile coordinates are millimetres. The drawing gives the fill level
# 75.5 mm below the 302 mm top and a 27 mm finish diameter.
outer=join(
    bez((0,16),(12,16),(23,0),(32,0),32),
    bez((32,0),(35,0),(37.4,3),(37.4,12),24),
    line((37.4,12),(37.4,181),32),
    bez((37.4,181),(37.4,189),(37.7,194),(37.7,196),20),
    bez((37.7,196),(37.7,210),(13,216),(13,226.5),64),
    line((13,226.5),(13,287.65),24),
    bez((13,287.65),(13,289),(13.5,289),(13.5,291),16),
    line((13.5,291),(13.5,299.8),8),
    bez((13.5,299.8),(13.5,301.4),(13.2,302),(12.6,302),12))

def inner(thickness):
    r=37.4-thickness
    h=37.7-thickness
    return join(
        bez((0,22),(12,22),(21,7.5),(30,7.5),32),
        bez((30,7.5),(34,7.5),(r,10),(r,14),20),
        line((r,14),(r,181),32),
        bez((r,181),(r,189),(h,194),(h,196),20),
        bez((h,196),(h,208),(10,217),(10,226.95),64))

def wet_profile(thickness):
    src=inner(thickness)
    wet=[]
    for i,(r,z) in enumerate(src):
        a=src[max(0,i-1)]; b=src[min(len(src)-1,i+1)]
        dr,dz=b[0]-a[0],b[1]-a[1]
        d=math.hypot(dr,dz)
        wet.append((max(0,r+.008*dz/d),z-.008*dr/d))
    wet[0]=(0,wet[0][1])
    r,z=wet[-1]
    top=[(r*(1-j/48),226.5+.45*math.exp(-(r*j/48)/.65))
         for j in range(1,49)]
    top[-1]=(0,226.5)
    return wet+top

lo,hi=2.,3.5
assert integral(wet_profile(lo))>750000>integral(wet_profile(hi))
for _ in range(48):
    mid=(lo+hi)/2
    if integral(wet_profile(mid))>750000: lo=mid
    else: hi=mid
thickness=(lo+hi)/2
inside=inner(thickness)
upper=join(line((10,226.95),(10,299.5),24),
           bez((10,299.5),(10,301),(10.2,302),(10.7,302),12))
rim=line(outer[-1],upper[-1],8)
glass_profile=join(outer,rim,list(reversed(upper)),list(reversed(inside)))

def lathe(name,profile,mat,sides=256):
    verts=[]; rings=[]; faces=[]
    for i,(r,z) in enumerate(profile):
        if i==len(profile)-1 and (r,z)==profile[0] and r>0:
            rings.append(rings[0])
        elif r<1e-8:
            rings.append([len(verts)]); verts.append((0,0,z*.001))
        else:
            ring=[]
            for j in range(sides):
                a=math.tau*j/sides
                ring.append(len(verts))
                verts.append((r*.001*math.cos(a),r*.001*math.sin(a),z*.001))
            rings.append(ring)
    for a,b in zip(rings,rings[1:]):
        if len(a)==len(b)==1: continue
        for j in range(sides):
            k=(j+1)%sides
            if len(a)==1: f=(a[0],b[k],b[j])
            elif len(b)==1: f=(a[j],a[k],b[0])
            else: f=(a[j],a[k],b[k],b[j])
            faces.append(f)
    me=bpy.data.meshes.new(name)
    me.from_pydata(verts,[],faces); me.update()
    me.materials.append(mat)
    for p in me.polygons: p.use_smooth=True
    return me

def replace(name,profile):
    ob=bpy.data.objects[name]
    mat=ob.data.materials[0]
    ob.data=lathe(name+" | 302 mm",profile,mat)
    return ob

glass=replace("Bottle_Glass",glass_profile)
wine=replace("Bottle_Wine",wet_profile(thickness))
# Recalibrate the internal glass/wine interface and wine surface shader.
for ob,old,new in [(glass,.25946,.22696),(wine,.2589,.2264)]:
    tree=ob.data.materials[0].node_tree
    count=0
    for n in tree.nodes:
        if n.type=="MATH":
            for socket in n.inputs:
                if socket.type=="VALUE" and not socket.is_linked and abs(socket.default_value-old)<1e-5:
                    socket.default_value=new; count+=1
    assert count, f"Missing interface threshold on {ob.name}"

cork=join(line((0,278),(9.85,278)),
          bez((9.85,278),(9.95,278),(9.95,279),(9.95,280),8),
          line((9.95,280),(9.95,299),8),
          bez((9.95,299),(9.95,299.7),(9.7,300),(9.2,300),8),
          line((9.2,300),(0,300)))
replace("Bottle_Cork",cork)
def radius_at(z):
    for (r0,z0),(r1,z1) in zip(outer,outer[1:]):
        if z0<=z<=z1 and z1>z0:
            return r0+(r1-r0)*(z-z0)/(z1-z0)
    return 13
capout=[(radius_at(z)+.22,z) for z in (258+j*44/180 for j in range(181))]
cap=join(capout,
         bez(capout[-1],(9,302.45),(3,302.45),(0,302.45),16),
         bez((0,302.45),(3,302.32),(9,302.32),(capout[-1][0]-.13,302),16),
         [(r-.13,z) for r,z in reversed(capout)],
         [((capout[0][0]-.13),258),capout[0]])
replace("Bottle_Capsule",cap)
# Keep the supplied label UVs, artwork and material intact.
for name in ("Bottle_Label","Bottle_BackLabel"):
    ob=bpy.data.objects[name]
    ob.data=ob.data.copy()
    for v in ob.data.vertices:
        v.co.x*=37.4/37.5
        v.co.y*=37.4/37.5
    ob.data.update()

scene=bpy.context.scene
scene["Bottle profile reference"]="User drawing: 302 mm, body 74.8 mm, max 75.4 mm, finish 27 mm"
scene["Wine nominal fill level mm"]=226.5
scene["Glass body wall mm"]=thickness
scene["Wine calculated volume mL"]=integral(wet_profile(thickness))/1000
scene.render.filepath="//../renders/007_bottle_profile.png"
bpy.ops.file.pack_all()
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(dest),relative_remap=False)
print("PROFILE_007_SAVED",dest,"wall_mm",thickness,flush=True)
