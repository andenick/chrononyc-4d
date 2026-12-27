// Local reader only. Never request a missing scan from another site.
let scanRequest=0;
const isPlate=t=>t.url.endsWith(".jpg");
const horizontal="b6c8ab328ec7c7716e9a3dc4323e38f1b36e5664cebaa9282904a72e6d564dcd";
const paper=document.createElement("div");
sheet.replaceWith(paper);
paper.append(sheet);
const well=$("well");
const orientation=document.createElement("p");
orientation.textContent="The reader opens this plate upright. The rotation instruction applies to the original scan.";
$("locator").after(orientation);
$("text").setAttribute("role","status");

async function verifyJPEG(src,expected){
 if(typeof src!=="string"||!src.startsWith("data:image/jpeg;base64,"))throw Error("missing");
 const bytes=Uint8Array.from(atob(src.split(",")[1]),c=>c.charCodeAt(0));
 const sum=new Uint8Array(await crypto.subtle.digest("SHA-256",bytes));
 if(Array.from(sum,x=>x.toString(16).padStart(2,"0")).join("")!==expected)throw Error("mismatch");
 const image=new Image();
 image.src=src;
 await image.decode();
 return image;
}

function fitPaper(){
 if(sheet.hidden||!sheet.naturalWidth)return;
 const angle=Number(sheet.dataset.rotation);
 const odd=angle%180!==0;
 const w=odd?sheet.naturalHeight:sheet.naturalWidth;
 const h=odd?sheet.naturalWidth:sheet.naturalHeight;
 const scale=sheet.classList.contains("large")?Math.max(1,1200/w):
    Math.min(well.clientWidth/w,parseFloat(getComputedStyle(well).maxHeight)/h);
 paper.style.cssText="position:relative;margin:auto;overflow:hidden;width:"+w*scale+"px;height:"+h*scale+"px";
 sheet.style.cssText="position:absolute;top:50%;left:50%;width:"+sheet.naturalWidth*scale+
    "px;height:"+sheet.naturalHeight*scale+"px;min-width:0;max-width:none;max-height:none;"+
    "transform:translate(-50%,-50%) rotate("+angle+"deg)";
}
new ResizeObserver(fitPaper).observe(well);
sheet.onload=fitPaper;

async function showScan(item){
 const request=++scanRequest;
 orientation.hidden=true;
 sheet.hidden=true;
 sheet.className="";
 sheet.removeAttribute("src");
 sheet.alt="";
 paper.hidden=true;
 $("text").hidden=false;
 well.scrollTo(0,0);
 if(!isPlate(item))return;
 label("text","Checking this page…");
 try{
   const image=await verifyJPEG(images[item.sha256],item.sha256);
   if(request!==scanRequest)return;
   sheet.alt=item.locator;
   orientation.hidden=item.sha256!==horizontal;
   sheet.dataset.rotation=item.sha256===horizontal?"270":"0";
   sheet.src=image.src;
   sheet.hidden=paper.hidden=false;
   $("text").hidden=true;
   fitPaper();
   const zoom=create($("sources"),"Enlarge",()=>{
     zoom.textContent=sheet.classList.toggle("large")?"Fit page":"Enlarge";
     fitPaper();
     well.scrollTo(0,0);
   });
   zoom.id="zoom";
   const rotate=create($("sources"),"Rotate",()=>{
     sheet.dataset.rotation=String((Number(sheet.dataset.rotation)+90)%360);
     fitPaper();
     well.scrollTo(0,0);
   });
   rotate.id="rotate";
 }catch{
   if(request===scanRequest)label("text","Scan unavailable. This copy could not be verified. Check the source address below.");
 }
}

const warning=document.createElement("p");
warning.id="map-warning";
warning.setAttribute("role","alert");
warning.style.cssText="padding:12px;background:#17393a;color:#fff;";
warning.hidden=true;
$("open").after(warning);
async function showMap(area){
 const map=$("map");
 map.removeAttribute("src");
 $("large-map").removeAttribute("src");
 $("open").disabled=true;
 warning.hidden=true;
 map.alt="Checking the 1924 view…";
 try{
   const image=await verifyJPEG(area.shot,area.mapDigest);
   if(current!==area)return;
   map.alt="1924 viewer state for "+area.name;
   map.src=image.src;
   $("open").hidden=false;
   $("open").disabled=false;
 }catch{
   if(current!==area)return;
   $("open").hidden=true;
   warning.textContent="1924 view unavailable. This copy could not be verified.";
   warning.hidden=false;
 }
}
