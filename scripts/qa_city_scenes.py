"""Capture the reader's three actual canvases for every NTA and year, offline."""
import argparse
from base64 import b64decode
from io import BytesIO
import json
from pathlib import Path
import shutil

from PIL import Image, ImageFont, ImageDraw
from playwright.sync_api import sync_playwright

from city_frames import digest, read, REG, private_root, YEARS
from city_review_index import entries
from qa_city_compare import serve

# Capture WebGL synchronously before the browser discards the default drawing buffer.
# These are the canvas pixels without the surrounding controls. Keep warnings in the log.
CAPTURE = """async ({code,years,side})=>{
 const $=id=>document.getElementById(id), s=$('stage').dataset;
 const ready=async()=>{
   const start=performance.now();
   while(s.ready==='no'&&performance.now()-start<15000)await new Promise(done=>setTimeout(done,5));
   if(s.area!==code||s.ready!=='yes')throw Error('Unavailable '+code)
 };
 const select=(id,val)=>{$(id).value=val;$(id).dispatchEvent(new Event('change'))};
 $('photo').click();select('place',code);await ready();
 select('scope','dated');
 const canvas=document.createElement('canvas');
 canvas.width=side*3;canvas.height=side;
 const c=canvas.getContext('2d',{alpha:false,willReadFrequently:true});
 c.imageSmoothingQuality='high';
 const capture=(mode,offset)=>{
    $(mode).click();
    const el=$(mode==='orbit'?'webgl':'map');
    if(el.hidden||s.mode!==mode||$(mode).getAttribute('aria-pressed')!=='true')throw Error(code+' '+mode);
    c.fillStyle='#203835';c.fillRect(offset*side,0,side,side);
    c.drawImage(el,offset*side,0,side,side)
 };
 const result=[];
 for(const y of years){
   $('photo').click();$('y'+y).click();await ready();
   if(Number(s.year)!==y||$('scope').value!=='dated')throw Error('Year or scope '+code);
   capture('photo',0);capture('plan',1);capture('orbit',2);
   const calls=Number(s.calls), volumes=Number(s.volumes);
   if(calls!==(volumes>0?2:1)||Number(s.zoom)!==.735)throw Error('Orbit '+code+' '+y);
   result.push({year:y,outlines:Number(s.count),volumes,calls,warning:$('message').textContent,
      azimuth:Number(s.azimuth),zoom:Number(s.zoom),
      image:canvas.toDataURL('image/jpeg',.94).split(',')[1]})
 }
 return {title:$('title').textContent,rows:result};
}"""


def schedule(items):
    """Interleave the three review lanes, giving the known gaps first priority."""
    sweep = read(REG/'model-sweep.json')
    urgent = set(sweep['emptyWindows'] + sweep['retiredOnly'])
    for kind in ('noAerial', 'opaqueBlank', 'partial'):
        urgent.update(s.split('/')[0] for s in sweep[kind])
    lanes = {'north': [], 'east': [], 'south': []}
    for r in items:
        if r['kind'] != 'sample':
            continue
        lane = {'Bronx':'north','Staten Island':'north','Brooklyn':'south','Queens':'east'}.get(r['borough'])
        if not lane:
            lane = 'north' if r['code'] < 'MN0501' else 'south'
        lanes[lane].append(r)
    for lane in lanes.values():
        lane.sort(key=lambda r: (r['code'] not in urgent, r['share'] >= .5, r['code']))
    return lanes


def sheet(area, rows, out, thumb=216):
    key = area['code']
    root = '/usr/share/fonts/truetype/dejavu/DejaVuSans'
    text = ImageFont.truetype(root+'.ttf', 13)
    bold = ImageFont.truetype(root+'-Bold.ttf', 14)
    panel = Image.new('RGB', (3*thumb, 33 + 7*(thumb+22)), '#f8f6ee')
    d = ImageDraw.Draw(panel)
    d.text((5,3),key+'  '+area['name'][:51],fill='#163b37',font=bold)
    for i, title in enumerate(['Aerial / north up','Dated outlines','3D / tilted']):
        d.text((i*thumb+6,18),title,font=text,fill='#ac401d')
    for j, row in enumerate(rows):
        t = 33 + j*(thumb+22)
        label = '2001–02' if row['year']==2001 else str(row['year'])
        d.text((5,t+2),f"{label}     {row['outlines']} outlines     {row['volumes']} volumes      {row['warning']}",
               fill='#922709' if row['warning'] else '#163b37',font=bold)
        body = (out/f"{key}-{row['year']}.jpg").read_bytes()
        if digest(body) != row['sha256']:
            raise ValueError('Capture changed '+key)
        with Image.open(BytesIO(body)) as src:
            panel.paste(src.resize((3*thumb, thumb),Image.Resampling.LANCZOS),(0,t+22))
    panel.save(out/(key+'.jpg'),quality=92)


