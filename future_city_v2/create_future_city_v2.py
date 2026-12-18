import bpy, math, os, random
from mathutils import Vector

# FUTURE CITY V2 — richer architectural detail and cinematic lighting.
random.seed(20261218)
bpy.ops.object.select_all(action="SELECT"); bpy.ops.object.delete(use_global=False)
scene=bpy.context.scene
scene.render.engine="BLENDER_EEVEE"
scene.eevee.use_gtao=True
scene.eevee.gtao_distance=3
scene.eevee.gtao_factor=1.35
scene.render.resolution_x=1080; scene.render.resolution_y=1920
scene.render.resolution_percentage=100
scene.render.fps=24; scene.frame_start=1; scene.frame_end=360
scene.view_settings.view_transform="AgX"
scene.world.use_nodes=True
bg=scene.world.node_tree.nodes.get("Background")
bg.inputs["Color"].default_value=(0.003,0.009,0.025,1)
bg.inputs["Strength"].default_value=0.28

def mat(name,color,metal=0,rough=.35,emission=0):
    m=bpy.data.materials.new(name); m.diffuse_color=(*color,1); m.use_nodes=True
    p=m.node_tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value=(*color,1)
    p.inputs["Metallic"].default_value=metal; p.inputs["Roughness"].default_value=rough
    if emission:
        p.inputs["Emission Color"].default_value=(*color,1)
        p.inputs["Emission Strength"].default_value=emission
    return m
glass=mat("Midnight blue architectural glass",(.018,.075,.12),.78,.16)
glass2=mat("Teal reflective glass",(.025,.19,.22),.68,.2)
steel=mat("Brushed titanium",(.32,.43,.52),.86,.24)
dark=mat("Graphite structure",(.012,.022,.034),.72,.3)
gold=mat("Warm interior lights",(1,.43,.12),.2,.28,2.5)
cyan=mat("Cyan architectural accents",(.025,.42,.8),.25,.25,2.8)
ground=mat("Obsidian city plinth",(.006,.012,.022),.45,.32)
def cube(name,loc,dim,ma,bev=0):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc)
    o=bpy.context.object; o.name=name; o.dimensions=dim
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    o.data.materials.append(ma)
    if bev:
        b=o.modifiers.new("Machined edge bevel","BEVEL"); b.width=bev; b.segments=2
        o.modifiers.new("Weighted corner normals","WEIGHTED_NORMAL")
    return o
def animate_z(o,z0,z1,frame=145):
    o.location.z=z0; o.keyframe_insert(data_path="location",frame=1)
    o.location.z=z1; o.keyframe_insert(data_path="location",frame=frame)
def area(name,loc,power,color,size,target):
    bpy.ops.object.light_add(type="AREA",location=loc); l=bpy.context.object
    l.name=name; l.data.energy=power; l.data.color=color; l.data.shape="DISK"; l.data.size=size
    l.rotation_euler=(Vector(target)-l.location).to_track_quat("-Z","Y").to_euler()

# Large dark reflective foundation and luminous road network.
cube("Floating city foundation",(0,0,-.32),(19,19,.65),ground,.22)
for k in range(-8,9,2):
    cube("Cyan road guide",(k,0,.015),(.018,18,.012),cyan)
    cube("Cyan road guide",(0,k,.016),(18,.018,.012),cyan)
for k in (-5.4,0,5.4):
    cube("Elevated arterial",(0,k,.05),(17,.24,.12),steel,.035)
    cube("Elevated arterial",(k,0,.05),(.24,17,.12),steel,.035)

# Create one merged mesh of repeated facade windows per tower.
def facade_windows(name,x,y,w,d,h,levels,ma):
    verts=[]; faces=[]
    for level in range(levels):
        z=.35+(level+.5)*(h/levels)
        ww=w*.52; hh=min(.12,(h/levels)*.28)
        for side in range(4):
            if side==0: cx,cy,dx,dy=x+w/2+.009,y,ww,.018
            elif side==1: cx,cy,dx,dy=x-w/2-.009,y,ww,.018
            elif side==2: cx,cy,dx,dy=x,y+d/2+.009,.018,ww
            else: cx,cy,dx,dy=x,y-d/2-.009,.018,ww
            # two separated panes per side
            for offset in (-.24,.24):
                if side<2: px,py=cx,cy+offset*d
                else: px,py=cx+offset*w,cy
                a=len(verts)
                verts += [(px-dx/2,py-dy/2,z-hh/2),(px+dx/2,py-dy/2,z-hh/2),(px+dx/2,py+dy/2,z+hh/2),(px-dx/2,py+dy/2,z+hh/2)]
                faces.append((a,a+1,a+2,a+3))
    mesh=bpy.data.meshes.new(name); mesh.from_pydata(verts,[],faces); mesh.materials.append(ma)
    ob=bpy.data.objects.new(name,mesh); scene.collection.objects.link(ob)
    ob.location.z=.12; ob.keyframe_insert(data_path="location",frame=1)
    ob.location.z=h/2+.12; ob.keyframe_insert(data_path="location",frame=160)
    return ob

