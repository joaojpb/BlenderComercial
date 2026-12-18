"""Build the base Bordeaux bottle. Run in a fresh Blender process or empty session."""
import bpy
import math
import os
from mathutils import Vector

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for folder in ("scenes", "renders"):
    os.makedirs(os.path.join(ROOT, folder), exist_ok=True)

# This script removes all objects in the loaded file. Run only in a new session.
for obj in list(bpy.data.objects):
    bpy.data.objects.remove(obj, do_unlink=True)
for name in ("Bottle", "Render rig"):
    collection = bpy.data.collections.get(name)
    if collection: bpy.data.collections.remove(collection)
scene = bpy.context.scene
scene.unit_settings.system = "METRIC"
scene.unit_settings.length_unit = "MILLIMETERS"
scene.unit_settings.scale_length = 1
product = bpy.data.collections.new("Bottle")
scene.collection.children.link(product)
rig = bpy.data.collections.new("Render rig")
scene.collection.children.link(rig)

def material(name, color, roughness, transmission=0, ior=1.45, metallic=0, absorption=None):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1)
    m.use_nodes = True
    nodes = m.node_tree.nodes
    p = next(n for n in nodes if n.type == "BSDF_PRINCIPLED")
    p.inputs["Base Color"].default_value = (*color, 1)
    p.inputs["Roughness"].default_value = roughness
    p.inputs["Transmission Weight"].default_value = transmission
    p.inputs["IOR"].default_value = ior
    p.inputs["Metallic"].default_value = metallic
    if absorption:
        a = nodes.new("ShaderNodeVolumeAbsorption")
        a.inputs["Color"].default_value = (*absorption[0], 1)
        a.inputs["Density"].default_value = absorption[1]
        out = next(n for n in nodes if n.type == "OUTPUT_MATERIAL")
        m.node_tree.links.new(a.outputs["Volume"], out.inputs["Volume"])
    return m

glass = material("Glass | olive green", (0.78, 0.90, 0.66), 0.055, 1, 1.50,
                 absorption=((0.24, 0.49, 0.12), 95))
wine = material("Wine | red", (0.54, 0.075, 0.11), 0.045, 1, 1.345,
                absorption=((0.43, 0.025, 0.055), 55))
foil = material("Capsule | matte burgundy", (0.075, 0.012, 0.022), 0.28, metallic=0.55)
cork = material("Cork | natural", (0.32, 0.17, 0.065), 0.78)
paper = material("Label | neutral white", (0.82, 0.82, 0.80), 0.62)

def smooth_profile(points, steps=6):
    """Monotone cubic interpolation in chord length, preserving extrema."""
    t = [0.0]
    for a,b in zip(points, points[1:]):
        t.append(t[-1] + math.hypot(b[0]-a[0], b[1]-a[1]))
    slopes = []
    for k in range(2):
        d = [(points[i+1][k]-points[i][k])/(t[i+1]-t[i]) for i in range(len(t)-1)]
        m = [d[0]]
        for i in range(1,len(t)-1):
            a,b = d[i-1],d[i]
            m.append(0 if a*b <= 0 else 2*a*b/(a+b))
        m.append(d[-1])
        slopes.append(m)
    result = []
    for i in range(len(t)-1):
        dt = t[i+1]-t[i]
        for j in range(steps):
            u=j/steps
            result.append(tuple((2*u**3-3*u*u+1)*points[i][k]
                +(u**3-2*u*u+u)*dt*slopes[k][i]
                +(-2*u**3+3*u*u)*points[i+1][k]
                +(u**3-u*u)*dt*slopes[k][i+1] for k in range(2)))
    return result + [points[-1]]

