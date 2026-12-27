// The source reading stays fixed while a reviewer changes the app state.
const view=$("epoch");
function displayEpoch(){
 const chosen=current.views[view.value];
 const caption="Imagery "+chosen.image+" · Records "+chosen.year;
 label("detail-title",caption);
 $("open").setAttribute("aria-label","Enlarge map. "+caption);
 label("context",chosen.image===chosen.year ?
   "The 1924 map shows the study area. These layers share a year. They cannot locate or date the subject of the source." :
   "The "+chosen.year+" records are overlaid on earlier imagery. Do not use a later footprint to locate or date the subject of the source.");
 showMap(chosen);
}
view.onchange=displayEpoch;

const noticePages=new Set([
 "08f1b9f94809df89eaca29ab9079e05ab362af345252e6b257382b5a57565ef6",
 "96e82c9d9e59c1b551d3564c8a7d63edaa9caa4f4376f15460bac2ff97e573f3"
]);
function preview(item){
 if(!noticePages.has(item.sha256))return showScan(item);
 // Invalidate a pending decode so a different page cannot appear behind the notice.
 ++scanRequest;
 orientation.hidden=true;
 paper.hidden=sheet.hidden=true;
 sheet.removeAttribute("src");
 sheet.alt="";
 $("text").hidden=false;
 label("text","This page contains language that dehumanizes enslaved people or minimizes enslavement. You can skip this page and keep reading the observations.");
 well.scrollTo(0,0);
 const button=create($("text"),"Show original page",()=>{
   well.focus({preventScroll:true});
   showScan(item);
 });
 button.id="reveal";
 button.style.display="block";
}
