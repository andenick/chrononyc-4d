"""Check every local image pair and archive entry in a trusted private atlas, offline.

Run with the matching source checkout. This verifies presentation and coverage,
not historical accuracy, camera registration or public release eligibility.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "research/citywide"


def expectations():
    rows = {}
    for group in ("early", "federal", "photos", "midcentury", "modern"):
        path = SOURCE / f"{group}.json"
        if group in ("federal", "midcentury") and not path.exists():
            continue
        for row in json.loads(path.read_text(encoding="utf8")):
            key = row["id"]
            if key in rows or type(row.get("preview_ok")) is not bool:
                raise ValueError(f"Invalid archive key or preview scope for {key}")
            rows[key] = {k: row[k] for k in (
                "url", "title", "date", "sha256", "author", "rights", "limit",
                "observation", "borough", "license_url") if k in row}
            rows[key].update(group=group, preview=row["preview_ok"],
                             flushing=row.get("archive_id") == "illustratedflush00rich")
    return rows


CHECK = r"""
async expected => {
 const node = id => document.getElementById(id);
 const text = id => node(id).textContent;
 const check = (value,msg) => { if(!value) throw Error(msg); };
 const select = (id,v) => {
   const e = node(id); e.value = v;
   check(e.value===String(v),id+' option '+v);
   e.dispatchEvent(new Event(id==='search'?'input':'change',{bubbles:true}));
 };
 const click = id => node(id).click();
 const years = ['1924','1951','1996','2024'];
 const result = {areas:0, year_pairs:0, decoded_sides:0, missing_sides:0,
   partial_sides:0, gaps:[], records:0, previews:0, withheld:[], flushing:0, eras:[]};
 const areas = data.areas, items = data.items;
 check(items.length===Object.keys(expected).length && new Set(items.map(r=>r.id)).size===items.length,
       'archive inventory: bundle '+items.length+', checkout '+Object.keys(expected).length);
 const canvas = document.createElement('canvas');
 canvas.width = canvas.height = 256;
 const ctx = canvas.getContext('2d',{willReadFrequently:true});
 async function decoded(img,src,why) {
   check(img && img.getAttribute('src')===src && src.startsWith('data:image/webp;'),why+' src');
   await img.decode();
   check(img.complete && img.currentSrc===src && img.naturalWidth && img.naturalHeight &&
         img.offsetWidth && img.offsetHeight,why+' display');
 }
 async function side(a,year,id,stamp){
   const r=a.years[year], img=node(id), key=[a.code,year,id].join('/');
   check(text(stamp)===year && !node(stamp).hidden,key+' year stamp');
   if(r.opaque===0) {
     await Promise.resolve();
     check(img.hidden && !img.offsetWidth && !r.src && !img.hasAttribute('src') && !img.currentSrc && !img.naturalWidth &&
           !img.alt,key+' stale image');
     result.missing_sides++;
     return;
   }
   await decoded(img,r.src,key);
   check(img.naturalWidth===256 && img.naturalHeight===256 && img.alt.includes(a.name) &&
         img.alt.includes(year),key+' local dimensions/alt');
   if(r.opaque<1) result.partial_sides++;
   result.decoded_sides++;
   // Each tile occurs on both sides. Inspect alpha once per distinct area/year.
   if(id==='before') {
     ctx.clearRect(0,0,256,256);
     ctx.drawImage(img,0,0);
     const pixels=ctx.getImageData(0,0,256,256).data;
     let covered=0;
     for(let n=3;n<pixels.length;n+=4) if(pixels[n]) covered++;
     check(covered>0 && Math.abs(covered/65536-r.opaque)<0.00001,key+' alpha coverage');
   }
 }
 check(areas.length===262 && new Set(areas.map(a=>a.code)).size===262 &&
       node('area').length===262,'NTA inventory');
 result.boroughs={};
 for(const [key,name,n] of [['BK','Brooklyn',69],['MN','Manhattan',38],['SI','Staten Island',23],['QN','Queens',82],['BX','Bronx',50]]){
   select('borough',key);
   const found=[...node('area').options].map(o=>o.value);
   const wanted=areas.filter(a=>a.borough===name);
   check(found.length===n && wanted.length===n && wanted.every(a=>found.includes(a.code)),name+' filter');
   result.boroughs[name]=n;
 }
 select('area','QN0151');
 check(text('location').includes('Bronx') && text('title')==='Rikers Island','borough ambiguity');
 click('goArchive'); check(node('region').value==='BX','archive region');
 click('compareTab'); select('borough','');
 for(const a of areas){
   select('area',a.code);
   check(text('title')===a.name && text('note')===a.note && a.note.trim() &&
         !a.note.startsWith('Visual reading pending') && text('location').includes(a.code) &&
         text('location').includes(a.borough) && node('area'+a.code).classList.contains('sel'),
         a.code+' title, locator or reading');
   const links=[...node('metadata').querySelectorAll('a')];
   for(const [i,y] of years.entries()){
     const r=a.years[y], right=years[(i+1)%4];
     check(links[i]?.getAttribute('href')===r.url && text('metadata').includes(r.sha256.slice(0,12)),
           a.code+' '+y+' attribution');
     if(r.opaque<1) result.gaps.push([a.code,y,r.opaque]);
     select('left',y); select('right',right);
     const mask=[y,right].filter(t=>a.years[t].opaque<1)
       .map(t=>t+(a.years[t].opaque===0?' missing':' partial')).join(' · ');
     check(text('mask')===mask,a.code+' '+y+' '+right+' mask');
     await Promise.all([side(a,y,'before','stampL'),side(a,right,'after','stampR')]);
     result.year_pairs++;
   }
   result.areas++;
 }
 click('archiveTab'); click('clear');
 check(!node('archive').hidden,'archive visibility');
 for(const [i,r] of items.entries()){
   const key=r.id, e=expected[key];
   check(e && Object.entries(e).every(([k,v])=>['preview','flushing'].includes(k)||r[k]===v),
         key+' catalog payload');
   check(text('pos')===(i+1)+' of '+items.length && text('headline')===r.title &&
         text('observation')===r.observation && text('limit')===r.limit &&
         text('tag').includes((r.group==='photos'?'Edition ':'')+r.date),key+' caption');
   const credit=text('credit'), links=node('links');
   check(credit.includes(r.author) && credit.includes(r.rights) &&
         links.querySelector('a').getAttribute('href')===r.url &&
         text('links').includes(key+' · ') &&
         text('links').includes('Source SHA-256 '+r.sha256.slice(0,12)),key+' source or credit');
   if(r.license_url?.startsWith('https://'))
     check([...links.querySelectorAll('a')].some(a=>a.getAttribute('href')===r.license_url),
           key+' license link');
   if(r.nara) check(text('links').includes('NARA '+r.nara),key+' NARA');
   if(e.flushing){
     check(text('work')==='Illustrated Flushing and Vicinity' &&
           credit.includes('camera unknown'),key+' Flushing title or publication credit');
     result.flushing++;
   }
   const button=node('strip').querySelector('button[aria-pressed=true]');
   check(button?.getAttribute('aria-label')?.startsWith(key+' · ') &&
         button.title===r.title,key+' selected thumbnail');
   const image=node('picture').querySelector('img'), thumb=button.querySelector('img');
   if(e.preview){
     check(credit.includes('Reduced WebP') && image?.alt===r.title,key+' preview credit');
     await Promise.all([decoded(image,r.src,key),decoded(thumb,r.src,key+' thumbnail')]);
     result.previews++;
   } else {
     check(!r.src && !image && !thumb && text('picture').includes('withheld'),key+' withheld');
     result.withheld.push(key);
   }
   result.records++;
   click('more');
 }
 check(result.flushing===13,'Flushing print total');
 const starts=[0,1609,1784,1811,1865,1898,1924,1946,1970,2000,Infinity];
 check(node('era').length===11 && data.eras.length===10,'era inventory');
 for(const [i,era] of data.eras.entries()){
   select('era',i);
   const matches=items.filter(r=>{
     const year=Number(r.date.match(/^\d{4}/)?.[0]);
     return year>=starts[i] && year<starts[i+1];
   });
   check(node('era').selectedOptions[0].text===era,era+' selector');
   if(!matches.length) check(text('pos')==='0 results',era+' empty');
   for(const [j,m] of matches.entries()){
     check(text('pos')===(j+1)+' of '+matches.length && text('links').startsWith('Open source') &&
           node('links').querySelector('p').textContent.startsWith(m.id+' · '),era+' '+m.id);
     click('more');
   }
   result.eras.push([era,matches.length]);
 }
 click('clear'); select('search','547988');
 check(node('back').hidden && node('more').hidden && text('pos')==='1 of 1' && text('links').includes('mod-15-162 · NARA 547988') &&
       node('picture').querySelector('img'),'NARA exact identifier');
 for(const id of ['380741','355544']){
   select('search',id);
   check(text('pos')==='1 of 1' && text('links').includes('fed-m'+id),'Met identifier '+id);
 }
 select('search','impossible-no-results-000xx');
 check(text('headline')==='No matches' && text('pos')==='0 results' &&
       !node('archive').querySelector('img,a') && node('limitLabel').hidden &&
       ['links','credit','work','limit','observation','tag','strip'].every(id=>!text(id)) &&
       node('back').disabled && node('more').disabled,'stale empty search result');
 click('clear');
 check(text('pos')==='1 of '+items.length && node('era').value==='' && !node('search').value,
       'archive reset');
 return result;
}
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("html", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    out = args.output.resolve()
    if out.is_relative_to(ROOT):
        parser.error("Choose a private output directory outside the repository")
    out.mkdir(parents=True, exist_ok=True)
    os.environ.setdefault("TMPDIR", str(out))
    report = {"html_sha256": hashlib.sha256(args.html.read_bytes()).hexdigest(),
              "errors": [], "passed": False}
    errors = report["errors"]
    try:
        with sync_playwright() as pw:
            browser = pw.chromium.launch(executable_path=shutil.which("chromium"))
            report["chromium"] = browser.version
            ctx = browser.new_context(offline=True, service_workers="block",
                                      viewport={"width": 1360, "height": 900})
            page = ctx.new_page()
            page.on("pageerror", lambda e: errors.append(str(e)[:350]))
            page.on("console", lambda m: errors.append(m.text[:350]) if m.type == "error" else None)
            page.on("request", lambda r: errors.append(r.url[:120]) if r.url.startswith(
                ("http:", "https:")) else None)
            page.set_content(args.html.read_text(encoding="utf8"), timeout=90000)
            report.update(page.evaluate(CHECK, expectations()))
            browser.close()
        if errors:
            raise RuntimeError("Browser errors or external requests")
        report["passed"] = True
    except Exception as exc:
        errors.append(str(exc)[:600])
        raise
    finally:
        output = json.dumps(report, ensure_ascii=False, indent=2)
        (out / "report.json").write_text(output + "\n", encoding="utf8")
        print(output, flush=True)


if __name__ == "__main__":
    main()
