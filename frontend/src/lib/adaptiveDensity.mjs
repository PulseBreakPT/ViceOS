// Layout policy only: never modify route content, records, sources or spoiler rules.
import { pagePolicy } from "./sssIntelligence.mjs";
export const DENSITY_OPTIONS=[["adaptive","Adaptive (compact)"],["comfortable","Comfortable"]];
export const densityMode=value=>value==="comfortable"?"comfortable":"compact";
export function densityPolicy(route,slug,preference){
  const {intent}=pagePolicy(route,slug);
  return {mode:densityMode(preference),intent,template:slug?"detail":route?.template||"unknown",category:route?.entity||""};
}
export function catalogueView(value,textOnly=false){
  return textOnly?"text":value==="list"?"list":"grid";
}
export function sectionAnchors(sections,slugify){
  const used=new Set();
  return (sections||[]).map((section,i)=>{
    const base="sheet-content-"+(slugify(section.heading)||"section");
    let id=base,n=i+1;
    while(used.has(id))id=base+"-"+n++;
    used.add(id);
    return {section,id};
  });
}
