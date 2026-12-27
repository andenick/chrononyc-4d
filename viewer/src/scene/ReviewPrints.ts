import {checkedBytes,type Source} from "./ReviewAssets";

export type Print=Source & {id:string};
const catalog:Record<string,[string,string,string]>={
  "1942.1233":["1860","Scene in Union Square, New York, on a March Day",
    "At upper left, a mounted silhouette appears beyond the fence. The illustration gives no surveyed position."],
  "1942.1471":["1863","Great Sumter Meeting in Union Square, New York, April 11, 1863",
    "Look for the rider above the crowd, between the fence and the horsecar. The title supplies the date. The event day remains unverified."]
};

export function mountPrints(panel:HTMLElement,prints:Print[]){
  const nav=document.createElement("div");
  nav.className="print-list";
  const box=document.createElement("dialog");
  box.id="print-sheet";box.setAttribute("aria-labelledby","print-title");
  box.innerHTML=`
    <div class="link-title"><strong>Union Square · Historical illustration</strong><button>Close</button></div>
    <h2 id="print-title"></h2>
    <p role="status"></p><img hidden>
    <p class="credit"></p><p class="limit"></p>`;
  panel.append(nav,box);
  const title=box.querySelector("h2")!,status=box.querySelector("p")!,img=box.querySelector("img")!;
  const close=box.querySelector("button")!;
  let pending:AbortController|undefined,url:string|undefined;
  close.onclick=()=>box.close();
  box.onclose=()=>{
    pending?.abort();img.hidden=true;img.removeAttribute("src");
    if(url)URL.revokeObjectURL(url);
    url=undefined;
  };
  for(const item of prints){
    if(!Object.hasOwn(catalog,item.id))continue;
    const [year,name,note]=catalog[item.id];
    const button=document.createElement("button");
    button.textContent=year+" engraving";
    button.dataset.print=item.id;
    nav.append(button);
    button.onclick=async()=>{
      const job=pending=new AbortController();
      title.textContent=name;
      box.querySelector(".credit")!.textContent="Winslow Homer · "+year+" · The Cleveland Museum of Art · "+
        item.id+" · Purchase from the J. H. Wade Fund · CC0";
      box.querySelector(".limit")!.textContent=note;
      status.textContent="Checking the local source…";
      img.alt=name+". "+note;
      box.showModal();
      try {
        const raw=await checkedBytes(item,AbortSignal.any([job.signal,AbortSignal.timeout(15000)]));
        if(job.signal.aborted)return;
        url=URL.createObjectURL(new Blob([raw],{type:"image/jpeg"}));
        img.src=url;
        await img.decode();
        if(job.signal.aborted)return;
        status.textContent="";
        img.hidden=false;
      }catch{
        if(!job.signal.aborted)status.textContent="Illustration unavailable or unverified. Close and retry.";
      }
    };
  }
}
