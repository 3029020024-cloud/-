import bpy, math, os, random
from mathutils import Vector

# Future City: procedural 15-second vertical cinematic animation.
random.seed(41)
bpy.ops.object.select_all(action="SELECT"); bpy.ops.object.delete(use_global=False)
scene=bpy.context.scene
scene.render.engine="BLENDER_EEVEE_NEXT"
scene.render.resolution_x=720; scene.render.resolution_y=1280; scene.render.resolution_percentage=100
scene.render.fps=24; scene.frame_start=1; scene.frame_end=360
scene.world.color=(0.018,0.026,0.05)
scene.view_settings.view_transform="AgX"

def material(name,color,metal=0.0,rough=0.35, emission=None):
    m=bpy.data.materials.new(name); m.diffuse_color=(*color,1); m.use_nodes=True
    p=m.node_tree.nodes.get("Principled BSDF"); p.inputs["Base Color"].default_value=(*color,1)
    p.inputs["Metallic"].default_value=metal; p.inputs["Roughness"].default_value=rough
    if emission:
        p.inputs["Emission Color"].default_value=(*color,1); p.inputs["Emission Strength"].default_value=emission
    return m
paper=material("Blueprint deep navy",(0.012,0.045,0.09),0.15,0.7)
line=material("Blueprint luminous cyan",(0.05,0.55,0.95),0.25,0.3,1.8)
glass=material("Tower glass",(0.025,0.16,0.25),0.72,0.19)
metal=material("Titanium structure",(0.34,0.48,0.58),0.8,0.25)
warm=material("Warm window lights",(1.0,0.48,0.12),0.25,0.3,2.0)
ground=material("City ground",(0.012,0.022,0.035),0.2,0.6)
def cube(name,loc,scale,mat,bevel=0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o=bpy.context.object; o.name=name; o.dimensions=scale
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); o.data.materials.append(mat)
    if bevel:
        b=o.modifiers.new("Edge highlights","BEVEL"); b.width=bevel; b.segments=3
        o.modifiers.new("Weighted normals","WEIGHTED_NORMAL")
    return o
def key_scale(o, start, end, f0=1, f1=145):
    o.scale=(start,start,start); o.keyframe_insert(data_path="scale",frame=f0)
    o.scale=(end,end,end); o.keyframe_insert(data_path="scale",frame=f1)
def area(name,loc,power,color,size,target):
    bpy.ops.object.light_add(type="AREA", location=loc); l=bpy.context.object; l.name=name
    l.data.energy=power; l.data.color=color; l.data.shape="DISK"; l.data.size=size
    l.rotation_euler=(Vector(target)-l.location).to_track_quat("-Z","Y").to_euler()
# Large blueprint platform
cube("Blueprint paper",(0,0,0),(15,15,0.12),paper,0.08)
# Fine grid lines on drawing
for i in range(-7,8):
    cube("Blueprint grid",(i,0,0.067),(0.012,14,0.008),line)
    cube("Blueprint grid",(0,i,0.068),(14,0.012,0.008),line)
# City blocks, animated from blueprint plane into full height
for ix in range(-4,5):
  for iy in range(-4,5):
    if abs(ix)+abs(iy)<2: continue
    x=ix*1.35+random.uniform(-0.18,0.18); y=iy*1.35+random.uniform(-0.18,0.18)
    h=random.uniform(1.8,7.5)*(1.0 if abs(ix)+abs(iy)<7 else 0.72)
    w=random.uniform(0.48,0.82)
    b=cube("Rising glass skyscraper",(x,y,0.14+h/2),(w,w,h),glass,0.045)
    b.location.z=0.14; b.keyframe_insert(data_path="location",frame=1)
    b.location.z=0.14+h/2; b.keyframe_insert(data_path="location",frame=random.randint(105,160))
    # metallic crown
    crown=cube("Tower crown",(x,y,0.14+h+0.08),(w*0.72,w*0.72,0.16),metal,0.025)
    crown.location.z=0.14; crown.keyframe_insert(data_path="location",frame=1)
    crown.location.z=0.14+h+0.08; crown.keyframe_insert(data_path="location",frame=150)
    # lit window bands, sparse to avoid visual clutter
    for z in [0.5+j*0.55 for j in range(max(1,int(h/0.75)))]:
      if random.random()<0.52:
        win=cube("Illuminated window",(x-w/2-0.008,y,z),(0.018,w*0.48,0.10),warm,0.006)
        win.location.z=0.14; win.keyframe_insert(data_path="location",frame=1)
        win.location.z=z; win.keyframe_insert(data_path="location",frame=160)
# Central signature tower, tallest and stepped
for idx,(z,h,w) in enumerate([(0,2.2,1.0),(2.2,2.5,0.78),(4.7,2.8,0.56),(7.5,1.5,0.30)]):
    o=cube("Central landmark tower",(0.15,0.1,0.14+z+h/2),(w,w,h),glass if idx%2==0 else metal,0.06)
    o.location.z=0.14; o.keyframe_insert(data_path="location",frame=1)
    o.location.z=0.14+z+h/2; o.keyframe_insert(data_path="location",frame=145+idx*5)
# Roads
for y in (-2.7,2.7):
    road=cube("Elevated avenue",(0,y,0.16),(12,0.16,0.08),metal,0.025)
for x in (-2.7,2.7):
    cube("Elevated avenue",(x,0,0.16),(0.16,12,0.08),metal,0.025)
# Blueprint tracing paths on paper
for i in range(5):
    cube("Glowing construction trace",(0,0,0.085),(0.08+i*0.05,10-i*0.8,0.012),line)
# distant atmospheric city base
cube("City foundation",(0,0,-0.22),(14,14,0.35),ground,0.1)
# Camera: starts close to paper, pulls back and rises to reveal skyline
bpy.ops.object.camera_add(location=(8,-11,9)); cam=bpy.context.object; scene.camera=cam
cam.data.lens=42
def aim(frame,loc,target,lens):
    cam.location=loc; cam.rotation_euler=(Vector(target)-cam.location).to_track_quat("-Z","Y").to_euler()
    cam.data.lens=lens; cam.keyframe_insert(data_path="location",frame=frame)
    cam.keyframe_insert(data_path="rotation_euler",frame=frame); cam.data.keyframe_insert(data_path="lens",frame=frame)
aim(1,(8,-11,9),(0,0,1),52)
aim(105,(9,-12,10),(0,0,2.8),48)
aim(220,(13,-17,13),(0,0,3.0),42)
aim(360,(18,-23,16),(0,0,3.0),38)
# cinematic lighting
area("Cool key", (2,-8,13),1800,(0.48,0.72,1.0),9,(0,0,2))
area("Warm rim",(-8,5,10),2200,(1.0,0.48,0.2),8,(0,0,3))
area("Top softbox",(0,2,16),1400,(0.55,0.75,1.0),10,(0,0,0))
scene.camera.data.dof.use_dof=False
scene.render.image_settings.file_format="FFMPEG"
scene.render.ffmpeg.format="MPEG4"; scene.render.ffmpeg.codec="H264"; scene.render.ffmpeg.constant_rate_factor="HIGH"
scene.render.filepath=os.path.abspath("output/future_city_15s.mp4")
scene.render.resolution_percentage=100
# Motion blur and color management
scene.render.use_motion_blur=True
scene.render.image_settings.color_mode="RGB"
scene.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath("output/future_city.blend"))
bpy.ops.render.render(animation=True)
