export function pavingRow(parent: HTMLElement, source: string): HTMLDetailsElement;
export function orientArch(img: HTMLImageElement, mode:"fit"|"card"|"detail", key?:string):void;
export type ScanStop=[string,number,number,number];
export function scanStops(key:string):ScanStop[];
export function showStop(img:HTMLImageElement,box:HTMLElement,native:number,span:number,stop:ScanStop):void;
