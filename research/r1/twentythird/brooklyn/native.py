from locate import *
from PIL import ImageDraw

tiles=scratch/'r1b/tiles'
pins={(r['x'],r['y']):r for r in read(tiles/'receipts.json')['tiles'] if r['year']==1924}
def native_uv(q):
    return np.array([1,-1])*(a+(q-xy0)*(b-a)/(xy1-xy0))*256*(2**18)/(2*np.pi*6378137)+2**25-.5
def tile_cut(num):
    q=native_uv(points[num])
    x0,y0=np.rint(q).astype(int)-32
    crop=Image.new('RGB',(65,65))
    used={}
    for tx in range(x0//256,(x0+64)//256+1):
        for ty in range(y0//256,(y0+64)//256+1):
            pin=pins[tx,ty]
            path=tiles/'1924'/f'{tx}_{ty}.tile'
            assert sha(path)==pin['sha256']
            used[path.name]=pin['sha256']
            crop.paste(Image.open(path),(tx*256-x0,ty*256-y0))
    return crop,[int(x0),int(y0)],used
if __name__=='__main__':
    for num in ['1648','1454','1509','1463','70']:
        im,origin,used=tile_cut(num)
        print(num,origin,used.keys())
        big=im.resize((780,780),Image.Resampling.NEAREST)
        dr=ImageDraw.Draw(big)
        for i in range(0,65,5):
            dr.text((i*12,0),str(i),fill='yellow',stroke_width=1,stroke_fill='black')
            dr.text((0,i*12),str(i),fill='yellow',stroke_width=1,stroke_fill='black')
            for j in range(0,65,5):dr.point((i*12+6,j*12+6),'yellow')
        big.save(src/('n'+num+'.png'))
