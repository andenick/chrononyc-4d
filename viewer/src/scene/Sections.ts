import * as T from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import "./sections.css";

const phases = {
  "1892": ["The stone arch", "Dedication on October 21. The three later bronze groups are absent here."],
  "1898": ["The Quadriga", "The rooftop group enters the inventory. Its abstract form marks a phase. The support height is unresolved."],
  "1900": ["The Army", "The south façade gains a bronze group at the west pier. The opposite pedestal stays empty."],
  "1901": ["The Navy", "A second group occupies the east pier. Compare the south groups with the empty north pedestals. The study assumes matching bases."],
  portal: ["The library entrance", "The screen has three columns of five panels, with a grille above and doors below. Rounded pylons frame the entrance."],
};
type Stage = keyof typeof phases;
const colors = {indiana:0xe3d4b8,belgian:0x807267,oxidized:0x437d73,gilded:0xd09b4d,cast:0x2c373a,ny:0x616765};
const item = (id:string) => document.getElementById(id)!;

export async function start(bytes: Record<string,string>) {
  const loader=new GLTFLoader();
  const scenes=new Map<string,T.Group>();
  for(const [key,b64] of Object.entries(bytes)){
    const raw=Uint8Array.from(atob(b64), c=>c.charCodeAt(0));
    const {scene}=await loader.parseAsync(raw.buffer,"");
    scene.traverse(obj=>{
      if(!(obj instanceof T.Mesh)) return;
      const material=obj.material.name.split("_")[1] as keyof typeof colors;
      if(!(material in colors)) throw Error("Unknown material");
      obj.material.dispose();
      obj.material=new T.MeshStandardMaterial({color:colors[material],side:T.DoubleSide,roughness:.85});
    });
    scenes.set(key,scene);
  }
  document.querySelector("main")!.innerHTML=`
    <header><b>ChronoNYC <em>4D</em></b><span>Brooklyn &nbsp; / &nbsp; R1 private study</span></header>
    <section><div id="stage"><div id="tag"></div><div id="controls">
    <button id="front">Elevation</button><button id="side">Oblique</button>
    <button id="back">Reverse</button><button id="zoom">Detail</button></div></div>
    <aside><small>Grand Army Plaza</small><h1>What changed?</h1>
    <nav aria-label="Structure"><button id="arch">Memorial Arch</button><button id="library">Central Library</button></nav>
    <p id="years"></p><div id="version"><button id="before">Existing model</button><button id="after">Study</button></div>
    <article aria-live="polite"><h2 id="title"></h2><p id="reading"></p></article>
    <div id="source"></div><footer>Diagnostic colors and schematic forms. Every reconstruction remains open. No archive images are embedded.</footer></aside></section>`;
  const renderer=new T.WebGLRenderer({antialias:true,alpha:true,preserveDrawingBuffer:true});
  renderer.setPixelRatio(Math.min(devicePixelRatio,2));
  const mount=item("stage");
  mount.prepend(renderer.domElement);
  const world=new T.Scene();
  world.add(new T.HemisphereLight(0xfffaf0,0xc6cdd5,1.22));
  const sun=new T.DirectionalLight(0xfff4de,2.55);
  world.add(sun);
  const camera=new T.OrthographicCamera(-1,1,1,-1,.1,500);
  let current:Stage="1892", original=false, angle=0, far=false, enlarged=false;
  let active:T.Group;
  const pressed=(id:string,on:boolean)=>item(id).setAttribute("aria-pressed",String(on));

  function paint(){
    const lib=current==="portal";
    const name=original?(lib?"library":"arch"):current;
    if (active) world.remove(active);
    active=scenes.get(name)!;
    world.add(active);
    const w=mount.clientWidth,h=mount.clientHeight,aspect=w/h;
    renderer.setSize(w,h);
    const roof = !original && current==="1898";
    item("zoom").textContent=lib?"Screen":roof?"Roof":"Opening";
    const height=(lib?Math.max(32,36/aspect):Math.max(43,42/aspect))*(enlarged ? .65 : 1);
    camera.top=height/2;camera.bottom=-height/2;camera.right=height*aspect/2;camera.left=-camera.right;
    camera.updateProjectionMatrix();
    const target=lib?new T.Vector3(19.05,10.4,-46):new T.Vector3(0,enlarged ? (roof ? 24 : 10) : 14,0);
    const a=(lib?Math.PI:0)+(far?Math.PI:0)+angle;
    const offset=new T.Vector3(Math.sin(a),angle ? .21 : 0,Math.cos(a));
    camera.position.copy(target).addScaledVector(offset,210);
    sun.position.copy(offset).multiplyScalar(5).add(new T.Vector3(-4,7,0));
    camera.lookAt(target);
    renderer.render(world,camera);
    renderer.domElement.dataset.model=name;
    renderer.domElement.setAttribute("aria-label", (lib?"Library facade":"Memorial Arch")+" · "+(original?"existing model":phases[current][0]));
    item("tag").textContent=(original?"Existing model":lib?"Portal study":current+" study")+"  /  "+(angle?"Oblique":lib?"Plaza":far?"North":"South");
    item("tag").dataset.light = String(lib);
    for (const [key,v] of Object.entries({arch:!lib,library:lib,before:original,after:!original,front:!angle&&!far,side:!!angle,back:far,zoom:enlarged})) pressed(key,v);
    item("back").hidden=lib;item("years").hidden=lib;
    for(const b of item("years").querySelectorAll("button")) b.setAttribute("aria-pressed",String(!original && b.value===current));
    const [title,reading]=phases[current];
    item("title").textContent=original?"Check the earlier model":title;
    item("reading").textContent=original?(lib?
      "The earlier screen spans 16 m. Its panels are much wider than tall, and block piers hide the rounded form.":
      "The existing 1892 asset shows all three later bronze groups at once. Its lowest plinth leaves only 8.60 m clear. Select Study to compare.") : reading;
    item("source").innerHTML=lib?`
      <small>LP-01963 · pp. 5–7 and PDF 15–16</small><p>50 ft entry · 40 ft screen · 15 panels</p>
      <p>In 1941 the public inspected two rooms on February 1. Service began February 3. Dedication followed on March 29.</p>
      <p>The 7.32 m study width assumes adjoining squares. The grille sits above the 40 ft grid. Relief subjects, lettering and owls are omitted. The report dates replacement glazing to 1997.</p>`:`
      <small>LP-0821 · p. 1 &nbsp; / &nbsp; NYC Parks</small><p>35 × 50 ft opening · 10.67 × 15.24 m</p>
      <p>Parks 1463 records the arch. Records 1632, 52 and 1090 date the sculpture groups by year. A dedication does not establish the installation day.</p>
      <p>The study assumes a semicircle and symmetric pedestals. The crown datum, reliefs, true column detailing and shadow control remain unresolved.</p>`;
  }
  function select(key:Stage){current=key;original=false;far=false;angle=0;enlarged=false;paint()}
  for(const year of ["1892","1898","1900","1901"] as const){
    const button=document.createElement("button");
    button.value=button.textContent=year;
    button.onclick=()=>select(year);
    item("years").append(button);
  }
  item("arch").onclick=()=>select("1892");
  item("library").onclick=()=>select("portal");
  item("front").onclick=()=>{far=false;angle=0;paint()};
  item("back").onclick=()=>{far=true;angle=0;paint()};
  item("side").onclick=()=>{far=false;angle=.53;paint()};
  item("zoom").onclick=()=>{enlarged=!enlarged;paint()};
  item("before").onclick=()=>{original=true;paint()};
  item("after").onclick=()=>{original=false;paint()};
  new ResizeObserver(paint).observe(mount);
  paint();
}
