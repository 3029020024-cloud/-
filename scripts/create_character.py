import bpy, math, os
from mathutils import Vector

# Character v8: refined stylized-realistic East Asian female head blockout.
# This is a procedural sculpt/detail pass, not a production-ready film asset.
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)

def mat(name, color, rough=0.5, subsurface=0.0, metallic=0.0):
    m=bpy.data.materials.new(name); m.diffuse_color=(*color,1); m.use_nodes=True
    bs=m.node_tree.nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value=(*color,1)
    bs.inputs["Roughness"].default_value=rough
    if "Subsurface Weight" in bs.inputs: bs.inputs["Subsurface Weight"].default_value=subsurface
    if "Metallic" in bs.inputs: bs.inputs["Metallic"].default_value=metallic
    return m

skin=mat("Skin_Warm_Ivory",(0.72,0.46,0.37),0.42,0.10)
skin_light=mat("Skin_Eyelid_Warm",(0.78,0.51,0.42),0.48,0.07)
hair=mat("Hair_Dark_Espresso",(0.025,0.012,0.010),0.28)
hair_hi=mat("Hair_Soft_Brown_Highlights",(0.075,0.032,0.022),0.32)
cloth=mat("Clothing_Soft_Black",(0.025,0.03,0.04),0.72)
white=mat("Eye_White_Warm",(0.92,0.87,0.81),0.25)
iris=mat("Iris_Dark_Brown",(0.10,0.045,0.022),0.22)
pupil=mat("Pupil_Black",(0.006,0.004,0.003),0.16)
silver=mat("Hair_Ornament_Silver",(0.62,0.66,0.72),0.22,0,0.78)
lip=mat("Lips_Rose_Nude",(0.48,0.19,0.18),0.34)
nostril=mat("Nostril_Shadow",(0.25,0.11,0.09),0.65)
blush=mat("Soft_Peach_Blush",(0.78,0.32,0.27),0.7)

# V8 procedural skin microtexture: subtle pores and roughness variation.
skin_bs=skin.node_tree.nodes.get("Principled BSDF")
skin_nodes=skin.node_tree.nodes
skin_links=skin.node_tree.links
skin_tex=skin_nodes.new("ShaderNodeTexNoise")
skin_tex.inputs["Scale"].default_value=185.0
skin_tex.inputs["Detail"].default_value=2.0
skin_tex.inputs["Roughness"].default_value=0.72
skin_bump=skin_nodes.new("ShaderNodeBump")
skin_bump.inputs["Strength"].default_value=0.12
skin_bump.inputs["Distance"].default_value=0.012
skin_links.new(skin_tex.outputs["Fac"],skin_bump.inputs["Height"])
skin_links.new(skin_bump.outputs["Normal"],skin_bs.inputs["Normal"])
skin_rough=skin_nodes.new("ShaderNodeMapRange")
skin_rough.inputs["From Min"].default_value=0.15
skin_rough.inputs["From Max"].default_value=0.85
skin_rough.inputs["To Min"].default_value=0.34
skin_rough.inputs["To Max"].default_value=0.52
skin_links.new(skin_tex.outputs["Fac"],skin_rough.inputs["Value"])
skin_links.new(skin_rough.outputs["Result"],skin_bs.inputs["Roughness"])

def uv(name, loc, scale, material, seg=40, rings=28):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=rings, location=loc)
    o=bpy.context.object; o.name=name; o.scale=scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.data.materials.append(material)
    for p in o.data.polygons: p.use_smooth=True
    return o

def capsule(name,a,b,r,material):
    a,b=Vector(a),Vector(b); d=b-a
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=r, depth=d.length, location=(a+b)/2)
    o=bpy.context.object; o.name=name; o.rotation_mode='QUATERNION'; o.rotation_quaternion=d.to_track_quat('Z','Y')
    o.data.materials.append(material)
    bevel=o.modifiers.new("Soft_edges","BEVEL"); bevel.width=r*0.42; bevel.segments=4
    o.modifiers.new("Weighted_normals","WEIGHTED_NORMAL")
    return o

def curve(name, points, bevel, material):
    c=bpy.data.curves.new(name,"CURVE"); c.dimensions='3D'; c.resolution_u=16
    c.bevel_depth=bevel; c.bevel_resolution=4
    s=c.splines.new('BEZIER'); s.bezier_points.add(len(points)-1)
    for p,co in zip(s.bezier_points,points):
        p.co=co; p.handle_left_type='AUTO'; p.handle_right_type='AUTO'
    o=bpy.data.objects.new(name,c); bpy.context.collection.objects.link(o); o.data.materials.append(material)
    return o

