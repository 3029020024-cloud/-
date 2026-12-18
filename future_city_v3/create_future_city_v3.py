import bpy, math, os, random
from mathutils import Vector
random.seed(20261219)
# FUTURE CITY V3 — grounded facade geometry, restrained lighting, cinematic camera.
bpy.ops.object.select_all(action="SELECT"); bpy.ops.object.delete(use_global=False)
scene=bpy.context.scene
scene.render.engine="BLENDER_EEVEE"
scene.eevee.use_gtao=True; scene.eevee.gtao_distance=2.2; scene.eevee.gtao_factor=1.25
scene.render.resolution_x=720; scene.render.resolution_y=1280; scene.render.resolution_percentage=100
scene.eevee.taa_render_samples=16
scene.render.fps=24; scene.frame_start=1; scene.frame_end=180
scene.view_settings.view_transform="AgX"
scene.view_settings.look="AgX - Medium High Contrast"
scene.world.use_nodes=True
worldbg=scene.world.node_tree.nodes.get("Background")
worldbg.inputs["Color"].default_value=(0.004,0.012,0.027,1); worldbg.inputs["Strength"].default_value=.32
def material(name,color,metal=0,rough=.35,emit=0):
    m=bpy.data.materials.new(name); m.diffuse_color=(*color,1); m.use_nodes=True
    p=m.node_tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value=(*color,1); p.inputs["Metallic"].default_value=metal; p.inputs["Roughness"].default_value=rough
    if emit:
        p.inputs["Emission Color"].default_value=(*color,1); p.inputs["Emission Strength"].default_value=emit
    return m
glass=[material("Deep blue curtain wall",(.012,.045,.075),.72,.19),material("Teal reflective curtain wall",(.018,.105,.12),.68,.2),material("Smoky silver glass",(.07,.12,.16),.62,.22)]
steel=material("Anodized titanium",(.22,.32,.4),.82,.27)
dark=material("Dark graphite",(.009,.018,.028),.65,.3)
window_off=material("Unlit recessed glass",(.008,.025,.04),.48,.23)
window_on=material("Sparse warm occupied windows",(1,.42,.14),.1,.3,1.6)
cyan=material("Restrained cyan guidance light",(.025,.3,.58),.2,.3,1.4)
road=material("Wet asphalt",(.008,.016,.025),.35,.24)
def cube(name,loc,dim,mat,bevel=0):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc); o=bpy.context.object; o.name=name; o.dimensions=dim
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); o.data.materials.append(mat)
    if bevel:
        mod=o.modifiers.new("Soft machined edges","BEVEL"); mod.width=bevel; mod.segments=2
        o.modifiers.new("Weighted normals","WEIGHTED_NORMAL")
    return o
def area(name,loc,power,color,size,target):
    bpy.ops.object.light_add(type="AREA",location=loc); l=bpy.context.object; l.name=name
    l.data.energy=power; l.data.color=color; l.data.shape="DISK"; l.data.size=size
    l.rotation_euler=(Vector(target)-l.location).to_track_quat("-Z","Y").to_euler()
# City base and road hierarchy.
cube("Large dark city base",(0,0,-.42),(21,21,.8),road,.22)
for k in (-7,-3.5,0,3.5,7):
    cube("Road lane inset",(k,0,.012),(.025,19,.012),steel)
    cube("Road lane inset",(0,k,.013),(19,.025,.012),steel)
for k in (-5.2,0,5.2):
    cube("Elevated boulevard",(0,k,.075),(19,.34,.13),dark,.04)
    cube("Elevated boulevard",(k,0,.076),(.34,19,.13),dark,.04)
    cube("Boulevard edge light",(0,k-.17,.15),(19,.018,.018),cyan)
    cube("Boulevard edge light",(k-.17,0,.15),(.018,19,.018),cyan)
# Correctly build window panes directly on each facade plane; no independent vertical offset animation.
def facade(name,x,y,w,d,h,levels,rows):
    verts=[]; faces=[]; material_ids=[]
    z0=.16
    for level in range(levels):
        z=z0+(level+.5)*(h/levels)
        pane_h=(h/levels)*.48
        for side in range(4):
            count=rows
            for col in range(count):
                if random.random() < .24: 
                    continue
                if side==0: px=x+w/2+.012; py=y-d*.42+(col+.5)*(d*.84/count); sx=.012; sy=d*.84/count*.58
                elif side==1: px=x-w/2-.012; py=y-d*.42+(col+.5)*(d*.84/count); sx=.012; sy=d*.84/count*.58
                elif side==2: px=x-w*.42+(col+.5)*(w*.84/count); py=y+d/2+.012; sx=w*.84/count*.58; sy=.012
                else: px=x-w*.42+(col+.5)*(w*.84/count); py=y-d/2-.012; sx=w*.84/count*.58; sy=.012
                a=len(verts)
                verts.extend([(px-sx/2,py-sy/2,z-pane_h/2),(px+sx/2,py-sy/2,z-pane_h/2),(px+sx/2,py+sy/2,z+pane_h/2),(px-sx/2,py+sy/2,z+pane_h/2)])
                faces.append((a,a+1,a+2,a+3)); material_ids.append(1 if random.random()<.13 else 0)
    mesh=bpy.data.meshes.new(name); mesh.from_pydata(verts,[],faces); mesh.materials.append(window_off); mesh.materials.append(window_on)
    ob=bpy.data.objects.new(name,mesh); scene.collection.objects.link(ob)
    for p,mi in zip(mesh.polygons,material_ids): p.material_index=mi
