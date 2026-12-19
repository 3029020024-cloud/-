import bpy, math, os, random
from mathutils import Vector

# FUTURE CITY V4 — coherent, grounded metropolitan architecture.
random.seed(20261220)
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)
scene=bpy.context.scene
scene.render.engine="BLENDER_EEVEE"
scene.eevee.use_gtao=True
scene.eevee.gtao_distance=3.0
scene.eevee.gtao_factor=1.28
scene.eevee.taa_render_samples=24
scene.render.resolution_x=720
scene.render.resolution_y=1280
scene.render.resolution_percentage=100
scene.render.fps=24
scene.frame_start=1
scene.frame_end=288
scene.view_settings.view_transform="AgX"
scene.view_settings.look="AgX - Medium High Contrast"
scene.world.use_nodes=True
world=scene.world.node_tree.nodes.get("Background")
world.inputs["Color"].default_value=(0.002,0.008,0.02,1)
world.inputs["Strength"].default_value=.22

def mat(name, color, metallic=.0, rough=.35, emission=0):
    m=bpy.data.materials.new(name); m.diffuse_color=(*color,1); m.use_nodes=True
    p=m.node_tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value=(*color,1)
    p.inputs["Metallic"].default_value=metallic
    p.inputs["Roughness"].default_value=rough
    if emission:
        p.inputs["Emission Color"].default_value=(*color,1)
        p.inputs["Emission Strength"].default_value=emission
    return m

glass=[mat("Midnight blue glass",(.018,.055,.09),.58,.2),
       mat("Blue teal glass",(.025,.105,.13),.52,.22),
       mat("Smoked silver glass",(.095,.14,.18),.62,.24),
       mat("Warm dark facade",(.055,.065,.08),.48,.3)]
steel=mat("Brushed titanium",(.28,.38,.46),.8,.26)
concrete=mat("Architectural concrete",(.10,.14,.17),.25,.55)
dark=mat("Road asphalt",(.009,.015,.022),.22,.38)
sidewalk=mat("Pale stone sidewalk",(.17,.21,.23),.12,.55)
window_dark=mat("Recessed dark windows",(.006,.022,.035),.35,.2)
window_warm=mat("Warm occupied windows",(1,.48,.2),.05,.28,1.1)
cyan=mat("Subtle cyan wayfinding",(.025,.34,.58),.1,.3,1.5)
red=mat("Traffic signal red",(.8,.055,.025),.05,.3,1.0)

def cube(name, loc, dims, material, bevel=0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o=bpy.context.object; o.name=name; o.dimensions=dims
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.data.materials.append(material)
    if bevel:
        b=o.modifiers.new("Precision softened edges","BEVEL"); b.width=bevel; b.segments=3
        o.modifiers.new("Weighted corner normals","WEIGHTED_NORMAL")
    return o

def area(name, loc, power, color, size, target):
    bpy.ops.object.light_add(type="AREA", location=loc)
    l=bpy.context.object; l.name=name; l.data.energy=power
    l.data.color=color; l.data.shape="DISK"; l.data.size=size
    l.rotation_euler=(Vector(target)-l.location).to_track_quat("-Z","Y").to_euler()

# Continuous city ground, streets and sidewalks.
cube("Metropolitan ground plane",(0,0,-.42),(30,30,.8),dark,.15)
for axis in ("x","y"):
    for pos in (-10,-5,0,5,10):
        if axis=="x":
            cube("Broad asphalt avenue",(pos,0,.015),(1.05,29,.06),dark,.025)
            cube("Stone curb",(pos-.62,0,.08),(.12,29,.16),sidewalk,.025)
            cube("Stone curb",(pos+.62,0,.08),(.12,29,.16),sidewalk,.025)
            for y in range(-13,14,2):
                cube("Lane dash",(pos,y,.052),(.035,.85,.012),steel)
        else:
            cube("Broad asphalt avenue",(0,pos,.016),(29,1.05,.06),dark,.025)
            cube("Stone curb",(0,pos-.62,.08),(29,.12,.16),sidewalk,.025)
            cube("Stone curb",(0,pos+.62,.08),(29,.12,.16),sidewalk,.025)
            for x in range(-13,14,2):
                cube("Lane dash",(x,pos,.053),(.85,.035,.012),steel)
# Pedestrian plazas in selected blocks.
for x,y in [(-7.5,-7.5),(7.5,-7.5),(-7.5,7.5),(7.5,7.5)]:
    cube("Public plaza",(x,y,.055),(3.6,3.6,.12),sidewalk,.08)
    for dx in (-1.15,1.15):
        for dy in (-1.15,1.15):
            cube("Low plaza planter",(x+dx,y+dy,.23),(.58,.58,.42),concrete,.06)
            bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=.28, location=(x+dx,y+dy,.53))
            bpy.context.object.name="Sculpted plaza tree canopy"
            bpy.context.object.scale=(1,1,1.35)
            bpy.context.object.data.materials.append(glass[1])

