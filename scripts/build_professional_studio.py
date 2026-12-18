"""Build the permanent studio and reusable bottle asset from the loaded 002 scene."""
import bpy, math
from pathlib import Path
from mathutils import Vector

assert Path(bpy.data.filepath).name=="002_premium_wine_bottle.blend"
root=Path(bpy.data.filepath).resolve().parents[1]
scene=bpy.context.scene
product=bpy.data.collections["Bottle"]; product.name="ASSET | Bordeaux 750"
for obj in list(bpy.data.collections["Render rig"].objects):
    bpy.data.objects.remove(obj,do_unlink=True)
bpy.data.collections.remove(bpy.data.collections["Render rig"])
def collection(name,parent):
    c=bpy.data.collections.new(name); parent.children.link(c); return c
studio=collection("STUDIO | Professional",scene.collection)
lights=collection("Lights",studio); modifiers=collection("Diffusion and flags",studio)
cameras=collection("Cameras",studio); stage=collection("Cyclorama",studio)
def aim(ob,point):
    ob.rotation_euler=(Vector(point)-ob.location).to_track_quat("-Z","Y").to_euler()
def mesh_object(name,verts,faces,coll,mat):
    me=bpy.data.meshes.new(name); me.from_pydata(verts,[],faces); me.update()
    ob=bpy.data.objects.new(name,me); coll.objects.link(ob); me.materials.append(mat)
    return ob
def mat_nodes(name):
    m=bpy.data.materials.new(name); m.use_nodes=True; m.node_tree.nodes.clear()
    return m,m.node_tree
def node(t,typ,x,y):
    n=t.nodes.new(typ); n.location=(x,y); return n
def simple(name,color,rough):
    m,t=mat_nodes(name)
    b=node(t,"ShaderNodeBsdfPrincipled",0,0); b.inputs["Base Color"].default_value=(*color,1)
    b.inputs["Roughness"].default_value=rough
    o=node(t,"ShaderNodeOutputMaterial",250,0); t.links.new(b.outputs[0],o.inputs["Surface"])
    m.diffuse_color=(*color,1)
    return m

# Physical dielectric volumes share editable shader groups.
def dielectric(name,ior,density,absorb,tint,rough):
    g=bpy.data.node_groups.new(name+" | optics","ShaderNodeTree")
    for label,typ in [("IOR","NodeSocketFloat"),("Density","NodeSocketFloat"),
                      ("Absorption","NodeSocketColor"),("Tint","NodeSocketColor"),
                      ("Roughness","NodeSocketFloat")]:
        g.interface.new_socket(name=label,in_out="INPUT",socket_type=typ)
    g.interface.new_socket(name="Surface",in_out="OUTPUT",socket_type="NodeSocketShader")
    g.interface.new_socket(name="Volume",in_out="OUTPUT",socket_type="NodeSocketShader")
    i=node(g,"NodeGroupInput",-500,0)
    p=node(g,"ShaderNodeBsdfPrincipled",-100,180)
    p.inputs["Transmission Weight"].default_value=1
    for a,b in [("IOR","IOR"),("Tint","Base Color"),("Roughness","Roughness")]:
        g.links.new(i.outputs[a],p.inputs[b])
    v=node(g,"ShaderNodeVolumeAbsorption",-100,-200)
    g.links.new(i.outputs["Density"],v.inputs["Density"])
    g.links.new(i.outputs["Absorption"],v.inputs["Color"])
    o=node(g,"NodeGroupOutput",220,0)
    g.links.new(p.outputs[0],o.inputs["Surface"]); g.links.new(v.outputs[0],o.inputs["Volume"])
    m,t=mat_nodes(name)
    n=node(t,"ShaderNodeGroup",0,0); n.node_tree=g
    n.inputs["IOR"].default_value=ior; n.inputs["Density"].default_value=density
    n.inputs["Absorption"].default_value=(*absorb,1); n.inputs["Tint"].default_value=(*tint,1)
    n.inputs["Roughness"].default_value=rough
    o=node(t,"ShaderNodeOutputMaterial",260,0)
    t.links.new(n.outputs["Surface"],o.inputs["Surface"]); t.links.new(n.outputs["Volume"],o.inputs["Volume"])
    return m
glass=dielectric("Glass | Bordeaux optical",1.50,42,(.20,.53,.13),(.97,.99,.96),.035)
wine=dielectric("Wine | Burgundy optical",1.345,30,(.56,.025,.075),(.99,.97,.97),.025)
for name,mat in [("Bottle_Glass",glass),("Bottle_Wine",wine)]:
    ob=bpy.data.objects[name]; ob.data.materials.clear(); ob.data.materials.append(mat)

