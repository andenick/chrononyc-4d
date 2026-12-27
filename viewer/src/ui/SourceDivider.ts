/** Interactive comparison of a single mosaic and the corresponding simulated view. */
export function sourceDivider(setFraction: (value:number, modelOverlay:boolean)=>void) {
  const toggle=document.getElementById("compare-source") as HTMLInputElement;
  const handle=document.getElementById("source-grip")!;
  const bar=document.getElementById("source-divider")!;
  const wrap=bar.parentElement!;
  const help=document.getElementById("source-help")!;
  const option=document.getElementById("model-option")!;
  const overlay=document.getElementById("models-on-aerial") as HTMLInputElement;
  const showingModels=()=>!bar.hidden && overlay.checked;
  let percent=50;
  let pointer:number|undefined;

  function position(next:number) {
    percent=Math.max(15,Math.min(85,Math.round(next)));
    bar.style.left=percent+"%";
    handle.setAttribute("aria-valuenow",String(percent));
    handle.setAttribute("aria-valuetext",percent+"% aerial on left, "+(100-percent)+(showingModels()?"% models on aerial on right":"% scene on right"));
    setFraction(bar.hidden?0:percent/100,showingModels());
  }
  function move(e:PointerEvent) {
    if (e.pointerId!==pointer) return;
    const rect=wrap.getBoundingClientRect();
    if (rect.width>0) position(100*(e.clientX-rect.left)/rect.width);
  }
  handle.onpointerdown=e=>{
    if (!e.isPrimary || e.button!==0) return;
    pointer=e.pointerId;
    handle.setPointerCapture(pointer);
    handle.focus({preventScroll:true});
  };
  handle.onpointermove=move;
  handle.onlostpointercapture=()=>{pointer=undefined};
  handle.onkeydown=e=>{
    const step=e.shiftKey?10:1;
    const actions:Record<string,number>={
      ArrowRight:percent+step, ArrowUp:percent+step, ArrowLeft:percent-step,
      ArrowDown:percent-step, PageUp:percent+10, PageDown:percent-10, Home:15, End:85,
    };
    if (e.key==="Escape") {
      e.preventDefault();
      toggle.click();
      toggle.focus();
    } else if (Object.hasOwn(actions,e.key)) {
      e.preventDefault();
      position(actions[e.key]);
    }
  };

  return {
    get modelsOnAerial() {return showingModels()},
    bind(update:()=>void) {
      overlay.onchange=update;
      toggle.onchange=()=>{
        update();
        if (toggle.checked && !bar.hidden) handle.focus({preventScroll:true});
      };
    },
    sync(state:string, incompatible:boolean, inspect:boolean, reset:boolean) {
      if (reset || incompatible || inspect || state==="hidden" || state==="error") toggle.checked=false;
      toggle.disabled=state!=="ready" || incompatible || inspect;
      bar.hidden=toggle.disabled || !toggle.checked;
      option.hidden=bar.hidden;
      if (bar.hidden) overlay.checked=false;
      help.textContent=incompatible?"Turn off the image loupe and move image swipe to Off.":
        inspect?"Exit aerial-only mode first.":state!=="ready"?"Select an available aerial first.":
        bar.hidden?"Compare one aerial against the 3D scene from the same camera.":
        showingModels()?"Same aerial on both sides. Models keep scene lighting and weather. Ground effects and rails are hidden. Flight time unknown.":
        "Drag the divider or use arrow keys. Escape closes. Flight time unknown. Weather and buildings on the right are simulated.";
      if (bar.hidden && pointer!==undefined && handle.hasPointerCapture(pointer)) handle.releasePointerCapture(pointer);
      position(percent);
      return !bar.hidden;
    },
  };
}
