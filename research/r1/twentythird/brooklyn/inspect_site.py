from locate import *

sites=['1648','1454','1509','70','854','990']
out=Image.new('RGB',(6*244,4*244))
for row,year in enumerate(['1924','1951','1996','2024']):
    path=web/(year+'.webp')
    assert sha(path)==scene['images'][year]['sha256']
    im=Image.open(path)
    for col,k in enumerate(sites):
        i,j=np.round(px(points[k])).astype(int)
        if row==0:print(k,i-20,j-20)
        box=i-20,j-20,i+21,j+21
        out.paste(im.crop(box).resize((242,242),Image.Resampling.NEAREST),(col*244,row*244))
out.save(src/'atlas.png')
# Secondary roof exclusions, with centers held at the inventory.
other=Image.new('RGB',(1080,720))
for i,y in enumerate(['1924','1951','2024']):
    for j,(u,v) in enumerate([(354,692),(746,484)]):
        tile=Image.open(web/(y+'.webp')).crop((u-60,v-60,u+60,v+60))
        other.paste(tile.resize((360,360)),(360*i,360*j))
other.save(src/'other.png')
