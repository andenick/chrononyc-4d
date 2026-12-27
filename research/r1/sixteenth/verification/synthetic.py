"""Analytic, source-independent probes. Run before rendering any supplied frames."""
import math
from rays import *

def camera(ortho=False):
    return dict(eye=[0,0,10],target=[0,0,0],up=[0,1,0],hfov=0 if ortho else 55,width=72)

def quad(z,radius=4,x=0):
    a=np.array([[x-radius,-radius,z],[x-radius,radius,z],[x+radius,radius,z],[x+radius,-radius,z]])
    return a[[[0,1,2],[0,2,3]]]

def checks():
    t=[(197121,quad(0)),(999,quad(2,2)[:,::-1])]
    one,two=render(camera(True),t)
    assert one.shape==(480,720) and np.max(two)==10000
    assert (one==197121).sum()==4800 and (one==999).sum()==1600
    assert np.all(two[one==999]==8000) and np.all(two[one==197121]==10000)
    ids,z=render(camera(),t)
    f=360/math.tan(math.radians(27.5))
    assert z[240,360]==8000 and z[240,600]==10000 and z[240,660]==0
    assert (ids==999).sum()==(round(f*.25)*2)**2
    assert np.all(z[ids==999]==8000) and np.all(z[ids==197121]==10000)
    # The tilted plane is z=x, so depth is 10/(1+u).
    tilt=quad(0)
    tilt[:,:,2]=tilt[:,:,0]
    ids,z=render(camera(),[(9,tilt)])
    for x in (310,360,445):
        assert ids[240,x]==9 and z[240,x]==round(10000/(1+(x+.5-360)/f))
    # A cross-plane triangle has one vertex behind the eye.
    cross=np.array([[[-6,-3,0],[6,-3,0],[0,3,12]]])
    pid,pz=render(camera(),[(10,cross)])
    assert pid[240,360]==10 and pz[240,360]==round(4000/(1-1/f))
    assert not render(camera(),[(11,quad(11))])[0].any()
    # A roof with a hole must preserve the void through all faces.
    prism=dict(parts=[[[[-4,-4],[4,-4],[4,4],[-4,4],[-4,-4]],
                        [[-1,-1],[-1,1],[1,1],[1,-1],[-1,-1]]]],height=3)
    actual,z=render(camera(True),[(71,extrude(prism))])
    assert (actual==71).sum()==6000 and not actual[240,360] and not z[240,360]
    assert np.all(z[actual==71]==7000)
    assert unpack(np.array([[[1,2,3]]],dtype=np.uint8)).item()==66051
    print('PASS ortho, perspective, opposite windings, occlusion, sloped depth, clipping, hole, byte order')

if __name__=='__main__':checks()