# Body proportions retained as a base for the next rigging stage.
for x in (-0.105,0.105):
    capsule("Leg",(x,0,0.18),(x,0,1.48),0.085,cloth)
    uv("Shoe",(x,-0.045,0.10),(0.105,0.19,0.07),cloth)
uv("Pelvis",(0,0,1.58),(0.24,0.14,0.20),cloth)
uv("Torso",(0,0,2.02),(0.29,0.16,0.42),cloth)
uv("Shoulders",(0,0,2.31),(0.34,0.15,0.13),cloth)
capsule("Neck",(0,0,2.34),(0,0,2.60),0.075,skin)
for s in (-1,1):
    capsule("UpperArm",(s*0.30,0,2.28),(s*0.43,0,1.88),0.075,skin)
    capsule("Forearm",(s*0.43,0,1.88),(s*0.39,-0.015,1.55),0.060,skin)
    uv("Hand",(s*0.39,-0.015,1.48),(0.065,0.045,0.10),skin)

# V8 rounded head foundation: retain a closed, smooth UV surface and shape its silhouette.
head=uv("Head_Sculpt_V8",(0,-0.005,2.89),(0.218,0.185,0.292),skin,96,64)
for v in head.data.vertices:
    zn=v.co.z/0.292
    # Fuller cheek zone, gently tapered lower jaw and rounded chin.
    if zn < -0.12:
        v.co.x *= 0.88 + 0.12*((zn+1.0)/0.88)
    if -0.05 < zn < 0.42:
        v.co.x *= 1.035
    if v.co.y < 0 and zn < -0.35:
        v.co.y *= 1.04
for p in head.data.polygons: p.use_smooth=True

# Ears and cheek warmth.
for s in (-1,1):
    uv("Ear",(s*0.211,-0.006,2.87),(0.043,0.052,0.072),skin)
    uv("Cheek_Blush",(s*0.125,-0.151,2.835),(0.052,0.008,0.026),blush,32,20)

# Eye sockets, almond-shaped eyeballs, irises and sculpted eyelid arcs.
for s in (-1,1):
    x=s*0.078
    uv("Eye_Sclera",(x,-0.169,2.916),(0.054,0.027,0.032),white,48,32)
    uv("Iris",(x-s*0.002,-0.193,2.914),(0.022,0.012,0.024),iris,40,28)
    uv("Pupil",(x-s*0.002,-0.203,2.914),(0.010,0.006,0.014),pupil,32,20)
    uv("Eye_Catchlight",(x-0.007,-0.209,2.925),(0.005,0.003,0.006),white,20,12)
    curve("Upper_Eyelid",[(x-0.054,-0.183,2.914),(x-0.027,-0.194,2.936),(x,-0.197,2.941),(x+0.030,-0.191,2.934),(x+0.052,-0.181,2.912)],0.006,skin_light)
    curve("Lower_Eyelid",[(x-0.050,-0.181,2.908),(x-0.020,-0.190,2.891),(x+0.018,-0.190,2.890),(x+0.050,-0.180,2.906)],0.004,skin_light)
    curve("Natural_Straight_Brow",[(x-0.050,-0.177,2.972),(x-0.020,-0.185,2.980),(x+0.020,-0.183,2.978),(x+0.052,-0.173,2.965)],0.009,hair)

# Nose bridge, rounded tip, alae and subtle nostril shadows.
uv("Nose_Bridge",(0,-0.177,2.868),(0.026,0.036,0.072),skin,48,32)
uv("Nose_Tip",(0,-0.207,2.837),(0.039,0.035,0.030),skin,48,32)
for s in (-1,1):
    uv("Nose_Ala",(s*0.027,-0.195,2.835),(0.020,0.023,0.016),skin,32,20)
    uv("Nostril_Shadow",(s*0.018,-0.216,2.824),(0.008,0.004,0.004),nostril,20,12)

# Natural lips: cupid bow and fuller lower lip.
uv("Upper_Lip",(0,-0.184,2.790),(0.057,0.014,0.012),lip,48,24)
uv("Lower_Lip",(0,-0.185,2.775),(0.052,0.015,0.014),lip,48,24)
curve("Mouth_Line",[(-0.052,-0.198,2.787),(-0.025,-0.201,2.789),(0,-0.202,2.785),(0.025,-0.201,2.789),(0.052,-0.198,2.787)],0.0025,nostril)

