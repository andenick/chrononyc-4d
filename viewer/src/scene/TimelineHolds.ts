// A changing BIN is not a longitudinal building identifier. Suppress the
// ambiguous interval in ordinary views. Mixed-date coverage remains inspectable.
// See research/r1/fifth/{atlas,pilots} for municipal evidence and overlap pairs.
type Hold={from:number;through:number;note:string};
const overlapMN:Hold={
  from:2000,through:2003,
  note:"BIN 1085790 · Current and former outlines overlap. The new-building job cites another lot. Both outlines are withheld in 2000–03."
};
const overlapQN:Hold={
  from:2000,through:2007,
  note:"Overlapping outlines on adjacent lots 13 and 14. DOB 400612690 and 421018035 concern different buildings. Both shapes withheld in 2000–07."
};
const rebuild:Hold={
  from:2011,through:2012,
  note:"DOB 420164119 and 420164128 record demolition in 2010. New building 420092278 has a 2012 final certificate. Both shapes withheld in 2011–12."
};
const boston:Hold={
  from:2005,through:2005,
  note:"1490 Boston Road · Demolition 200921244 signed off and new building 200920879 permitted in 2005. Both current lot 51 shapes are withheld for that year. Completion unresolved."
};
export const transitions:Record<string,Hold>={
  // Annual massing hypotheses. Keep inventory and job dates separate.
  // See docs/program/R1N_PILOTS.md and research/r1/fourteenth/change/decision.json.
  "bldg_bx_b2977_2124572":{
    from:2003,through:2013,
    note:"1554 Minford · Job 200738835 proposed one story. Vertical enlargement 201055366 and survey heights support a taller proxy by 2014. Its exact completion is unknown."
  },
  "bldg_bx_b2977_2124436":{
    from:2003,through:2013,
    note:"Job 200738844 names 1556 Minford and proposes one story. A later high roof appears in the 2013–14 survey. The 1554 alteration cannot date this neighbor."
  },
  "bldg_bk_b1172_3395389":{
    from:2006,through:2009,
    note:"Job 302083849 was permitted in 2006. The southern end still appears irregular in 2008. Use the 2010 roof as a comparison only. A 2012 certificate cannot date first use."
  },
  "bldg_bx_b2965_2126638":{
    from:2022,through:2022,
    note:"Job X00541811 · The 2022 image may show work. Withhold the finished mass through the initial certificate year. A 2023 final certificate does not establish the roof date."
  },
  "bldg_bx_b2965_2010271":boston,
  "bldg_bx_b2965_2010272":boston,
  "bldg_bk_b1179_3029639":{
    from:0,through:2019,
    note:"DOB 321229782 records demolition in 2016. New building 320909059 received a temporary certificate in 2019. Current shape withheld through 2019."
  },
  "5zhs-2jue-922813-0":{
    from:0,through:2004,
    note:"DOB demolition 401520902 signed off in 2003. New building 401596144 signed off in 2004. Current shape withheld through 2004."
  },
  "5zhs-2jue-989383-0":{
    from:0,through:2006,
    note:"DOB 401469709 demolition signed off in 2003. New building 401481883 signed off in 2006. Current outline withheld through 2006."
  },
  "5zhs-2jue-962095-0":overlapMN,
  "ipkp-snf6-0-0bad78b66bbcd156-0":overlapMN,
  "5zhs-2jue-1255478-0":rebuild,
  "ipkp-snf6-265307-1e4b1e3eac2dcf38-0":rebuild,
  "5zhs-2jue-999004-0":overlapQN,
  "ipkp-snf6-595801-c099d3ff00f4ebc8-0":overlapQN,
};
export function contested(id:string,year:number){
  const interval=transitions[id];
  return !!interval && interval.from<=year && year<=interval.through;
}
