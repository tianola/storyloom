import bpy,sys,math
sys.path.insert(0,r"F:\AI-PROJECTS\longform-explainer\tools\blender\models")
import human3d
from mathutils import Quaternion,Vector
def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    inst=human3d.instance('student',r"F:\AI-PROJECTS\longform-explainer\work\wifi-sensing-v5\human3d",'probe',bpy.context.scene.collection,variant=1)
    human3d.set_pose(inst,'stand',1)
    bpy.context.view_layer.update()
    return inst
def measure(inst):
    rig=inst['rig']; bpy.context.view_layer.update()
    out={}
    for n in ['DEF-head','head','neck','chest','hips','DEF-hand.L','DEF-hand.R','DEF-foot.L','DEF-foot.R','DEF-upper_arm.L','DEF-forearm.L']:
        pb=rig.pose.bones.get(n)
        if pb: out[n]=tuple(round(x,3) for x in (rig.matrix_world@pb.head))
    # face dir: head tail-head? use eye midpoint - head head
    return out
base_inst=build(); base=measure(base_inst); print("BASE",base)
for bone in ['head','neck','chest','hips','torso','upper_arm_fk.R','forearm_fk.R','hand_fk.R','shoulder.R','spine_fk.002']:
    for ax in range(3):
        inst=build(); rig=inst['rig']; pb=rig.pose.bones[bone]
        q=Quaternion((math.cos(math.radians(10)),)+tuple(math.sin(math.radians(10)) if i==ax else 0 for i in range(3)))
        pb.rotation_quaternion=pb.rotation_quaternion@q
        m=measure(inst)
        d={k:tuple(round(m[k][i]-base[k][i],3) for i in range(3)) for k in m if any(abs(m[k][i]-base[k][i])>0.004 for i in range(3))}
        print("DELTA",bone,"axis",ax,d)
# IK stand feet
for ik in (1.0,0.0):
    inst=build(); rig=inst['rig']
    for s in 'LR':
        rig.pose.bones[f'thigh_parent.{s}']['IK_FK']=ik
        rig.pose.bones[f'foot_ik.{s}'].location=(0,0,0)
    print("IK",ik,measure(inst))
    # hips/torso loc shift x 0.04
    for bn in ['torso','hips','root']:
        inst=build(); rig=inst['rig']
        for s in 'LR': rig.pose.bones[f'thigh_parent.{s}']['IK_FK']=0.0
        pb=rig.pose.bones.get(bn)
        if pb: pb.location=(0.04,0,-0.02); print("SHIFT",bn,measure(inst))
