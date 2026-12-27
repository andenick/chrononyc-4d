const transit = {
 charlotte_st: [
  "The bend in Boston Road",
  "A 1916 commission case describes streetcars. The 1924–25 guide lists Morris Park cars via Boston Road. Neither locates rails at the school. The proposed 1948 conversion and track removal need separate records.",
  "Follow the bend in the 1924 aerial. Dark bands soften by 1951, but the modern pavement also has dark bands. They could be seams or wear.",
  "Public Service Commission case 2121 · The New Red Book, Interstate Map Co., 1924–25 · R1V pilot study",
  "260 m wide, north up. The illustration turns more sharply than the bands in the aerial."
 ],
 eastern_pkwy: [
  "Above or below the boulevard?",
  "The IRT reported two tracks operating on the subway extension from August 23, 1920. On August 28 the Electric Railway Journal reported eleven of fourteen stations open across both extensions. The guide later names Plaza and Brooklyn Museum separately. The first Plaza stop date is unresolved.",
  "Compare the southeast diagonal with the eastern boulevard in 1924. Evidence of Flatbush streetcars and an Eastern Parkway subway cannot establish a surface turn east.",
  "IRT annual report, 1919–20, p. 13 · Electric Railway Journal, August 28, 1920, p. 432 · The New Red Book, p. 188",
  "300 m wide, north up. The hypothetical line starts at the center of this window. Its western 15 m fall outside the modern mapped roadbed. The endpoint marks the limit of the drawing. Choose Changed pixels to see the faint strokes."
 ],
 union_square: [
  "Three subways and a streetcar",
  "A photograph published in 1904 shows the 14th Street express platform. Trains reached Union Square via the Broadway route by September 4, 1917. The 1924–25 guide lists the crosstown subway separately from the 14th Street streetcar.",
  "Compare 14th Street in 1924 with the forked shadows in 1951. Shadows cannot identify a track junction. Modern entrance records also disagree on six of twelve local rows. No stairs or platforms are placed here.",
  "IRT, The New York Subway, 1904, p. 34 · PSC First District, 1918, pp. 254 and 282 · The New Red Book, scans 183–184 and 187–191 · MTA open data"
 ],
 astoria_33_31: [
  "31st Street or 31st Avenue?",
  "The Astoria elevated began running on February 1, 1917. A period guide lists Broadway and Grand consecutively. Its surface route called the Astoria Line led to a ferry in Manhattan.",
  "Look west of 33rd Street. The 1996 parallel strips follow 31st Street across the avenue. A straight line between modern Broadway and 30 Av stations passes 157.6 m from the study corner. That line only tests location. It cannot give track shape or height.",
  "Electric Railway Journal, February 3, 1917, p. 223 · The New Red Book, scans 185 and 189 · MTA open data"
 ]
};
function setDiagnostic(mode){
 const data=book[slug].diagnostic;
 for(const id of ['base','rails','diff']) el(id).setAttribute('aria-pressed',String(id===mode));
 if(!data){
   el('probe').removeAttribute('src');
   el('probe').alt=el('legend').textContent='';
   return;
 }
 el('legend').textContent={base:'Rendered terrain · 1924',rails:'Class C · hypothetical rails',diff:'Class C · changed pixels only'}[mode];
 el('probe').alt=el('legend').textContent+' • '+el('scope').textContent;
 el('probe').src=data[mode];
}
function showTransit(key){
 const [topic,documents,challenge,citation,scope]=transit[key];
 for(const [id,text] of Object.entries({topic,documents,challenge,citation,scope})) el(id).textContent=text||'';
 const yearToRead={charlotte_st:'1924',eastern_pkwy:'1924',union_square:'1951',astoria_33_31:'1996'}[key];
 el('reveal').textContent='Show the full '+yearToRead+' aerial';
 el('reveal').onclick=()=>{
   compare(yearToRead);
   split(0);
   el('cut').focus({preventScroll:true});
   el('frame').scrollIntoView({block:'center'});
 };
 el('experiment').hidden=!book[key].diagnostic;
 setDiagnostic('base');
}
for(const id of ['base','rails','diff']) el(id).onclick=()=>setDiagnostic(id);
