"""Private visual stencils at the R1J 2024 crop. Red recipe, cyan alternative."""
from poses import *
import cv2


def run(root,out):
    assert not out.resolve().is_relative_to(HERE.parents[3])
    out.mkdir(parents=True,exist_ok=True)
    for slug in C:
        d=read(root/'review'/slug/'scene.json')
        file=root/d['images']['2024']['path']
        assert digest(file)==d['images']['2024']['sha256']
        raster=cv2.imread(str(file))
        x,y,e,n=d['box']
        if slug=='eastern_pkwy':
            i,j=np.indices((920,620))
            xx=((j-310)/4-118.806-x)*raster.shape[1]/(e-x)-.5
            yy=(n-((460-i)/4-55.94))*raster.shape[0]/(n-y)-.5
            crop=cv2.remap(raster,xx.astype('f'),yy.astype('f'),cv2.INTER_LINEAR)
            for version,color in [('a',(150,90,255)),('c',(200,220,10))]:
                for key in ['eye','reverse']:
                    a=read(HERE/'witness.json')[version]['3347227'][key]
                    pt=(int(310+(a[0]+118.806)*4),int(460-(a[1]+55.94)*4))
                    cv2.circle(crop,pt,10,color,2)
                    cv2.arrowedLine(crop,pt,(310,460),color,1,tipLength=.06)
            cv2.imwrite(str(out/'arch-compare.jpg'),crop)
        for q,orig in zip(read(HERE/'poses.json')[slug],read(HERE/'rejected.json')[slug]):
            eye=np.array(q['eye'][:2])
            target=np.array(q['target'][:2])
            ctr=(target+eye)/2
            px=lambda xy:tuple(np.int32((np.array(xy[:2])-ctr)*[4,-4]+285))
            i,j=np.indices((570,570))
            xx=((j-285)/4+ctr[0]-x)*raster.shape[1]/(e-x)-.5
            yy=(n-ctr[1]+(i-285)/4)*raster.shape[0]/(n-y)-.5
            crop=cv2.remap(raster,xx.astype('f'),yy.astype('f'),cv2.INTER_LINEAR)
            for pose,color in [(orig,(80,70,242)),(q,(230,238,55))]:
                a,b=px(pose['eye']),px(pose['target'])
                cv2.circle(crop,a,9,color,2)
                cv2.arrowedLine(crop,a,b,color,1,tipLength=.06)
            cv2.putText(crop,q['bin']+' '+q['surface'],(10,26),0,.64,(255,255,255),2)
            cv2.imwrite(str(out/(q['bin']+'-surface.jpg')),crop)


if __name__=='__main__':run(*map(Path,sys.argv[1:]))
