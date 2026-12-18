"""Upgrade the loaded 001 scene in place and save as 002. Run via Blender Python."""
import bpy, math, os, hashlib
from pathlib import Path
from mathutils import Vector
import bmesh

ROOT=Path(bpy.data.filepath).resolve().parents[1]
assert Path(bpy.data.filepath).name == "001_base_wine_bottle.blend", "Load the original 001 scene first"
scene=bpy.context.scene
glass=bpy.data.objects["Bottle_Glass"]
def fingerprint(mesh):
    return hashlib.sha256(b"".join(bytes(str(tuple(v.co)),"ascii") for v in mesh.vertices)).hexdigest()
glass_hash=fingerprint(glass.data)

# Rebuild only the liquid above the original inner floor and wall profile.
wine=bpy.data.objects["Bottle_Wine"]
old=wine.data
profile=[]
for v in old.vertices:
    x,y,z=v.co
    if abs(y)<1e-8 and x>=-1e-8:
        if z>.2585:
            r0,z0=profile[-1]
            r=r0+(x-r0)*(.2585-z0)/(z-z0)
            profile.append((r,.2585))
            break
        profile.append((max(0,x),z))
edge=profile[-1][0]
# The edge rises 0.5 mm along the wall. The central surface is horizontal.
profile.extend([(edge,.2590),(edge-.00008,.25896),(edge-.00022,.25882),
    (edge-.00045,.25866),(edge-.00075,.25854),(edge-.0011,.25850),(0,.25850)])
verts=[]; rings=[]; faces=[]; sides=160
for r,z in profile:
    ring=[]
    if r<1e-9:
        ring=[len(verts)]; verts.append((0,0,z))
    else:
        for j in range(sides):
            a=2*math.pi*j/sides
            ring.append(len(verts)); verts.append((r*math.cos(a),r*math.sin(a),z))
    rings.append(ring)
for a,b in zip(rings,rings[1:]):
    if len(a)==len(b)==1: continue
    for j in range(sides):
        n=(j+1)%sides
        if len(a)==1: faces.append((a[0],b[n],b[j]))
        elif len(b)==1: faces.append((a[j],a[n],b[0]))
        else: faces.append((a[j],a[n],b[n],b[j]))
mesh=bpy.data.meshes.new("Wine with meniscus")
mesh.from_pydata(verts,[],faces); mesh.update()
for p in mesh.polygons: p.use_smooth=True
for m in old.materials: mesh.materials.append(m)
wine.data=mesh
if old.users==0: bpy.data.meshes.remove(old)
bm=bmesh.new(); bm.from_mesh(mesh)
volume=bm.calc_volume(signed=True)*1e6
assert all(e.is_manifold for e in bm.edges) and 740<volume<755
bm.free()
scene["Measured wine volume mL"]=round(volume,2)
scene["Air gap to cork mm"]=round((min(v.co.z for v in bpy.data.objects["Bottle_Cork"].data.vertices)-.259)*1000,2)
scene["Wine surface center mm"]=258.5

def node(tree,typ,x,y):
    n=tree.nodes.new(typ); n.location=(x,y); return n
def set_input(n,k,v): n.inputs[k].default_value=v
def ramp(tree,source,lo,hi,x,y,positions=(.18,.82)):
    r=node(tree,"ShaderNodeValToRGB",x,y)
    r.color_ramp.elements[0].position=positions[0]; r.color_ramp.elements[0].color=lo
    r.color_ramp.elements[1].position=positions[1]; r.color_ramp.elements[1].color=hi
    tree.links.new(source,r.inputs[0]); return r.outputs["Color"]
def noise(tree,coord,scale,detail,x,y):
    n=node(tree,"ShaderNodeTexNoise",x,y)
    n.inputs["Scale"].default_value=scale; n.inputs["Detail"].default_value=detail
    tree.links.new(coord,n.inputs["Vector"]); return n.outputs["Fac"]
def bump(tree,height,distance,strength,x,y,normal=None):
    n=node(tree,"ShaderNodeBump",x,y)
    n.inputs["Distance"].default_value=distance; n.inputs["Strength"].default_value=strength
    tree.links.new(height,n.inputs["Height"])
    if normal: tree.links.new(normal,n.inputs["Normal"])
    return n.outputs["Normal"]