# Hair cap, back volume, half-up ponytail, layered side locks and wispy fringe.
uv("Hair_Cap",(0,0.014,3.045),(0.222,0.190,0.165),hair,64,40)
uv("Back_Hair",(0,0.105,2.83),(0.218,0.115,0.305),hair,48,32)
uv("Half_Ponytail",(0,0.205,3.105),(0.112,0.125,0.245),hair,48,32)
for s in (-1,1):
    uv("Temple_Lock",(s*0.184,-0.075,2.88),(0.040,0.070,0.205),hair,32,24)
    curve("Hair_Lock_Strand",[(s*0.17,-0.145,3.00),(s*0.19,-0.145,2.91),(s*0.18,-0.13,2.80)],0.012,hair_hi)
# Separate curved fringe clumps, varied lengths for soft baby-hair bangs.
for i,x in enumerate((-0.145,-0.105,-0.065,-0.025,0.020,0.065,0.108,0.145)):
    z=3.035 - 0.018*(1-abs(x)/0.15)
    curve("Wispy_Fringe",[(x*0.82,-0.145,3.105),(x,-0.188,z+0.015),(x*0.96,-0.183,z-0.060-(0.012 if i%2 else 0))],0.018 if i%2 else 0.021,hair)
# Fine hair strands: layered curves catch highlights and break up the smooth hair cap.
for side in (-1,1):
    for k in range(7):
        x=side*(0.035+0.018*k)
        curve("Fine_Hair_Strands",[(x,0.105,3.15),(x*1.25,0.145,3.02),(x*1.20,0.17,2.86),(x*0.95,0.16,2.68)],0.0035 if k%2 else 0.0045,hair_hi)
# Silver long barrette.
capsule("Silver_Hair_Pin",(-0.105,-0.174,3.105),(0.105,-0.174,3.105),0.009,silver)

# V8 basic character armature. Current mesh pieces are rigidly bone-parented;
# this provides pose control but is not yet smooth deformation/production skinning.
bpy.ops.object.armature_add(enter_editmode=True, location=(0,0,0))
arm=bpy.context.object
arm.name="Character_Rig_V8"
arm.data.name="Character_Skeleton_V8"
eb=arm.data.edit_bones
root=eb[0]; root.name="root"; root.head=(0,0,0); root.tail=(0,0,0.35)
def bone(name, head_pos, tail_pos, parent="root"):
    b=eb.new(name); b.head=head_pos; b.tail=tail_pos
    if parent: b.parent=eb[parent]
    return b
bone("pelvis",(0,0,1.42),(0,0,1.72))
bone("spine",(0,0,1.72),(0,0,2.08),"pelvis")
bone("chest",(0,0,2.08),(0,0,2.36),"spine")
bone("neck",(0,0,2.36),(0,0,2.62),"chest")
bone("head",(0,0,2.62),(0,0,3.12),"neck")
# Facial controls: separate eye pivots and a jaw pivot for basic expression blocking.
bone("eye.L",(-0.078,-0.17,2.916),(-0.078,-0.17,2.99),"head")
bone("eye.R",(0.078,-0.17,2.916),(0.078,-0.17,2.99),"head")
bone("jaw",(0,-0.12,2.80),(0,-0.12,2.94),"head")
for side,label in [(-1,"L"),(1,"R")]:
    bone("upper_arm."+label,(side*0.27,0,2.30),(side*0.43,0,1.90),"chest")
    bone("forearm."+label,(side*0.43,0,1.90),(side*0.39,0,1.56),"upper_arm."+label)
    bone("hand."+label,(side*0.39,0,1.56),(side*0.39,-0.02,1.40),"forearm."+label)
    bone("thigh."+label,(side*0.105,0,1.52),(side*0.105,0,0.82),"pelvis")
    bone("shin."+label,(side*0.105,0,0.82),(side*0.105,0,0.18),"thigh."+label)
    bone("foot."+label,(side*0.105,0,0.18),(side*0.105,-0.18,0.10),"shin."+label)
bpy.ops.object.mode_set(mode='OBJECT')

