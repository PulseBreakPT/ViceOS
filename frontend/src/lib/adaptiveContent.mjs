import { pagePolicy } from "./sssIntelligence.mjs";
const visual=new Set(["vehicles","weapons","characters","animals","properties","clothes","clothing","outfits","accessories"]);
const progress=new Set(["collectibles","trophies","achievements","challenges"]);
const sequential=new Set(["missions","chapters","patches","endings","epilogues"]);
const imageGallery=new Set(["media","wallpapers","artists","radio","brands"]);
const tables=new Set(["compare","tiers","bestfor","budget","money","progress-compare","game-statistics"]);
export function adaptiveContentPolicy(route,slug){
  const base=pagePolicy(route,slug), entity=route?.entity||route?.rkey||"", template=route?.template||"", path=route?.path||"";
  let format="editorial";
  if(slug)format="editorial";
  else if(template==="map"||path==="/3d")format="map";
  else if(tables.has(template))format="data";
  else if(template==="home"||base.intent==="game")format="feature";
  else if(progress.has(entity)||base.intent==="progress")format="progress";
  else if(sequential.has(entity)||["story","chapters","walkthrough"].includes(template))format="timeline";
  else if(visual.has(entity))format="visual";
  else if(imageGallery.has(entity)||base.intent==="media")format="gallery";
  else if(base.intent==="catalogue"||template==="hub"||base.intent==="account")format="list";
  return {...base,format,routeLinks:"list",hubList:template==="hub"&&!["/play","/garage"].includes(path),version:"3.0"};
}
export const routeLinkPresentation=({feature=false}={})=>feature?"feature":"list";
export const hubUsesList=route=>adaptiveContentPolicy(route).hubList||route?.path==="/tools";
export const knownField=value=>value!==null&&value!==undefined&&String(value).trim()!==""&&!/^(unknown|not documented|n\/a|—)$/i.test(String(value).trim());
export const uniqueLinks=paths=>[...new Set(paths.filter(p=>typeof p==="string"&&p.startsWith("/")))];