def add_windows(x,y,w,d,h, floors, columns, style):
    # Flush-mounted window panels on all four real facade planes.
    step=h/(floors+1)
    for floor in range(floors):
        z=.18+(floor+1)*step
        for side in range(4):
            count=columns if side<2 else max(2,int(columns*w/d))
            for c in range(count):
                if random.random()<.12: continue
                lit=random.random()<.17
                wm=window_warm if lit else window_dark
                if side==0:
                    px=x+w/2+.012; py=y-d*.40+(c+.5)*(d*.80/count)
                    dims=(.018,d*.80/count*.58,step*.52)
                elif side==1:
                    px=x-w/2-.012; py=y-d*.40+(c+.5)*(d*.80/count)
                    dims=(.018,d*.80/count*.58,step*.52)
                elif side==2:
                    px=x-w*.40+(c+.5)*(w*.80/count); py=y+d/2+.012
                    dims=(w*.80/count*.58,.018,step*.52)
                else:
                    px=x-w*.40+(c+.5)*(w*.80/count); py=y-d/2-.012
                    dims=(w*.80/count*.58,.018,step*.52)
                cube("Facade window", (px,py,z), dims, wm, .008)
    # Corner mullions and roof parapet are attached to the building shell.
    for sx in (-1,1):
        cube("Vertical facade mullion",(x+sx*(w/2+.018),y,.18+h/2),(.035,d+.035,h),steel,.008)
    for sy in (-1,1):
        cube("Vertical facade mullion",(x,y+sy*(d/2+.018),.18+h/2),(w+.035,.035,h),steel,.008)
    cube("Roof parapet",(x,y,.18+h+.07),(w+.08,d+.08,.14),steel,.025)

# Blocks are deliberately separated by clear street corridors.
blocks=[(-7.5,-7.5),(-7.5,-2.5),(-7.5,2.5),(-7.5,7.5),
        (-2.5,-7.5),(-2.5,7.5),(2.5,-7.5),(2.5,7.5),
        (7.5,-7.5),(7.5,-2.5),(7.5,2.5),(7.5,7.5),
        (-2.5,-2.5),(2.5,2.5)]
for idx,(bx,by) in enumerate(blocks):
    # Several towers per block, with distinct footprints and heights.
    count=2 if abs(bx)==7.5 or abs(by)==7.5 else 1
    for j in range(count):
        ox=random.uniform(-.72,.72); oy=random.uniform(-.72,.72)
        x=bx+ox; y=by+oy
        w=random.uniform(1.25,2.0); d=random.uniform(1.15,1.85)
        h=random.uniform(7.0,15.0)
        if idx in (0,3,8,11) and j==0: h*=1.25
        body=cube("Grounded metropolitan tower",(x,y,.18+h/2),(w,h,d),random.choice(glass),.055)
        add_windows(x,y,w,d,h,max(7,int(h/1.15)),max(3,int(w*3)),idx%4)
        # Solid lobby podium ties each tower into the street.
        cube("Tower entrance podium",(x,y,.48),(w*1.14,.0+d*1.14,.6),concrete,.045)
        cube("Recessed glass lobby",(x,y-d/2-.018,.48),(w*.52,.025,.38),glass[2],.012)
        if random.random()<.55:
            cube("Roof equipment room",(x,y,.18+h+.2),(w*.42,d*.42,.38),concrete,.035)

# Signature central supertall with setbacks, vertical light lines and crown.
cx,cy=0,0
for level,(z,h,w,d,mi) in enumerate([
    (.18,5.5,2.45,2.1,0),(5.68,4.7,2.0,1.75,1),
    (10.38,4.2,1.55,1.4,2),(14.58,3.3,1.12,1.0,0)]):
    cube("Central landmark tower",(cx,cy,z+h/2),(w,h,d),glass[mi],.06)
    for sx in (-1,1):
        cube("Landmark illuminated spine",(cx+sx*(w/2+.025),cy,z+h/2),(.035,.035,h),cyan,.008)
    cube("Landmark setback ledge",(cx,cy,z+h),(w*1.12,d*1.12,.12),steel,.02)