# Preserve each part's world transform while attaching it to the matching rig bone.
for obj in list(bpy.context.scene.objects):
    if obj == arm or obj.type not in {'MESH','CURVE'}:
        continue
    n=obj.name.lower()
    bone_name="head"
    if any(k in n for k in ("eye_","iris","pupil")):
        bone_name="eye.L" if obj.location.x < 0 else "eye.R"
    elif any(k in n for k in ("lip","mouth_line")):
        bone_name="jaw"
    if any(k in n for k in ("leg","shoe")):
        bone_name="thigh.L" if obj.location.x < 0 else "thigh.R"
    elif "upperarm" in n:
        bone_name="upper_arm.L" if obj.location.x < 0 else "upper_arm.R"
    elif "forearm" in n:
        bone_name="forearm.L" if obj.location.x < 0 else "forearm.R"
    elif "hand" in n:
        bone_name="hand.L" if obj.location.x < 0 else "hand.R"
    elif any(k in n for k in ("torso","shoulder")):
        bone_name="chest"
    elif "pelvis" in n:
        bone_name="pelvis"
    elif "neck" in n:
        bone_name="neck"
    world=obj.matrix_world.copy()
    obj.parent=arm
    obj.parent_type='BONE'
    obj.parent_bone=bone_name
    obj.matrix_world=world

# A simple reusable idle breathing action on the chest bone.
arm.animation_data_create()
action=bpy.data.actions.new("V8_Idle_Breathing")
arm.animation_data.action=action
pb=arm.pose.bones["chest"]
pb.rotation_mode='XYZ'
pb.keyframe_insert(data_path="rotation_euler",frame=1,group="chest")
pb.rotation_euler.x=math.radians(1.2)
pb.keyframe_insert(data_path="rotation_euler",frame=24,group="chest")
pb.rotation_euler.x=0
pb.keyframe_insert(data_path="rotation_euler",frame=48,group="chest")
# V8 facial test action: eyelid-area blink controls and jaw opening block.
face_action=bpy.data.actions.new("V8_Facial_Blink_and_Jaw_Test")
arm.animation_data.action=face_action
for side in ("L","R"):
    eye=arm.pose.bones["eye."+side]
    eye.rotation_mode='XYZ'
    eye.scale=(1,1,1)
    eye.keyframe_insert(data_path="scale",frame=1,group="eye."+side)
    eye.scale=(1,1,0.08)
    eye.keyframe_insert(data_path="scale",frame=7,group="eye."+side)
    eye.scale=(1,1,1)
    eye.keyframe_insert(data_path="scale",frame=11,group="eye."+side)
jaw=arm.pose.bones["jaw"]
jaw.rotation_mode='XYZ'
jaw.rotation_euler=(0,0,0)
jaw.keyframe_insert(data_path="rotation_euler",frame=1,group="jaw")
jaw.rotation_euler.x=math.radians(9)
jaw.keyframe_insert(data_path="rotation_euler",frame=18,group="jaw")
jaw.rotation_euler.x=0
jaw.keyframe_insert(data_path="rotation_euler",frame=30,group="jaw")
scene=bpy.context.scene
scene.frame_start=1; scene.frame_end=48
scene.render.fps=24

# Camera and soft studio lighting.
bpy.ops.object.camera_add(location=(4.4,-7.8,3.15))
cam=bpy.context.object; cam.name="Camera"; cam.data.lens=55
cam.rotation_euler=(Vector((0,0,1.62))-cam.location).to_track_quat('-Z','Y').to_euler()
bpy.context.scene.camera=cam
for loc,power,size in [((-3,-4,5),950,4),((3,1,4),700,3),((0,3,2.5),550,2)]:
    bpy.ops.object.light_add(type='AREA', location=loc)
    l=bpy.context.object; l.data.energy=power; l.data.shape='DISK'; l.data.size=size
    l.rotation_euler=(Vector((0,0,1.8))-l.location).to_track_quat('-Z','Y').to_euler()
scene=bpy.context.scene
scene.render.engine='BLENDER_EEVEE'
scene.render.resolution_x=1080; scene.render.resolution_y=1350; scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
scene.world.color=(0.12,0.12,0.12)
bpy.ops.object.select_all(action='DESELECT')
for o in scene.objects:
    if o.type in {'MESH','CURVE','ARMATURE'}: o.select_set(True)
bpy.context.view_layer.objects.active=arm
os.makedirs("output",exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath("output/east_asian_character_v8.blend"))
bpy.ops.export_scene.fbx(filepath=os.path.abspath("output/east_asian_character_v8.fbx"), use_selection=True, apply_unit_scale=True, bake_space_transform=False)
print("BUILD_COMPLETE: v8 blend and fbx with procedural skin and hair detail")
