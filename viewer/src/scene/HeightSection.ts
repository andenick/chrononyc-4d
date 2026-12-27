import * as T from "three";

// Read the actual upper faces of each target mesh once, independently of
// the clipping slab. Per-pixel heights range from -1 m to 64.535 m.
export function upperSurface(renderer:T.WebGLRenderer,geometry:T.BufferGeometry,
  x:number,y:number,span:number,exportName:string|null){
  const n=1536;
  const half=span/2;
  const view=new T.OrthographicCamera(-half,half,half,-half,.08,300);
  view.position.set(x,y,150);
  view.lookAt(x,y,0);
  const layer=new T.Scene();
  layer.background=new T.Color(0);
  const material=new T.ShaderMaterial({side:T.DoubleSide,
    vertexShader:`varying float z;
    void main(){z=position.z;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.0);}`,
    fragmentShader:`varying float z;
    void main(){
      float mm=floor(1000.0*(z+1.0)+0.5);
      gl_FragColor=vec4(floor(mm/256.0),mod(mm,256.0),255.0,255.0)/255.0;
    }`});
  layer.add(new T.Mesh(geometry,material));
  const fb=new T.WebGLRenderTarget(n,n);
  const buf=new Uint8Array(n*n*4);
  try{
    renderer.setRenderTarget(fb);
    renderer.render(layer,view);
    renderer.readRenderTargetPixels(fb,0,0,n,n,buf);
  }finally{
    renderer.setRenderTarget(null);
    material.dispose();fb.dispose();
  }
  if(exportName){
    const canvas=document.createElement("canvas");
    canvas.width=canvas.height=n;
    const ctx=canvas.getContext("2d")!;
    const data=ctx.createImageData(n,n);
    data.data.set(buf);
    ctx.putImageData(data,0,0);
    // WebGL first row is south. No flip in the QA file.
    const node=document.createElement("script");
    node.type="application/octet-stream";node.id="surface-"+exportName;
    node.textContent=canvas.toDataURL().split(",")[1];
    document.body.append(node);
  }
  return (dx:number,dy:number)=>{
    const i=Math.floor((.5+dx/span)*n),j=Math.floor((.5+dy/span)*n);
    if(i<0||j<0||i>=n||j>=n)return null;
    const o=(i+n*j)*4;
    return buf[o+2]?(256*buf[o]+buf[o+1])/1000-1:null;
  };
}

export function cutaway(span:number,x:number,y:number,old:ReturnType<typeof upperSurface>,
                         study:ReturnType<typeof upperSurface>){
  const group=new T.Group();
  const fill=new T.Mesh(new T.BufferGeometry(),new T.MeshBasicMaterial({color:0x725547,side:T.DoubleSide}));
  const band=new T.LineSegments(new T.BufferGeometry(),new T.LineBasicMaterial({color:0x446171}));
  const previous=new T.LineSegments(new T.BufferGeometry(),new T.LineBasicMaterial({color:0x9dc5ff}));
  group.add(band,fill,previous);
  let direction=NaN;
  function set(theta:number){
    if(theta===direction)return;
    direction=theta;
    const dx=-Math.cos(theta),dy=Math.sin(theta);
    const plane=(u:number,z:number,d=0)=>[x+u*dx+d*Math.sin(theta),y+u*dy+d*Math.cos(theta),z];
    const faces:number[]=[],lines:number[]=[],prior:number[]=[];
    for(let z=-10;z<=60;z+=10)lines.push(...plane(-span/2,z,-.1),...plane(span/2,z,-.1));
    const step=span/900;
    for(let i=0;i<900;i++){
      const u=(i+.5)*step-span/2,l=u-step/2,r=u+step/2;
      const z=study(dx*u,dy*u),before=old(dx*u,dy*u);
      if(z!==null)faces.push(...plane(l,0),...plane(l,z),...plane(r,z),...plane(l,0),...plane(r,z),...plane(r,0));
      if(before!==null)prior.push(...plane(l,before,.1),...plane(r,before,.1));
    }
    for(const [obj,values] of [[band,lines],[fill,faces],[previous,prior]] as const){
      obj.geometry.dispose();
      obj.geometry=new T.BufferGeometry();
      obj.geometry.setAttribute("position",new T.Float32BufferAttribute(values,3));
    }
  }
  return {group,set};
}
