import bpy,sys,math
sys.path.insert(0,r"F:\AI-PROJECTS\longform-explainer\tools\blender\models")
import human3d
from mathutils import Euler,Quaternion
def build():
    bpy.ops.wm.read_factory_settings(use_empty=True); human3d.reset()
    inst=human3d.instance('student',r"F:\AI-PROJECTS\longform-explainer\work\wifi-sensing-v5\human3d",'probe',bpy.context.scene.collection,variant=1)
    human3d.set_pose(inst,'stand',1); bpy.context.scene.frame_set(1); bpy.context.view_layer.update()
    rig=inst['rig']; saved={pb.name:tuple(pb.rotation_quaternion) for pb in rig.pose.bones}
    rig.animation_data_clear()
    for pb in rig.pose.bones: pb.rotation_mode='QUATERNION'; pb.rotation_quaternion=saved[pb.name]
    return inst,saved
for raise_,elbow,spread in [(0,130,-35),(10,130,-30),(-10,120,-30),(20,110,-35),(0,100,-45),(15,85,-45)]:
    inst,saved=build(); rig=inst['rig']
    for bone,e in [('upper_arm_fk.R',(raise_,0,-spread)),('forearm_fk.R',(elbow,0,-spread*0.3)),('shoulder.R',(raise_*0.18,0,-spread*0.25))]:
        pb=rig.pose.bones[bone]
        pb.rotation_quaternion=Quaternion(saved[bone])@Euler(tuple(math.radians(a) for a in e),'XYZ').to_quaternion()
    bpy.context.view_layer.update()
    hand=rig.matrix_world@rig.pose.bones['DEF-hand.R'].head
    print("HAND",raise_,elbow,spread,tuple(round(x,3) for x in hand))
