// Reuse the same native scan on both surfaces. Keep the ditto context visible.
export function pavingRow(parent, source) {
  const row = document.createElement('details');
  row.className = 'paving-row';
  const title = document.createElement('summary');
  title.textContent = 'Read the Fourth Avenue entry';
  title.style.cssText = 'cursor:pointer;padding:12px 0;font-size:15px;font-weight:600';
  row.append(title);
  const note = document.createElement('small');
  note.textContent = 'Crops from page 19. The ditto marks repeat the paving material printed two lines above.';
  row.append(note);
  function strip(label, alt, x, y, w, h) {
    const caption = document.createElement('div');
    caption.textContent = label;
    caption.style.cssText = 'font:600 14px system-ui;margin:12px 0 4px';
    const frame = document.createElement('div');
    frame.style.cssText = 'position:relative;overflow:hidden;width:100%;max-width:' + w + 'px;aspect-ratio:' + w + '/' + h;
    const img = document.createElement('img');
    img.alt = alt;
    img.style.cssText = 'position:absolute;max-width:none;width:' + (245800 / w) + '%;left:' +
      (-100 * x / w) + '%;top:' + (-100 * y / h) + '%';
    img.src = source;
    frame.append(img);
    row.append(caption, frame);
  }
  strip('Paving column', 'Pave. Sheet Asph. followed by two rows of ditto marks.', 248, 397, 290, 247);
  strip('Location', '4th Ave.', 561, 586, 353, 56);
  strip('Limits', 'Broadway to Jamaica Ave.', 1008, 586, 583, 56);
  strip('Ward and amount', 'Ward 1. Amount 22,149.95.', 1730, 586, 395, 56);
  parent.append(row);
  return row;
}

// The Arch scan is stored sideways. Keep the original image URL for inspection.
export function orientArch(img, mode, key){
  const rand=key==="rand1895.jpg";
  const [iw,ih]=rand?[1861,2494]:[3405,2008];
  if(mode==="card"){
    const [x,y,w,h]=rand?[205,1308,1420,1025]:[630,350,2180,1490];
    img.style.cssText="position:absolute;max-width:none;transform-origin:0 0;transform:rotate(-90deg);width:"+
      (100*ih/w)+"%;left:"+(-100*x/w)+"%;top:"+((ih-y)*100/h)+"%";
    return;
  }
  const panel=img.parentElement;
  const fit=mode==="fit";
  const [x,y,w,h]=fit?[0,0,iw,ih]:rand?[500,1390,850,790]:[1330,808,753,717];
  const scale=Math.min((panel.clientWidth-17)/w,(panel.clientHeight-17)/h,1.5);
  const left=(panel.clientWidth-w*scale)/2-x*scale;
  const top=(panel.clientHeight-h*scale)/2+(ih-y)*scale;
  panel.style.position="relative";
  panel.style.overflow="hidden";
  panel.scrollTo(0,0);
  img.style.cssText="position:absolute;max-width:none;max-height:none;transform-origin:0 0;transform:rotate(-90deg);margin:0;width:"+
    ih*scale+"px;left:"+left+"px;top:"+top+"px";
}

// Named reading positions on the unrotated original. The image stays pannable.
export function scanStops(key) {
  return ({
    "eagle1893.jpg":[["Right pier",744,507,1.4],["Left pier",307,507,1.4],["Crown",516,173,1.1]],
    "v107":[["Whole entry",239,686,0],["Start",138,686,1.7],["End",351,686,1.7]],
    "lease895":[["Whole entry",608,1617,0],["Start",510,1617,1.7],["End",711,1617,1.7]],
    "bronx213":[["Whole entry",433,205,0],["Start",171,205,1],["Middle",433,205,1],["End",693,205,1]],
    "cross.png":[["Left",243,430,.66],["Center",675,430,.66],["Right",1107,430,.66]],
    "Street.png":[["Left",250,410,.60],["Center",720,410,.60],["Right",1190,410,.60]],
  })[key]||[];
}

export function showStop(img,box,native,span,stop){
  const [label,x,y,zoom]=stop;
  const scale=zoom||Math.min(1.8,(box.clientWidth-25)/span);
  img.style.width=Math.max(1,native*scale)+"px";
  const actual=img.width/native;
  box.scrollLeft=x*actual-box.clientWidth/2;
  box.scrollTop=y*actual-box.clientHeight/2;
  box.setAttribute("aria-label",label+" · Pan across the record");
  box.focus({preventScroll:true});
}