def lathe(name, profile, mat, sides=160):
    verts, rings, faces = [], [], []
    for index,(r,z) in enumerate(profile):
        if index == len(profile)-1 and (r,z) == profile[0] and index > 0:
            rings.append(rings[0])
            continue
        if r < 1e-9:
            rings.append([len(verts)])
            verts.append((0,0,z))
        else:
            ring=[]
            for j in range(sides):
                a=2*math.pi*j/sides
                ring.append(len(verts))
                verts.append((r*math.cos(a),r*math.sin(a),z))
            rings.append(ring)
    for a,b in zip(rings,rings[1:]):
        if len(a)==1 and len(b)==1: continue
        for j in range(sides):
            n=(j+1)%sides
            if len(a)==1: faces.append((a[0],b[n],b[j]))
            elif len(b)==1: faces.append((a[j],a[n],b[0]))
            else: faces.append((a[j],a[n],b[n],b[j]))
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata(verts,[],faces)
    mesh.update()
    obj=bpy.data.objects.new(name,mesh)
    product.objects.link(obj)
    obj.data.materials.append(mat)
    for p in mesh.polygons: p.use_smooth=True
    return obj

# Radius and height in metres. Base contact ring is exactly Z=0.
def outer_controls(shoulder):
    return [(0,.016),(.006,.015),(.014,.011),(.023,.0045),(.029,.0008),
        (.032,0),(.034,0),(.036,.002),(.0373,.006),(.0375,.012),
        (.0375,.035),(.0375,shoulder-.012),(.0373,shoulder),
        (.0355,shoulder+.012),(.030,shoulder+.025),(.022,shoulder+.039),
        (.015,shoulder+.051),(.0127,shoulder+.060),
        (.0122,.263),(.0122,.283),(.0134,.285),(.0138,.288),
        (.0138,.296),(.0134,.299),(.0128,.300)]
def inner_controls(shoulder):
    return [(0,.022),(.006,.021),(.014,.017),(.022,.011),(.029,.007),
        (.032,.008),(.0342,.013),(.0345,.035),(.0345,shoulder-.012),
        (.0343,shoulder),(.0325,shoulder+.011),(.027,shoulder+.024),
        (.019,shoulder+.038),(.0115,shoulder+.050),(.0095,shoulder+.060),
        (.0095,.270),(.0095,.296),(.010,.299),(.0105,.300)]

def cut_profile(profile, z):
    out=[]
    for i,(r,h) in enumerate(profile):
        if h <= z: out.append((r,h))
        else:
            r0,h0=profile[i-1]
            out.append((r0+(r-r0)*(z-h0)/(h-h0),z))
            break
    return out

def volume(profile):
    return sum(math.pi*(z1-z0)*(r0*r0+r0*r1+r1*r1)/3
               for (r0,z0),(r1,z1) in zip(profile,profile[1:]))

# Adjust shoulder position to achieve 750 mL at the selected fill level.
lo,hi=.155,.195
for _ in range(36):
    s=(lo+hi)/2
    sample=cut_profile(smooth_profile(inner_controls(s)),.270)
    sample=[(max(0,r-.00006),z+.00006) for r,z in sample]
    v=volume(sample)
    if v < .000750: lo=s
    else: hi=s
s=(lo+hi)/2
outer=smooth_profile(outer_controls(s))
inner=smooth_profile(inner_controls(s))
lathe("Bottle_Glass",outer+list(reversed(inner)),glass)
liquid=cut_profile(inner,.270)
# Small numerical clearance avoids coincident dielectric surfaces.
liquid=[(max(0,r-.00006),z+.00006) for r,z in liquid]
liquid += [(liquid[-1][0]*.90,.27003),(0,.27003)]
lathe("Bottle_Wine",liquid,wine)
lathe("Bottle_Cork",smooth_profile([(0,.274),(.0091,.274),(.0093,.276),
    (.0093,.296),(.0090,.297),(0,.297)]),cork)
# Closed thin capsule, with clearance around the neck and a top cap.
lathe("Bottle_Capsule",smooth_profile([(.0128,.258),(.0130,.259),(.0130,.281),
    (.0143,.285),(.0145,.297),(.0142,.3005),(.012,.301),(0,.301),
    (0,.3007),(.012,.3007),(.0139,.2999),(.0141,.297),(.0140,.286),
    (.0126,.282),(.0126,.259),(.0128,.258)]),foil)