# The controller origin is the contact point of the bottle.
ctrl=bpy.data.objects.new("Bordeaux | Product controller",None); product.objects.link(ctrl)
ctrl.empty_display_type="CIRCLE"; ctrl.empty_display_size=.05
for ob in list(product.objects):
    if ob==ctrl: continue
    world=ob.matrix_world.copy(); ob.parent=ctrl; ob.matrix_world=world
ctrl.asset_mark()
ctrl.asset_data.description="Bordeaux 750 ml with CAVALLO label, optical glass and wine."
ctrl.asset_data.tags.new("Wine"); ctrl.asset_data.tags.new("Product")
product.asset_mark()
product.asset_data.description="Complete reusable Bordeaux 750 ml bottle with linked components."
product.asset_data.tags.new("Wine")

# Satin seamless sweep: a continuous floor and curved backdrop.
floor,t=mat_nodes("Studio | charcoal satin")
p=node(t,"ShaderNodeBsdfPrincipled",200,0)
p.inputs["Base Color"].default_value=(.032,.041,.050,1)
p.inputs["Roughness"].default_value=.28; p.inputs["Metallic"].default_value=.12
tex=node(t,"ShaderNodeTexNoise",-400,-150); tex.inputs["Scale"].default_value=850
b=node(t,"ShaderNodeBump",-100,-150); b.inputs["Distance"].default_value=.000008
b.inputs["Strength"].default_value=.10
t.links.new(tex.outputs["Fac"],b.inputs["Height"]); t.links.new(b.outputs[0],p.inputs["Normal"])
out=node(t,"ShaderNodeOutputMaterial",450,0); t.links.new(p.outputs[0],out.inputs["Surface"])
profile=[(-2,-.00006),(.65,-.00006)]
for j in range(1,49):
    a=math.pi*.5*j/48
    profile.append((.65+.4*math.sin(a),.39994-.4*math.cos(a)))
profile.append((1.05,2))
verts=[(x,y,z) for y,z in profile for x in (-2,2)]
faces=[(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(profile)-1)]
sweep=mesh_object("Seamless | satin sweep",verts,faces,stage,floor)
for p in sweep.data.polygons: p.use_smooth=True

def area(name,pos,target,power,width,height,color=(1,1,1)):
    data=bpy.data.lights.new(name,"AREA"); data.shape="RECTANGLE"
    data.size=width; data.size_y=height; data.energy=power; data.color=color
    ob=bpy.data.objects.new(name,data); lights.objects.link(ob); ob.location=pos; aim(ob,target)
    return ob

# Edge feathering in the diffusion fabric produces gradual reflections.
diff,t=mat_nodes("Studio | feathered diffusion fabric")
uv=node(t,"ShaderNodeTexCoord",-900,0)
sep=node(t,"ShaderNodeSeparateXYZ",-720,0); t.links.new(uv.outputs["Generated"],sep.inputs[0])
def mathnode(op,a,b,x,y):
    n=node(t,"ShaderNodeMath",x,y); n.operation=op
    if isinstance(a,(float,int)): n.inputs[0].default_value=a
    else: t.links.new(a,n.inputs[0])
    if isinstance(b,(float,int)): n.inputs[1].default_value=b
    else: t.links.new(b,n.inputs[1])
    return n.outputs[0]
def feather(axis,threshold,y):
    inv=mathnode("SUBTRACT",1,axis,-540,y)
    edge=mathnode("MINIMUM",axis,inv,-360,y)
    n=node(t,"ShaderNodeMapRange",-160,y); n.interpolation_type="SMOOTHERSTEP"; n.clamp=True
    n.inputs["From Min"].default_value=0; n.inputs["From Max"].default_value=threshold
    t.links.new(edge,n.inputs["Value"]); return n.outputs["Result"]
fx=feather(sep.outputs["X"],.22,250); fy=feather(sep.outputs["Y"],.045,-100)
fac=mathnode("MULTIPLY",fx,fy,40,150)
fac=mathnode("MULTIPLY",fac,.68,220,150)
tr=node(t,"ShaderNodeBsdfTransparent",220,-40)
tl=node(t,"ShaderNodeBsdfTranslucent",220,-200); tl.inputs["Color"].default_value=(.85,.85,.85,1)
mix=node(t,"ShaderNodeMixShader",460,0)
t.links.new(fac,mix.inputs[0]); t.links.new(tr.outputs[0],mix.inputs[1]); t.links.new(tl.outputs[0],mix.inputs[2])
out=node(t,"ShaderNodeOutputMaterial",680,0); t.links.new(mix.outputs[0],out.inputs["Surface"])
def card(name,pos,target,width,height,mat):
    w=width/2; h=height/2
    ob=mesh_object(name,[(-w,-h,0),(w,-h,0),(w,h,0),(-w,h,0)],[(0,1,2,3)],modifiers,mat)
    ob.location=pos; aim(ob,target); ob.visible_camera=False
    return ob