# Irregular blocks with realistic setbacks, attached facade details and varied rooflines.
for ix in range(-4,5):
  for iy in range(-4,5):
    if abs(ix)+abs(iy)<2: continue
    x=ix*1.62+random.uniform(-.18,.18); y=iy*1.62+random.uniform(-.18,.18)
    h=random.uniform(3.2,9.2)*(1 if abs(ix)+abs(iy)<7 else .72)
    w=random.uniform(.78,1.12); d=random.uniform(.72,1.05)
    body=cube("Architectural tower",(x,y,.16+h/2),(w,h,d),random.choice(glass),.035)
    facade("Integrated facade glazing",x,y,w,d,h,max(6,int(h*1.8)),2)
    # restrained vertical mullions and roof parapets
    for sx in (-1,1):
      for sy in (-1,1):
        cube("Facade corner mullion",(x+sx*(w/2+.014),y+sy*(d/2+.014),.16+h/2),(.026,.026,h),steel,.006)
    if random.random()<.55:
      cube("Roof mechanical penthouse",(x,y,.16+h+.13),(w*.55,d*.55,.24),dark,.025)
    if random.random()<.22:
      cube("Roof signal mast",(x,y,.16+h+.43),(.035,.035,.55),cyan,.008)
# Signature stepped central tower.
for i,(z,h,w) in enumerate([(0,3.1,1.35),(3.1,2.8,1.08),(5.9,3.0,.82),(8.9,2.1,.54)]):
    cube("Landmark stepped tower",(.15,.1,.16+z+h/2),(w,h,w),glass[i%3],.055)
    for sx in (-1,1):
        cube("Landmark vertical light spine",(.15+sx*(w/2+.025),.1,.16+z+h/2),(.025,.025,h),cyan,.006)
    cube("Landmark roof rim",(.15,.1,.16+z+h),(w*1.08,w*1.08,.055),steel,.012)
# A few believable skybridges, with solid support ends.
for yy in (-3.2,3.2):
    cube("Enclosed skybridge",(0,yy,3.25),(6.6,.22,.22),glass[1],.035)
    cube("Skybridge lower light",(0,yy-.12,3.14),(6.6,.018,.018),cyan,.004)
# Distant skyline silhouettes add depth without clutter.
for i in range(34):
    x=random.uniform(-10,10); y=random.uniform(7.5,10)
    h=random.uniform(2.5,7); w=random.uniform(.35,.8)
    cube("Distant skyline silhouette",(x,y,.12+h/2),(w,w,h),dark,.025)
# Lighting: cool key and warm city bounce, restrained bloom.
area("Cool cinematic key",(3,-10,17),4200,(.42,.62,1),11,(0,0,3))
area("Warm horizon rim",(-10,4,10),2300,(1,.43,.2),9,(0,0,4))
area("Soft overhead fill",(0,2,19),2800,(.45,.68,1),13,(0,0,1))
area("Glass reflection strip",(9,-2,8),1200,(.2,.55,1),7,(0,0,4))
# Camera move: low approach, reveal the landmark, then rise into the skyline.
bpy.ops.object.camera_add(location=(9,-12,5.2)); cam=bpy.context.object; scene.camera=cam; cam.data.lens=52
def keycam(frame,loc,target,lens):
    cam.location=loc; cam.rotation_euler=(Vector(target)-cam.location).to_track_quat("-Z","Y").to_euler()
    cam.data.lens=lens; cam.keyframe_insert(data_path="location",frame=frame); cam.keyframe_insert(data_path="rotation_euler",frame=frame); cam.data.keyframe_insert(data_path="lens",frame=frame)
keycam(1,(9,-12,5.2),(0,0,3),52)
keycam(70,(7,-10,7),(0,0,4),48)
keycam(125,(11,-15,11),(0,0,4),44)
keycam(180,(15,-19,15),(0,0,4),40)
for fc in cam.animation_data.action.fcurves:
    for kp in fc.keyframe_points: kp.interpolation="BEZIER"
scene.render.image_settings.file_format="FFMPEG"; scene.render.ffmpeg.format="MPEG4"; scene.render.ffmpeg.codec="H264"
scene.render.ffmpeg.constant_rate_factor="HIGH"; scene.render.ffmpeg.ffmpeg_preset="GOOD"
scene.render.filepath=os.path.abspath("output/future_city_v3.mp4"); scene.render.image_settings.color_mode="RGB"
scene.render.use_motion_blur=True
scene.camera.data.dof.use_dof=False
# Subtle compositor glow, not a heavy neon filter.
scene.use_nodes=True; nt=scene.node_tree; nt.nodes.clear()
rl=nt.nodes.new("CompositorNodeRLayers"); glare=nt.nodes.new("CompositorNodeGlare"); glare.glare_type="FOG_GLOW"; glare.threshold=1.8; glare.quality="MEDIUM"
out=nt.nodes.new("CompositorNodeComposite"); nt.links.new(rl.outputs["Image"],glare.inputs["Image"]); nt.links.new(glare.outputs["Image"],out.inputs["Image"])
os.makedirs("output",exist_ok=True)
scene.frame_set(1); bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath("output/future_city_v3.blend"))
bpy.ops.render.render(animation=True)