def label(name, center_angle, width, bottom, top):
    radius=.03765
    span=width/radius
    verts=[]; faces=[]; uv=[]
    for z in (bottom,top):
        for j in range(65):
            a=center_angle+(j/64-.5)*span
            verts.append((radius*math.sin(a),-radius*math.cos(a),z))
    for j in range(64):
        faces.append((j,j+1,65+j+1,65+j))
        uv.extend(((j/64,0),((j+1)/64,0),((j+1)/64,1),(j/64,1)))
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata(verts,[],faces); mesh.update()
    layer=mesh.uv_layers.new(name="LabelUV")
    for loop,co in zip(layer.data,uv): loop.uv=co
    obj=bpy.data.objects.new(name,mesh); product.objects.link(obj)
    obj.data.materials.append(paper)
    for p in mesh.polygons: p.use_smooth=True
    mod=obj.modifiers.new("Paper thickness","SOLIDIFY"); mod.thickness=.00012
    return obj
label("Bottle_Label",0,.086,.075,.165)
label("Bottle_BackLabel",math.pi,.060,.083,.148)

def aim(obj, target):
    obj.rotation_euler=(Vector(target)-obj.location).to_track_quat("-Z","Y").to_euler()
def light(name, pos, energy, size, size_y, target):
    data=bpy.data.lights.new(name,"AREA"); data.energy=energy
    data.shape="RECTANGLE"; data.size=size; data.size_y=size_y
    ob=bpy.data.objects.new(name,data); rig.objects.link(ob)
    ob.location=pos; aim(ob,target)
light("Key strip",(.28,-.32,.25),32,.10,.42,(0,0,.15))
light("Rim strip",(-.22,.14,.22),45,.08,.38,(0,0,.15))
light("Fill",(-.18,-.26,.22),12,.18,.30,(0,0,.15))
camdata=bpy.data.cameras.new("Product camera")
cam=bpy.data.objects.new("Product camera",camdata); rig.objects.link(cam)
cam.location=(.20,-.82,.31); aim(cam,(0,0,.15))
camdata.type="ORTHO"; camdata.ortho_scale=.37; scene.camera=cam
scene.render.engine="CYCLES"
scene.cycles.device="GPU"
scene.cycles.samples=64
scene.cycles.use_denoising=True
scene.render.resolution_x=900; scene.render.resolution_y=1100
scene.render.resolution_percentage=100
if scene.world is None: scene.world=bpy.data.worlds.new("World")
scene.world.use_nodes=True
bg=next(n for n in scene.world.node_tree.nodes if n.type=="BACKGROUND")
bg.inputs["Color"].default_value=(.22,.25,.28,1)
bg.inputs["Strength"].default_value=.35
for ob in rig.objects: ob.hide_set(True)
bpy.ops.object.select_all(action="DESELECT")
bpy.data.objects["Bottle_Glass"].select_set(True)
bpy.context.view_layer.objects.active=bpy.data.objects["Bottle_Glass"]
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=="VIEW_3D":
            space=area.spaces.active
            space.region_3d.view_location=(0,0,.15)
            space.region_3d.view_distance=.46
            space.region_3d.view_rotation=Vector((-.35,1,-.26)).to_track_quat("-Z","Y")
            space.region_3d.view_perspective="ORTHO"
            space.overlay.show_overlays=False
            space.shading.type="SOLID"
            space.shading.color_type="MATERIAL"
scene["Nominal wine volume mL"]=round(volume(liquid[:-2])*1e6,2)
scene["Bottle height mm"]=300
scene["Bottle diameter mm"]=75
old_versions=bpy.context.preferences.filepaths.save_version
try:
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT,"scenes","001_base_wine_bottle.blend"))
finally:
    bpy.context.preferences.filepaths.save_version=old_versions
print("Bottle saved", scene["Nominal wine volume mL"], "mL; shoulder",s)