paper=bpy.data.materials.new("Paper | ivory cotton fibre")
paper.diffuse_color=(.82,.74,.59,1); paper.use_nodes=True
t=paper.node_tree; t.nodes.clear()
out=node(t,"ShaderNodeOutputMaterial",850,200)
bs=node(t,"ShaderNodeBsdfPrincipled",580,200)
t.links.new(bs.outputs["BSDF"],out.inputs["Surface"])
coord=node(t,"ShaderNodeTexCoord",-1000,200).outputs["Object"]
stretch=node(t,"ShaderNodeVectorMath",-800,300); stretch.operation="MULTIPLY"
t.links.new(coord,stretch.inputs[0]); stretch.inputs[1].default_value=(1,1,.28)
fiber=noise(t,stretch.outputs["Vector"],6100,2,-590,360)
fine=noise(t,coord,18500,2,-590,-30)
col=ramp(t,fiber,(.70,.61,.46,1),(.89,.81,.66,1),-320,550)
t.links.new(col,bs.inputs["Base Color"])
rough=ramp(t,fine,(.60,.60,.60,1),(.83,.83,.83,1),-320,250)
t.links.new(rough,bs.inputs["Roughness"])
normal=bump(t,fiber,.000035,.23,-100,-30)
normal=bump(t,fine,.000012,.18,120,-80,normal)
t.links.new(normal,bs.inputs["Normal"])

# Front label uses independent foil, emboss and ink masks.
label=paper.copy(); label.name="Cavallo | paper, ink and gold foil"
t=label.node_tree
bs=next(n for n in t.nodes if n.type=="BSDF_PRINCIPLED")
out=next(n for n in t.nodes if n.type=="OUTPUT_MATERIAL")
paper_normal=bs.inputs["Normal"].links[0].from_socket
uv=node(t,"ShaderNodeUVMap",-1000,-500); uv.uv_map="LabelUV"
def mask(name,y):
    n=node(t,"ShaderNodeTexImage",-750,y)
    n.image=bpy.data.images.load(str(ROOT/"assets"/"labels"/(name+".png")),check_existing=True)
    n.image.colorspace_settings.name="Non-Color"
    n.image.pack()
    n.extension="CLIP"; n.interpolation="Linear"
    t.links.new(uv.outputs["UV"],n.inputs["Vector"])
    return n.outputs["Color"]
foil=mask("Cavallo_FoilMask",-450)
emboss=mask("Cavallo_EmbossMask",-750)
ink=mask("Cavallo_InkMask",-1050)
raised=bump(t,emboss,.000035,.32,-250,-650,paper_normal)
t.links.new(raised,bs.inputs["Normal"])
gold=node(t,"ShaderNodeBsdfPrincipled",280,-430)
gold.label="Gold foil"
set_input(gold,"Base Color",(.83,.53,.19,1))
set_input(gold,"Metallic",1)
set_input(gold,"Roughness",.27)
gold_coord=node(t,"ShaderNodeTexCoord",-1000,-1400).outputs["Object"]
gold_noise=noise(t,gold_coord,14500,2,-750,-1400)
gold_rough=ramp(t,gold_noise,(.20,.20,.20,1),(.33,.33,.33,1),-450,-1400)
t.links.new(gold_rough,gold.inputs["Roughness"])
gold_n=bump(t,gold_noise,.000008,.16,30,-800,raised)
t.links.new(gold_n,gold.inputs["Normal"])
ink_bs=node(t,"ShaderNodeBsdfPrincipled",280,-1050)
ink_bs.label="Matte dark ink"
set_input(ink_bs,"Base Color",(.035,.023,.016,1))
set_input(ink_bs,"Roughness",.72)
t.links.new(paper_normal,ink_bs.inputs["Normal"])
mix1=node(t,"ShaderNodeMixShader",600,-280)
t.links.new(foil,mix1.inputs[0]); t.links.new(bs.outputs[0],mix1.inputs[1]); t.links.new(gold.outputs[0],mix1.inputs[2])
mix2=node(t,"ShaderNodeMixShader",850,100)
t.links.new(ink,mix2.inputs[0]); t.links.new(mix1.outputs[0],mix2.inputs[1]); t.links.new(ink_bs.outputs[0],mix2.inputs[2])
t.links.new(mix2.outputs[0],out.inputs["Surface"]); out.location=(1080,100)
# Active image supports the solid viewport's texture display.
preview=node(t,"ShaderNodeTexImage",300,650)
preview.label="Artwork preview for solid viewport"
preview.image=bpy.data.images.load(str(ROOT/"assets"/"labels"/"Cavallo_Artwork.png"),check_existing=True)
preview.image.pack()
t.nodes.active=preview
front=bpy.data.objects["Bottle_Label"]; front.data.materials.clear(); front.data.materials.append(label)
back=bpy.data.objects["Bottle_BackLabel"]; back.data.materials.clear(); back.data.materials.append(paper)

