import sys; sys.path.insert(0,"/home/hatch/workspace/storyloom-rea")
import numpy as np
from storyloom_rea.core import peaks,easing_width,recipes
def test_peaks():
    t=np.arange(0,5,0.1); v=np.zeros_like(t); v[10]=5; v[30]=6
    assert peaks(t,v,1)==[10,30]
def test_easing():
    t=np.arange(0,2,0.1); v=np.array([0,0,2,4,2,0,0]+[0]*13,dtype=float)
    assert easing_width(t,v,3)>0
def test_recipes():
    r={"cuts_per_min":1,"events_per_min":20,"word_sync":{"within_0_3_pct":96},"max_still_s":0.5,"palette":[{"share":0.6}],"hook":{"events_first_6s":2}}
    assert len(recipes(r))==6
