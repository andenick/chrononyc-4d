import { checkedBytes, type Source } from "./ReviewAssets";
import photo from "./MargaretLouisa.webp?inline";

const plateHash="0ead075ff5be76be8289fb0a2eb7f2d339da5774117ab82c5386e5399c88a310";
const home={path:photo,sha256:"46f9ab37192dc41893228dd8e8a75cc669657dbfaa8e6b8e424e8d78705aeeb3"};

// Separate from map registration and time filters. Both images must verify before display.
export function frontage(plates: Source[]) {
  const panel=document.createElement("dialog");
  panel.id="frontage";
  panel.setAttribute("aria-labelledby","frontage-title");
  panel.innerHTML=`<header><div><small>UNION SQUARE · BLOCK 843 · LOT 39</small>
    <h2 id="frontage-title">14 and 16 East 16th Street</h2></div><button autofocus>Back to outlines</button></header>
    <p role="status">Checking both sources…</p>
    <section hidden><figure><figcaption>Margaret Louisa Home · published 1904</figcaption>
      <canvas width="600" height="764" role="img" aria-label="Six-story building with five bays and two stepped entrances"></canvas>
      <p>The Home’s account names both addresses and a public restaurant entrance at 16. The photograph shows two portals. The exposure date is unknown.</p></figure>
      <figure><figcaption>Bromley atlas · 1912 · plate 100</figcaption>
      <canvas width="1070" height="790" role="img" aria-label="Lot 39, Margaret Louisa Home, numbered 14 and 16 between 12 and 18"></canvas>
      <p>Find 14 and 16 between 12 and 18 on the south side of East 16th Street. The two numbers share a frontage. The atlas detail is unregistered.</p>
      <p class="frontage-limit">Recent filings give 16. The scene gives 14. Neither publication establishes which walls survived or where a present entrance is.</p></figure></section>
    <footer>Columbia University Libraries via Internet Archive · AV00070904, exterior plate n10 and pp. 17–19 · G. W. Bromley &amp; Co., AR01414488, n119 · US public domain · private study</footer>`;
  document.body.append(panel);
  const status=panel.querySelector("p")!;
  const pair=panel.querySelector("section")!;
  const [street,plan]=Array.from(panel.querySelectorAll("canvas"));
  let request:AbortController|undefined;
  panel.querySelector("button")!.onclick=()=>panel.close();
  panel.onclose=()=>{
    request?.abort();
    pair.hidden=true;
    for(const c of [street,plan])c.getContext("2d")!.clearRect(0,0,c.width,c.height);
  };
  return async()=>{
    const task=new AbortController();
    request=task;
    const images:ImageBitmap[]=[];
    status.hidden=false;
    status.textContent="Checking both sources…";
    pair.hidden=true;
    panel.dataset.state="loading";
    panel.showModal();
    panel.scrollTop=0;
    try{
      const plate=plates.find(p=>p.sha256===plateHash);
      if(!plate)throw Error("Missing atlas plate");
      for(const source of [home,plate]){
        const bytes=await checkedBytes(source,task.signal);
        images.push(await createImageBitmap(new Blob([bytes])));
        task.signal.throwIfAborted();
      }
      street.getContext("2d")!.drawImage(images[0],0,0,600,764);
      plan.getContext("2d")!.drawImage(images[1],250,2400,1070,790,0,0,1070,790);
      pair.hidden=false;
      status.hidden=true;
      panel.dataset.state="ready";
    }catch{
      if(task.signal.aborted)return;
      status.textContent="Source verification failed. Both views are withheld. Go back and retry.";
      panel.dataset.state="error";
    }finally{
      for(const image of images)image.close();
    }
  };
}
