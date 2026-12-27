import {Vector3} from "three";

const rad=Math.PI/180;
const dayMs=86_400_000;
export function daysInYear(year:number) {
  return (Date.UTC(year+1,0,1)-Date.UTC(year,0,1))/dayMs;
}

export function doyToMonthDay(year:number,doy:number) {
  const dt=new Date(Date.UTC(year,0,Math.max(1,Math.min(daysInYear(year),Math.round(doy)))));
  return {month:dt.getUTCMonth()+1,day:dt.getUTCDate(),iso:dt.toISOString().slice(0,10)};
}

// NOAA solar calculator equations (Meeus). Geometric center of the sun,
// east-positive longitude, no atmospheric refraction or local horizon mask.
// https://gml.noaa.gov/grad/solcalc/calcdetails.html
function ephemeris(utc:number) {
  const t=(utc/dayMs+2440587.5-2451545)/36525;
  const l=(280.46646+t*(36000.76983+0.0003032*t))*rad;
  const m=(357.52911+t*(35999.05029-0.0001537*t))*rad;
  const e=0.016708634-t*(0.000042037+0.0000001267*t);
  const c=(Math.sin(m)*(1.914602-t*(0.004817+0.000014*t))+
    Math.sin(2*m)*(0.019993-0.000101*t)+Math.sin(3*m)*0.000289)*rad;
  const omega=(125.04-1934.136*t)*rad;
  const lambda=l+c-(0.00569+0.00478*Math.sin(omega))*rad;
  const ob=(23+(26+(21.448-t*(46.815+t*(0.00059-t*0.001813)))/60)/60+
    0.00256*Math.cos(omega))*rad;
  const y=Math.tan(ob/2)**2;
  const minutes=4/rad*(y*Math.sin(2*l)-2*e*Math.sin(m)+4*e*y*Math.sin(m)*Math.cos(2*l)
    -0.5*y*y*Math.sin(4*l)-1.25*e*e*Math.sin(2*m));
  return {minutes,declination:Math.asin(Math.sin(ob)*Math.sin(lambda))};
}

export function eventHour(iso:string,longitude:number) {
  if(!/(?:Z|[+-]\d\d:\d\d)$/.test(iso))throw Error("Missing UTC offset");
  const utc=Date.parse(iso);
  if(!Number.isFinite(utc))throw Error("Invalid event");
  const minutes=utc/60000+4*longitude+ephemeris(utc).minutes;
  return ((Math.round(minutes)%1440)+1440)%1440/60;
}

// Bounded illustration on the date of the event. No restoration time is inferred.
export function isJulyBlackout(year:number,doy:number,solarHour:number,lon:number) {
  return year===1977 && doy===194 &&
    Math.round(solarHour*60)>=Math.round(60*eventHour("1977-07-13T21:36:00-04:00",lon)) &&
    Math.round(solarHour*60)<Math.round(60*eventHour("1977-07-14T00:00:00-04:00",lon));
}

export function computeSolarPosition(latDeg:number,lonDeg:number,doy:number,solarHour:number,year:number) {
  const mean=Date.UTC(year,0,doy)+(solarHour*60-4*lonDeg)*60000;
  let utc=mean;
  for(let i=0;i<3;i++)utc=mean-ephemeris(utc).minutes*60000;
  const dec=ephemeris(utc).declination;
  const h=(solarHour-12)*15*rad, lat=latDeg*rad;
  const east=-Math.cos(dec)*Math.sin(h);
  const north=Math.sin(dec)*Math.cos(lat)-Math.cos(dec)*Math.cos(h)*Math.sin(lat);
  const up=Math.sin(dec)*Math.sin(lat)+Math.cos(dec)*Math.cos(h)*Math.cos(lat);
  const elevationDeg=Math.atan2(up,Math.hypot(east,north))/rad;
  const azimuthDeg=(Math.atan2(east,north)/rad+360)%360;
  return {azimuthDeg,elevationDeg,utc,dir:new Vector3(east,up,-north).normalize()};
}