def record(page, area, ledger, out, size):
    key = area['code']
    shots = page.evaluate(CAPTURE, dict(code=key, years=YEARS, side=size))
    if shots['title'] != area['name'] or [r['year'] for r in shots['rows']] != YEARS:
        raise ValueError('Wrong scene '+key)
    for row in shots['rows']:
        year = row['year']
        case = ledger[f'{key}/{year}']
        frame = area['frames'][str(year)]
        if any(case[k] != row[k] for k in ['outlines','volumes']):
            raise ValueError((key, year, 'counts'))
        raw = b64decode(row.pop('image'), validate=True)
        row['sha256'] = digest(raw)
        with Image.open(BytesIO(raw)) as img:
            if img.size != (size*3, size):
                raise ValueError('Capture shape')
            for p in range(3):
                px = img.crop((p*size+8,8,(p+1)*size-8,size-8)).convert('L')
                lo, hi = px.getextrema()
                if hi-lo < 3 and (frame['coverage'] and frame['white'] < .999 or p and row['volumes']):
                    raise ValueError((key, year, 'empty canvas', p))
        (out/f'{key}-{year}.jpg').write_bytes(raw)
    sheet(area, shots['rows'], out)
    return shots['rows']


def build(html, stage, folder, limit=None, size=320, campus=False, field=False):
    out = private_root(folder)
    out.mkdir(exist_ok=True,parents=True)
    raw = html.read_bytes()
    index = {r['id']:r for r in entries(stage)}
    lanes = schedule(read(stage/'manifest.json')['windows'])
    series = [seq[i] for i in range(max(map(len, lanes.values()))) for seq in lanes.values() if i<len(seq)]
    if len(series)!=262 or len({r['code'] for r in series})!=262:
        raise ValueError('Check assignments')
    if campus or field:
        if digest(raw)!=read(REG/'scene-ui.json')['html']:
            raise ValueError('Verify this Field reader before comparison')
        from city_field import corrected_counts
        corrected_counts(index)
    if campus:
        series = [x for x in series if x['code']=='MN0902']
    plan = {k:[x['code'] for x in team] for k,team in lanes.items()}
    (out/'lanes.json').write_text(json.dumps(plan,indent=2)+'\n')
    current = dict(html=digest(raw), manifest=digest((stage/'manifest.json').read_bytes()), side=size)
    # Baseline receipts predate these optional flags. Preserve their exact schema.
    if campus or field:
        current.update(campus=campus,field=field)
    archive = out/'results.json'
    if archive.exists():
        report = read(archive)
        if (any(current[k]!=report.get(k,False) for k in current)
                or report.get('field',False)!=field or report.get('campus',False)!=campus):
            raise ValueError('Avoid mixing builds')
        captured = report['captures']
    else:
        captured = {}
    errors = []
    report = dict(**current,captures=captured,passed=False,errors=errors)
    def save():
        tmp = out/'pending.json'
        tmp.write_text(json.dumps(report, separators=(',',':'), ensure_ascii=False)+'\n')
        tmp.replace(archive)
    http = serve(raw)
    url = 'http://127.0.0.1:'+str(http.server_port)+'/'
    try:
        with sync_playwright() as pw:
            browser = pw.chromium.launch(executable_path=shutil.which('chromium'),
                args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
            report['chromium'] = browser.version
            page = browser.new_page(viewport={'width':1360,'height':980}, service_workers='block')
            page.on('console', lambda e: errors.append(e.text[:250]) if e.type=='error' else None)
            page.on('pageerror', lambda e: errors.append(str(e)[:250]))
            page.on('request', lambda r: errors.append(r.url[:120])
                    if r.url.startswith('http') and not r.url.startswith(url) else None)
            page.goto(url, wait_until='load',timeout=60000)
            page.wait_for_function("()=>document.getElementById('stage').dataset.ready==='yes'")
            for area in series[:limit]:
                key = area['code']
                if key in captured:
                    sheet(area, captured[key], out)
                    continue
                rows = record(page, area, index, out, size)
                if errors:
                    raise ValueError(errors)
                captured[key] = rows
                if len(captured)%3 == 0:
                    print(len(captured), key, flush=True)
                    save()
            browser.close()
        report['passed'] = not errors and set(captured)=={k['code'] for k in series}
    finally:
        save()
        http.shutdown()


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    for name in ('html','stage','folder'):
        p.add_argument(name,type=Path)
    p.add_argument('--limit',type=int)
    mode=p.add_mutually_exclusive_group()
    mode.add_argument('--field',action='store_true',help='Capture all 262 samples directly from the Field reader')
    mode.add_argument('--campus',action='store_true',help='Recheck the corrected campus only, in a separate directory')
    build(**vars(p.parse_args()))