def aim(obj,target):
    obj.rotation_euler=(Vector(target)-obj.location).to_track_quat("-Z","Y").to_euler()
rig=bpy.data.collections["Render rig"]
def camera(name,position,target,lens):
    data=bpy.data.cameras.new(name); ob=bpy.data.objects.new(name,data); rig.objects.link(ob)
    ob.location=position; aim(ob,target)
    data.type="PERSP"; data.lens=lens; data.sensor_fit="VERTICAL"; data.sensor_height=32
    ob.hide_set(True)
    return ob
full=bpy.data.objects["Product camera"]
full.location=(0,-.88,.163); aim(full,(0,0,.15))
full.data.type="PERSP"; full.data.lens=84; full.data.sensor_fit="VERTICAL"; full.data.sensor_height=32
close=camera("Label close", (0,-.34,.12),(0,-.03765,.12),87)
side=camera("Foil side close",(.115,-.31,.145),(0,-.03765,.12),80)
def light(name,pos,power,w,h,target):
    data=bpy.data.lights.new(name,"AREA"); data.shape="RECTANGLE"; data.size=w; data.size_y=h; data.energy=power
    ob=bpy.data.objects.new(name,data); rig.objects.link(ob); ob.location=pos; aim(ob,target); ob.hide_set(True)
    return ob
for name,pos,power,w,h in [
    ("Key strip",(-.23,-.32,.27),22,.12,.42),
    ("Fill",(.26,-.20,.20),14,.09,.38),
    ("Rim strip",(.10,.14,.23),35,.07,.40)]:
    ob=bpy.data.objects[name]; ob.location=pos; aim(ob,(0,0,.15))
    ob.data.energy=power; ob.data.size=w; ob.data.size_y=h
light("Foil softbox",(-.035,-.42,.19),1.2,.16,.22,(0,-.037,.12))
scene.camera=full
scene.render.engine="CYCLES"; scene.cycles.device="GPU"; scene.cycles.samples=48
scene.cycles.use_denoising=True
scene.render.resolution_x=1200; scene.render.resolution_y=1500; scene.render.resolution_percentage=100
bg=next(n for n in scene.world.node_tree.nodes if n.type=="BACKGROUND")
bg.inputs["Color"].default_value=(.12,.15,.19,1); bg.inputs["Strength"].default_value=.35
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=="VIEW_3D":
            s=area.spaces.active; s.shading.type="SOLID"; s.shading.color_type="TEXTURE"
            s.overlay.show_overlays=False
            s.region_3d.view_location=(0,0,.15); s.region_3d.view_distance=.43
            s.region_3d.view_rotation=Vector((0,1,-.035)).to_track_quat("-Z","Y")
            s.region_3d.view_perspective="ORTHO"
assert fingerprint(glass.data)==glass_hash
scene["Original glass geometry SHA256"]=glass_hash
versions=bpy.context.preferences.filepaths.save_version
try:
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/"scenes"/"002_premium_wine_bottle.blend"))
finally: bpy.context.preferences.filepaths.save_version=versions
print("Premium saved. Liquid mL",round(volume,2),"air gap mm",scene["Air gap to cork mm"])
