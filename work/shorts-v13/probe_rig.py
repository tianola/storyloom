import bpy,sys,json
sys.path.insert(0,r"F:\AI-PROJECTS\longform-explainer\tools\blender\models")
import human3d
bpy.ops.wm.read_factory_settings(use_empty=True)
inst=human3d.instance('student',r"F:\AI-PROJECTS\longform-explainer\work\wifi-sensing-v5\human3d",'probe',bpy.context.scene.collection,variant=1)
rig=inst['rig']
print("POSES",sorted(inst['poses'].keys()))
for k,v in inst['poses'].items(): print("POSE",k,sorted(v.keys()))
print("BONES",[b.name for b in rig.pose.bones])
w=inst['walk']
print("WALK",w.name if w else None, w.frame_range[:] if w else None)
if w:
    for fc in w.fcurves:
        print("FC",fc.data_path,fc.array_index,len(fc.keyframe_points),
              [round(k.co[0],1) for k in fc.keyframe_points][:40])
print("PARTS",[(p.name,p.type) for p in inst['parts']])
sk=inst['body'].data.shape_keys
print("SHAPEKEYS",[k.name for k in sk.key_blocks] if sk else None)
# rest heads of key bones
for n in ['torso','hips','spine','chest','neck','head','upper_arm_fk.L','upper_arm_fk.R','forearm_fk.L','forearm_fk.R','hand_fk.L','hand_fk.R','thigh_fk.L','thigh_fk.R','shin_fk.L','shin_fk.R','foot_fk.L','foot_fk.R','foot_ik.L','foot_ik.R','eye.L','eye.R','shoulder.L','shoulder.R','clavicle.L','clavicle.R']:
    pb=rig.pose.bones.get(n)
    if pb: print("BONE",n,"head",tuple(round(x,3) for x in pb.head),"tail",tuple(round(x,3) for x in pb.tail),"parent",pb.parent.name if pb.parent else None)