for sign,name,power in [(-1,"Left",4.5),(1,"Right",3.5)]:
    pos=Vector((sign*.20,-.045,.15)); target=Vector((0,0,.15))
    direction=(pos-target).normalized()
    card(name+" | diffusion",pos,target,.13,.66,diff)
    lamp=area(name+" | strip source",pos+direction*.09,target,power,.10,.70)
    lamp.visible_glossy=False
    lamp.data.specular_factor=0
# Backlight is narrow and controlled to reveal the liquid in the neck.
area("Backlight | wine",(0,.25,.19),(0,0,.17),1.8,.045,.36,(1,.83,.70))
area("Top | capsule",(0,-.01,.58),(0,0,.22),1.1,.19,.19)
area("Front | label fill",(0,-.46,.34),(0,-.035,.13),.9,.28,.25)
area("Gold | accent",(-.11,-.32,.17),(0,-.038,.13),.22,.10,.22,(1,.93,.81))
area("Backdrop | wash",(0,.38,.60),(0,1.04,.37),2.0,.48,.34,(.70,.80,1))
white=simple("Studio | white bounce",(.75,.75,.75),.85)
black=simple("Studio | black flag",(.008,.008,.008),.9)
for sign in (-1,1):
    card("White bounce "+str(sign),(sign*.40,.05,.17),(0,0,.15),.17,.46,white)
    card("Black flag "+str(sign),(sign*.30,.18,.16),(0,0,.15),.11,.48,black)

def camera(name,pos,target,lens,focus,fstop):
    data=bpy.data.cameras.new(name); ob=bpy.data.objects.new(name,data); cameras.objects.link(ob)
    ob.location=pos; aim(ob,target)
    data.type="PERSP"; data.lens=lens; data.sensor_fit="VERTICAL"; data.sensor_height=32
    data.clip_start=.01; data.clip_end=30
    data.dof.use_dof=True; data.dof.focus_distance=focus; data.dof.aperture_fstop=fstop
    data.dof.aperture_blades=9
    return ob
hero=camera("CAM_Hero_Product",(0,-1.05,.162),(0,0,.15),95,1.05,32)
macro=camera("CAM_Macro_Label",(.035,-.40,.128),(0,-.03765,.12),110,.364,96)
scene.camera=hero
scene.render.engine="CYCLES"; scene.cycles.device="GPU"
scene.cycles.samples=192; scene.cycles.use_adaptive_sampling=True
scene.cycles.adaptive_threshold=.008; scene.cycles.adaptive_min_samples=32
scene.cycles.max_bounces=16; scene.cycles.transmission_bounces=12
scene.cycles.glossy_bounces=8; scene.cycles.transparent_max_bounces=16
scene.cycles.use_denoising=True; scene.cycles.denoiser="OPENIMAGEDENOISE"
scene.cycles.denoising_input_passes="RGB_ALBEDO_NORMAL"
scene.cycles.sample_clamp_indirect=3
scene.render.resolution_x=2400; scene.render.resolution_y=3000; scene.render.resolution_percentage=100
scene.render.image_settings.file_format="PNG"; scene.render.image_settings.color_mode="RGB"
scene.view_settings.view_transform="AgX"
try: scene.view_settings.look="AgX - Medium High Contrast"
except TypeError: pass
scene.view_settings.exposure=0
bg=next(n for n in scene.world.node_tree.nodes if n.type=="BACKGROUND")
bg.inputs["Color"].default_value=(.12,.15,.19,1); bg.inputs["Strength"].default_value=.12
# OptiX selection is stored in user preferences; verify the available device.
cp=bpy.context.preferences.addons["cycles"].preferences
cp.compute_device_type="OPTIX"; cp.get_devices()
for d in cp.devices: d.use=d.type=="OPTIX"
assert any(d.use for d in cp.devices)
bpy.ops.object.select_all(action="DESELECT")
ctrl.select_set(True); bpy.context.view_layer.objects.active=ctrl
for screen in bpy.data.screens:
    for a in screen.areas:
        if a.type=="VIEW_3D":
            s=a.spaces.active; s.region_3d.view_location=(0,0,.15)
            s.region_3d.view_distance=.48
            s.region_3d.view_rotation=Vector((0,1,-.03)).to_track_quat("-Z","Y")
            s.region_3d.view_perspective="ORTHO"; s.overlay.show_overlays=False
            s.shading.type="SOLID"; s.shading.color_type="TEXTURE"
scene["Studio version"]="003"
versions=bpy.context.preferences.filepaths.save_version
try:
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(root/"scenes"/"003_professional_studio.blend"))
finally: bpy.context.preferences.filepaths.save_version=versions
print("Studio 003 saved")
