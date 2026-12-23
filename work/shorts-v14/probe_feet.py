# run inside scene module context: import blender_scene_v14 as scene, measure DEF feet world during walks/stands
import sys,os,math
sys.path.insert(0,r"F:\AI-PROJECTS\longform-explainer\work\shorts-v14")
os.environ['STORYLOOM_PROFILE']='lean'
import blender_scene_v14 as bs
import bpy
v=bs.V7(r"F:\AI-PROJECTS\longform-explainer\work\wifi-sensing-v5\human3d")
def feet(t):
    f=max(1,int(round(t*30))+1); v.sc.frame_set(f); v.apply(t); bpy.context.view_layer.update()
    name,bx,by,rz,seg=v.body_state(t); rig=v.people[name]['rig']
    out={}
    for s in 'LR':
        pb=rig.pose.bones[f'DEF-foot.{s}']; out[s]=tuple(rig.matrix_world@pb.head)
        pb2=rig.pose.bones[f'DEF-toe.{s}']; out['toe'+s]=tuple(rig.matrix_world@pb2.head)
    out['rig']=tuple(rig.location); out['name']=name
    return out
for seg in bs.core.WALK_SEGMENTS:
    print("SEG",seg)
    prev=None
    for i in range(0,int((seg[2]-seg[1])*30)+1,3):
        t=seg[1]+i/30; m=feet(t)
        print(f" t={t:.2f} L={tuple(round(x,3) for x in m['L'])} R={tuple(round(x,3) for x in m['R'])} toeL={tuple(round(x,3) for x in m['toeL'])} toeR={tuple(round(x,3) for x in m['toeR'])}")
for t in [5,11,20,30,60,100,108]:
    print("STAND",t,feet(t))