# Irregular urban fabric with varied silhouettes, setbacks and roof machinery.
for ix in range(-5,6):
  for iy in range(-5,6):
    if abs(ix)+abs(iy)<2: continue
    x=ix*1.48+random.uniform(-.22,.22); y=iy*1.48+random.uniform(-.22,.22)
    h=random.uniform(3.0,10.5)*(1 if abs(ix)+abs(iy)<8 else .7)
    w=random.uniform(.62,1.02); d=random.uniform(.62,1.02)
    base=glass if random.random()<.65 else glass2
    b=cube("Detailed glass high-rise",(x,y,.12+h/2),(w,h and d,h),base,.055)
    animate_z(b,.12,.12+h/2,random.randint(130,175))
    facade_windows("Facade illuminated window matrix",x,y,w,d,h,max(5,int(h*2.2)),gold)
    # vertical corner mullions and horizontal floor bands
    for sx in (-1,1):
      for sy in (-1,1):
        mull=cube("Titanium corner mullion",(x+sx*(w/2+.012),y+sy*(d/2+.012),.12+h/2),(.035,.035,h),steel,.008)
        animate_z(mull,.12,.12+h/2,150)
    for z in [h*.33,h*.66]:
      band=cube("Facade belt",(x,y,.12+z),(w*1.04,d*1.04,.055),steel,.012)
      animate_z(band,.12,.12+z,155)
    # roof plant and antenna
    if random.random()<.38:
      cube("Rooftop mechanical penthouse",(x,y,.12+h+.18),(w*.48,d*.48,.32),dark,.035)
      bpy.ops.mesh.primitive_cylinder_add(vertices=12,radius=.035,depth=random.uniform(.5,1.5),location=(x,y,.12+h+.55))
      bpy.context.object.name="Rooftop antenna"; bpy.context.object.data.materials.append(cyan)

# Landmark supertower: stacked setbacks, crown ring and luminous spine.
for i,(z,h,w) in enumerate([(0,3.0,1.25),(3,3.0,1.0),(6,3.4,.72),(9.4,2.2,.42)]):
    o=cube("Central landmark — stepped megatower",(.2,.15,.12+z+h/2),(w,w,h),glass2 if i%2 else glass,.075)
    animate_z(o,.12,.12+z+h/2,145+i*5)
    for side in (-1,1):
      spine=cube("Landmark luminous spine",(.2+side*(w/2+.025),.15,.12+z+h/2),(.035,.035,h),cyan,.008)
      animate_z(spine,.12,.12+z+h/2,150)
    ring=cube("Landmark crown ring",(.2,.15,.12+z+h),(w*1.16,w*1.16,.09),steel,.02)
    animate_z(ring,.12,.12+z+h,155)
# Skybridges between selected towers.
for y in (-3.0,3.0):
    cube("Glass skybridge",(0,y,2.8),(8,.18,.16),glass2,.035)
    cube("Skybridge light strip",(0,y-.095,2.8),(8,.018,.025),cyan,.005)

# Blueprint grid fades into the completed city through animated opacity-like material emission.
blueprint=mat("Blueprint cyan linework",(.015,.22,.55),.1,.4,1.1)
for i in range(-8,9):
    cube("Blueprint construction grid",(i,0,.012),(.012,17,.009),blueprint)
    cube("Blueprint construction grid",(0,i,.013),(17,.012,.009),blueprint)

# Cinematic lighting with cool key, warm rim and subtle volumetric atmosphere.
area("Large cool moon key",(3,-10,18),3600,(.42,.66,1),12,(0,0,3))
area("Warm city rim light",(-11,5,12),2900,(1,.42,.19),10,(0,0,4))
area("High soft fill",(0,4,20),2500,(.35,.58,1),14,(0,0,1))
area("Front glass reflection",(9,-3,8),1300,(.18,.62,1),8,(0,0,4))
# Low-density world volume for depth.
vol=bpy.data.materials.new("Atmospheric haze"); vol.use_nodes=True
nodes=vol.node_tree.nodes; nodes.clear()
out=nodes.new("ShaderNodeOutputMaterial"); v=nodes.new("ShaderNodeVolumePrincipled")
v.inputs["Color"].default_value=(.12,.22,.38,1); v.inputs["Density"].default_value=.012
vol.node_tree.links.new(v.outputs["Volume"],out.inputs["Volume"])
cube("Atmosphere volume",(0,0,8),(32,32,22),vol)

# Camera: begin on luminous construction plan, then crane and dolly into skyline reveal.
bpy.ops.object.camera_add(location=(10,-13,8)); cam=bpy.context.object; scene.camera=cam
cam.data.lens=48
def camkey(f,loc,target,lens):
    cam.location=loc; cam.rotation_euler=(Vector(target)-cam.location).to_track_quat("-Z","Y").to_euler()
    cam.data.lens=lens; cam.keyframe_insert(data_path="location",frame=f)
    cam.keyframe_insert(data_path="rotation_euler",frame=f); cam.data.keyframe_insert(data_path="lens",frame=f)
camkey(1,(8,-10,5.5),(0,0,1),54)
camkey(110,(10,-13,9),(0,0,3),48)
camkey(240,(15,-19,13),(0,0,4),42)
camkey(360,(21,-25,17),(0,0,4),38)
scene.render.image_settings.file_format="FFMPEG"
scene.render.ffmpeg.format="MPEG4"; scene.render.ffmpeg.codec="H264"
scene.render.ffmpeg.constant_rate_factor="HIGH"; scene.render.ffmpeg.ffmpeg_preset="GOOD"
scene.render.filepath=os.path.abspath("output/future_city_v2.mp4")
scene.render.image_settings.color_mode="RGB"
scene.render.use_motion_blur=True
scene.camera.data.dof.use_dof=False
scene.frame_set(1)
os.makedirs("output",exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath("output/future_city_v2.blend"))
bpy.ops.render.render(animation=True)
