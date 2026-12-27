"""Pair oblique captures with projected low-resolution city imagery, preserving failed rows."""
from r1z_ground import project,Path,np,Image,pin,read,map_coordinates,csv,sys
from scipy.spatial import cKDTree
from io import BytesIO
from base64 import b64encode
from html import escape

ROOT=Path(__file__).resolve().parents[1]/'research/r1/twentysixth'
HEAD="""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src data:; style-src 'unsafe-inline'">
<title>ChronoNYC · Scene clocks and source dates</title>
<style>
body{overflow-wrap:anywhere;background:#0a1820;color:#eef6fa;max-width:1300px;margin:auto;padding:18px;font:16px/1.55 system-ui}
p{max-width:85ch}h1,h2,h3{margin:.25em 0;line-height:1.2}h1{font-size:clamp(30px,5vw,56px)}
a,b{color:#7de4d2}strong{color:#ffce72}a{display:inline-block;padding:9px 20px 9px 0}
section{border-top:1px solid #456071;padding:22px 0}
div{display:grid;grid-template-columns:1fr 1fr;gap:14px}
figure{margin:0;min-width:0}figcaption{font-weight:600;padding:6px 0}img{width:100%;height:auto;border-radius:6px}
@media(max-width:700px){div{grid-template-columns:1fr}}
</style><header id="top"><b>CHRONONYC 4D &nbsp; / &nbsp; PRIVATE CHECK &nbsp; / &nbsp; R1 OPEN</b>
<h1>What year is the ground?</h1>
<p>The clock sets the model date. The ground can come from another year entirely. Compare the 1940 and 1977 Bronx scenes. Both use 1951 imagery.</p>
<p>Left or above, NYC OTI aerial samples projected through the measured terrain and camera. Right or below, the same region of the WebGL screenshot. The projection covers the ground under the buildings. Snow, roofs, synthetic detail and shading can obscure it in the app.</p>
<p>The score compares grayscale samples with shifted, vertically flipped and other-year controls. It measures source agreement, without certifying ground alignment or historical accuracy.</p>
<a href="#prior">Inverted fallback</a><a href="#BX1940">Charlotte Street</a><a href="#BK1856">Eastern Parkway</a><a href="#BK2026">Winter challenge</a>
</header>"""


def frame(im,caption):
    stream=BytesIO()
    im.save(stream,format='JPEG',quality=90)
    src=b64encode(stream.getvalue()).decode()
    return f'<figure><figcaption>{caption}</figcaption><img alt="{caption}" src="data:image/jpeg;base64,{src}"></figure>'


def pair(full,folder,area,key,event):
    u,v,r,c=project(full,area,event)
    shot=folder/(key+'.jpg')
    assert pin(shot)==event['sha256']
    year=event['image']
    primary=full/'orthos'/f'{area}_{year}.png'
    image=np.asarray(Image.open(primary).convert('RGB'))
    layers=read(full/'maps'/area/'maps_manifest.json')['layers']
    mat=next(l for l in layers if l['year']==year).get('registration')
    if mat and key!='fallback':
        x,y=np.array(mat['inverse_affine_px'])@np.stack([u*1024-.5,v*1024-.5,np.ones_like(u)])
        u,v=(x+.5)/1024,(y+.5)/1024
    samples=np.stack([map_coordinates(layer,(v*image.shape[0]-.5,u*image.shape[1]-.5),
                 order=1,mode='nearest') for layer in image.transpose(2,0,1)],axis=-1)
    left,top=round(event['left'])+18,round(event['top'])+180
    right,bottom=round(event['left']+event['width'])-18,round(event['top']+event['height'])-133
    yy,xx=np.mgrid[top:bottom,left:right]
    distances,ix=cKDTree(np.stack([r,c],axis=1)).query(np.stack([yy,xx],axis=-1))
    ref=samples[ix]
    ref[distances>12]=[10,24,32]
    return Image.fromarray(ref),Image.open(shot).crop((left,top,right,bottom))


def build(full,scratch,out):
    body=[HEAD]
    for stage in ['prior','b']:
        report=read(scratch/stage/'pilot/report.json')
        with (ROOT/(stage+'.csv')).open() as f:metrics={r['frame']:r for r in csv.DictReader(f)}
        keys=['fallback'] if stage=='prior' else ['fallback']+[k for k in metrics if k.startswith(('BX','BK'))]
        for k in keys:
            e=report['events'][k]
            r=metrics[k]
            slug='eastern_pkwy' if k.startswith('BK') else 'charlotte_st'
            name='Eastern Parkway' if k.startswith('BK') else 'Charlotte Street'
            ref,observed=pair(full,scratch/stage/'pilot',slug,k,e)
            title=f"{name} · scene {e['year']} / aerial {e['image']}"
            if k=='fallback':title+=(' · original failure' if stage=='prior' else ' · repaired fallback')
            anchor='prior' if stage=='prior' else k
            best=max(float(r[t]) for t in ('shift','wrong','flip'))
            status='<b>Source leads</b>' if r['passed']=='True' else '<strong>Control leads</strong>'
            body.append(f'<section id="{anchor}"><h2>{title}</h2><div>'+frame(ref,'Projected city source')+frame(observed,'Captured viewer')+
                f'</div><p>{status} · fixed {r["fixed"]} · flipped {r["flip"]} · strongest control {best:.5f}</p>')
            if anchor=='prior':body.append('<p>The city image was upside down after one compressed texture failed. The repaired version below keeps both channels on the same image.</p>')
            if k in ('BK2026','BK1996'):body.append('<p>Keep this result open. The screen has strong winter shading and a large foreground building. See the separate paired test in Evidence.</p>')
            body.append('<a href="#top">Back to start</a></section>')
    body.append("""<footer>NYC OTI, CC BY 4.0 · https://creativecommons.org/licenses/by/4.0/ · 768 px local mosaics, resampled and projected. The normal app uses higher resolution layers. The two early layers use the recorded curb transforms except in the fallback trial. The illustration assigns each screen pixel its nearest projected sample within 12 px. Scores use the samples directly. No registration fit was performed. Terrain incorporates a NOAA 2017 elevation product and model adjustments. All releases held.</footer></html>""")
    out.write_text(''.join(body))
    print(out.stat().st_size,pin(out))


if __name__=='__main__':build(*map(Path,sys.argv[1:]))