cube("Landmark crown",(0,0,18.25),(.72,.72,.32),steel,.04)
cube("Crown beacon",(0,0,18.55),(.10,.10,.42),cyan,.015)

# Elevated transit viaduct along one avenue, supported by solid piers.
cube("Elevated transit deck",(-5.0,0,2.55),(.72,27,.32),concrete,.06)
for y in range(-12,13,4):
    cube("Transit support pier",(-5.0,y,1.25),(.34,.34,2.5),steel,.035)
cube("Transit guide rail",(-5.0,0,2.78),(.10,27,.08),cyan,.02)

# Street furniture, lighting and restrained vehicle silhouettes.
for y in range(-12,13,4):
    for x in (-3.9,3.9):
        cube("Streetlight pole",(x,y,1.75),(.055,.055,3.4),steel,.012)
        cube("Streetlight head",(x,y,3.48),(.32,.12,.10),cyan,.025)
for x,y in [(-1.7,-5.0),(1.7,5.0),(6.8,-1.5)]:
    cube("Autonomous electric shuttle",(x,y,.42),(1.45,2.5,.72),glass[2],.16)
    cube("Shuttle panoramic roof",(x,y,.82),(1.25,2.0,.18),window_dark,.08)
    for sx in (-.76,.76):
        for sy in (-.72,.72):
            bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=.16, depth=.10, location=(x+sx,y+sy,.22), rotation=(0,math.pi/2,0))
            bpy.context.object.name="Shuttle wheel"
            bpy.context.object.data.materials.append(dark)

# Distant skyline ring gives the city a readable horizon.
for i in range(48):
    angle=random.uniform(0,2*math.pi); radius=random.uniform(16,21)
    x=math.cos(angle)*radius; y=math.sin(angle)*radius
    h=random.uniform(5,14); w=random.uniform(.65,1.25)
    cube("Distant skyline",(x,y,.12+h/2),(w,h,w),glass[0],.035)

# Lighting: dusk blue ambience, warm horizon and readable building surfaces.
area("Large cool key",(8,-12,24),5200,(.48,.68,1),15,(0,0,5))
area("Warm sunset rim",(-16,5,12),3400,(1,.48,.25),13,(0,0,6))
area("Soft city fill",(0,10,18),2600,(.32,.55,1),12,(0,0,4))
area("Front glass reflection",(12,-3,10),1600,(.22,.58,1),9,(0,0,6))

# Smooth cinematic reveal: street-level approach, landmark reveal, aerial finish.
bpy.ops.object.camera_add(location=(16,-23,7.5))
cam=bpy.context.object; scene.camera=cam; cam.data.lens=48
def camera_key(frame, loc, target, lens):
    cam.location=loc
    cam.rotation_euler=(Vector(target)-cam.location).to_track_quat("-Z","Y").to_euler()
    cam.data.lens=lens
    cam.keyframe_insert(data_path="location",frame=frame)
    cam.keyframe_insert(data_path="rotation_euler",frame=frame)
    cam.data.keyframe_insert(data_path="lens",frame=frame)
camera_key(1,(16,-23,7.5),(0,0,7),48)
camera_key(96,(12,-19,10),(0,0,8),46)
camera_key(192,(7,-14,15),(0,0,7),43)
camera_key(288,(3,-9,21),(0,0,6),40)
for fc in cam.animation_data.action.fcurves:
    for kp in fc.keyframe_points: kp.interpolation="BEZIER"

scene.render.image_settings.file_format="FFMPEG"
scene.render.ffmpeg.format="MPEG4"
scene.render.ffmpeg.codec="H264"
scene.render.ffmpeg.constant_rate_factor="HIGH"
scene.render.ffmpeg.ffmpeg_preset="GOOD"
scene.render.filepath=os.path.abspath("output/future_city_v4.mp4")
scene.render.image_settings.color_mode="RGB"
scene.render.use_motion_blur=True
scene.camera.data.dof.use_dof=False

scene.use_nodes=True
nt=scene.node_tree; nt.nodes.clear()
rl=nt.nodes.new("CompositorNodeRLayers")
glare=nt.nodes.new("CompositorNodeGlare")
glare.glare_type="FOG_GLOW"; glare.threshold=2.0; glare.quality="HIGH"
out=nt.nodes.new("CompositorNodeComposite")
nt.links.new(rl.outputs["Image"],glare.inputs["Image"])
nt.links.new(glare.outputs["Image"],out.inputs["Image"])

os.makedirs("output",exist_ok=True)
scene.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath("output/future_city_v4.blend"))
bpy.ops.render.render(animation=True)
