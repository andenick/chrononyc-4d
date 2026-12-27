export type Regional={
  level:"regional"; spatial:false; title:string; limit:string;
  sources:{publisher:string;locator:string;url:string;note:string;sha256:string}[];
};
type Row={id:string;notes:Array<{scope?:string}>};
export function through1810(row:Row):boolean;
export function readingGuide(host:HTMLElement,context:Regional|undefined,rows:Row[]):void;
