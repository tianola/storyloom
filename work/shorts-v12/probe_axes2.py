import bpy,sys,math
sys.path.insert(0,r"F:\AI-PROJECTS\longform-explainer\tools\blender\models")
import human3d
from mathutils import Quaternion
def build():
    bpy.ops.wm.read_factory_settings(use_empty=True); human3d.reset()
    inst=human3d.instance('student',r"F:\AI-PROJECTS\longform-explainer\work\wifi-sensing-v5\human3d",'probe',bpy.context.scene.collection,variant=1)
    human3d.set_pose(inst,'stand',1)
    bpy.context.scene.frame_set(1); bpy.context.view_layer.update()
    # freeze evaluated pose, drop animation so deltas stick
    rig=inst['rig']
    saved={pb.name:tuple(pb.rotation_quaternion) for pb in rig.pose.bones}
    locs={pb.name:tuple(pb.location) for pb in rig.pose.bones}
    rig.animation_data_clear()
    for pb in rig.pose.bones:
        pb.rotation_mode='QUATERNION'; pb.rotation_quaternion=saved[pb.name]; pb.location=locs[pb.name]
    bpy.context.view_layer.update()
    return inst
def measure(inst):
    rig=inst['rig']; bpy.context.view_layer.update(); out={}
    for n in ['head','neck','chest','hips','DEF-hand.L','DEF-hand.R','DEF-foot.L','DEF-foot.R','eye.L','DEF-eye.L']:
        pb=rig.pose.bones.get(n)
        if pb: out[n]=tuple(round(x,3) for x in (rig.matrix_world@pb.head))
    return out
base=measure(build()); print("BASE",base)
for bone in ['head','neck','chest','hips','torso','upper_arm_fk.R','forearm_fk.R','hand_fk.R','shoulder.R','spine_fk.002','upper_arm_fk.L']:
    for ax in range(3):
        inst=build(); pb=inst['rig'].pose.bones[bone]
        q=Quaternion((math.cos(math.radians(10)),)+tuple(math.sin(math.radians(10)) if i==ax else 0 for i in range(3)))
        pb.rotation_quaternion=Quaternion(pb.rotation_quaternion)@q
        m=measure(inst)
        d={k:tuple(round(m[k][i]-base[k][i],3) for i in range(3)) for k in m if any(abs(m[k][i]-base[k][i])>0.005 for i in range(3))}
        print("DELTA",bone,"axis",ax,d)
for ik in (1.0,0.0):
    inst=build(); rig=inst['rig']
    for s in 'LR':
        rig.pose.bones[f'thigh_parent.{s}']['IK_FK']=ik
        rig.pose.bones[f'foot_ik.{s}'].location=(0,0,0)
    print("IK",ik,measure(inst))
for bn in ['torso','hips','root','chest']:
    inst=build(); rig=inst['rig']
    for s in 'LR': rig.pose.bones[f'thigh_parent.{s}']['IK_FK']=0.0
    pb=rig.pose.bones.get(bn); pb.location=(0.04,0,-0.02)
    print("SHIFT",bn,measure(inst))
# eye target offset
inst=build(); rig=inst['rig']
for s in 'LR': rig.pose.bones[f'eye.{s}'].location=(0.03,0,0.02)
print("EYE",measure(inst))
