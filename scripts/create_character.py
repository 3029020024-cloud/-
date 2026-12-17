import bpy, math, os
from mathutils import Vector

# Procedural starter mannequin. This is a proportion/blockout asset, not a finished film-quality character.
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)

def mat(name, color, rough=0.55, subsurface=0.0):
    m=bpy.data.materials.new(name); m.diffuse_color=(*color,1); m.use_nodes=True
    bs=m.node_tree.nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value=(*color,1)
    bs.inputs["Roughness"].default_value=rough
    if "Subsurface Weight" in bs.inputs: bs.inputs["Subsurface Weight"].default_value=subsurface
    return m

skin=mat("Skin_Warm_Ivory",(0.72,0.43,0.32),0.48,0.06)
hair=mat("Hair_Dark_Brown",(0.045,0.022,0.018),0.32)
cloth=mat("Clothing_Soft_Black",(0.025,0.03,0.04),0.72)
white=mat("Eye_White",(0.88,0.84,0.78),0.28)
iris=mat("Iris_Dark_Brown",(0.08,0.035,0.018),0.25)
silver=mat("Hair_Ornament_Silver",(0.55,0.58,0.62),0.25)
lip=mat("Lips_Nude_Rose",(0.48,0.16,0.15),0.4)

def uv(name, loc, scale, material, seg=32, rings=20):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=rings, location=loc)
    o=bpy.context.object; o.name=name; o.scale=scale; bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.data.materials.append(material)
    for p in o.data.polygons: p.use_smooth=True
    return o

def capsule(name,a,b,r,material):
    a,b=Vector(a),Vector(b); d=b-a
    mid=(a+b)/2
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=r, depth=d.length, location=mid)
    o=bpy.context.object; o.name=name; o.rotation_mode='QUATERNION'; o.rotation_quaternion=d.to_track_quat('Z','Y')
    o.data.materials.append(material)
    bevel=o.modifiers.new("Soft_edges","BEVEL"); bevel.width=r*0.35; bevel.segments=3
    o.modifiers.new("Weighted_normals","WEIGHTED_NORMAL")
    return o

# 8-head-inspired proportions, standing at origin, Z up
# legs
for x in (-0.105,0.105):
    capsule("Leg",(x,0,0.48),(x,0,1.48),0.085,cloth)
    uv("Shoe",(x,-0.045,0.10),(0.105,0.19,0.07),cloth)
# torso, neck and shoulders
uv("Pelvis",(0,0,1.58),(0.24,0.14,0.20),cloth)
uv("Torso",(0,0,2.02),(0.29,0.16,0.42),cloth)
uv("Shoulders",(0,0,2.31),(0.34,0.15,0.13),cloth)
capsule("Neck",(0,0,2.34),(0,0,2.58),0.075,skin)
# arms
for s in (-1,1):
    capsule("UpperArm",(s*0.30,0,2.28),(s*0.43,0,1.88),0.075,skin)
    capsule("Forearm",(s*0.43,0,1.88),(s*0.39,-0.015,1.55),0.060,skin)
    uv("Hand",(s*0.39,-0.015,1.48),(0.065,0.045,0.10),skin)
# head and ears
uv("Head",(0,-0.005,2.88),(0.205,0.18,0.285),skin,48,32)
for s in (-1,1): uv("Ear",(s*0.205,-0.005,2.87),(0.045,0.055,0.075),skin)
# hair cap, back hair, half-up ponytail
uv("Hair_Cap",(0,0.015,3.035),(0.213,0.185,0.16),hair,48,24)
uv("Back_Hair",(0,0.105,2.83),(0.205,0.11,0.29),hair)
uv("Half_Ponytail",(0,0.20,3.08),(0.105,0.12,0.24),hair)
# fringe sections
for x in (-0.12,-0.06,0,0.06,0.12):
    uv("Soft_Fringe",(x,-0.155,3.005),(0.038,0.045,0.095),hair,20,12)
# face: eyes looking forward (-Y)
for s in (-1,1):
    uv("Eye_White",(s*0.078,-0.169,2.91),(0.052,0.025,0.031),white)
    uv("Iris",(s*0.078,-0.191,2.91),(0.021,0.012,0.023),iris,24,16)
    uv("Pupil",(s*0.078,-0.201,2.91),(0.010,0.006,0.014),mat("Pupil_Black",(0.008,0.005,0.004),0.2),16,12)
    capsule("Brow",(s*0.035,-0.177,2.97),(s*0.125,-0.166,2.975),0.009,hair)
uv("Nose",(0,-0.192,2.855),(0.035,0.04,0.055),skin)
uv("Upper_Lip",(0,-0.177,2.805),(0.060,0.018,0.014),lip)
uv("Lower_Lip",(0,-0.178,2.789),(0.052,0.018,0.014),lip)
# silver hair pin
capsule("Silver_Hair_Pin",(-0.10,-0.178,3.08),(0.10,-0.178,3.08),0.009,silver)

# camera and studio lights
bpy.ops.object.camera_add(location=(4.4,-7.8,3.15))
cam=bpy.context.object; cam.name="Camera"; cam.data.lens=55
cam.rotation_euler=(Vector((0,0,1.62))-cam.location).to_track_quat('-Z','Y').to_euler()
bpy.context.scene.camera=cam
for loc,power,size in [(( -3,-4,5),900,4),((3,1,4),650,3),((0,3,2.5),500,2)]:
    bpy.ops.object.light_add(type='AREA', location=loc)
    l=bpy.context.object; l.data.energy=power; l.data.shape='DISK'; l.data.size=size
    l.rotation_euler=(Vector((0,0,1.8))-l.location).to_track_quat('-Z','Y').to_euler()

scene=bpy.context.scene
scene.render.engine='BLENDER_EEVEE_NEXT' if hasattr(bpy.types, "EEVEE_NEXT") else 'BLENDER_EEVEE'
scene.render.resolution_x=1080; scene.render.resolution_y=1350; scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
scene.world.color=(0.12,0.12,0.12)
# select character geometry for FBX; exclude camera and lights
bpy.ops.object.select_all(action='DESELECT')
for o in scene.objects:
    if o.type=='MESH': o.select_set(True)
bpy.context.view_layer.objects.active=next(o for o in scene.objects if o.type=='MESH')
os.makedirs("output",exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath("output/east_asian_character_blockout.blend"))
bpy.ops.export_scene.fbx(filepath=os.path.abspath("output/east_asian_character_blockout.fbx"), use_selection=True, apply_unit_scale=True, bake_space_transform=False)
print("BUILD_COMPLETE: output/east_asian_character_blockout.blend and .fbx")
