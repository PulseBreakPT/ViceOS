// Shared route/data intelligence. Pure functions; safe for tests and browser.
export const normalizePath = value => {
  if(typeof value !== "string" || !value.startsWith("/") || value.startsWith("//")) return "/";
  return value.replace(/\/+$/, "") || "/";
};
export function validManifest(m) {
  return !!m && Array.isArray(m.routes) && Array.isArray(m.sections) &&
    m.routes.some(r=>r?.path==="/") &&
    m.routes.every(r=>typeof r?.path==="string"&&r.path.startsWith("/")&&typeof r.title==="string"&&typeof r.template==="string") &&
    new Set(m.routes.map(r=>r.path)).size===m.routes.length &&
    m.sections.every(s=>typeof s?.id==="string"&&Array.isArray(s.routes));
}
export function createRouteIndex(manifest) {
  if(!validManifest(manifest)) return null;
  const byPath=Object.create(null),parents=Object.create(null),sectionById=Object.create(null);
  for(const r of manifest.routes){
    byPath[r.path]=r;
    if(r.detail&&r.entity&&r.template==="catalog") (parents[r.entity] ||= []).push(r);
  }
  for(const s of manifest.sections)sectionById[s.id]=s;
  return {...manifest,byPath,parents,sectionById};
}
export function resolveRoute(index,pathname){
  const path=normalizePath(pathname);
  const route=index?.byPath[path];
  if(route)return {path,route};
  const cut=path.lastIndexOf("/");
  const parent=index?.byPath[path.slice(0,cut)];
  if(!parent||!(parent.template==="collections"||(parent.detail&&["catalog","sheet"].includes(parent.template))))return {path};
  let slug;
  try {slug=decodeURIComponent(path.slice(cut+1));}catch{return {path};}
  if(!slug||slug==="."||slug===".."||slug.includes("/")||slug.includes("\\")||Array.from(slug).some(c=>c.charCodeAt(0)<32))return {path};
  return {path,parent,slug};
}
export function chooseParent(list,facets={}){
  const matched=list.filter(r=>r.match&&Object.keys(r.match).length&&Object.entries(r.match).every(([k,v])=>facets?.[k]===v));
  return matched.sort((a,b)=>Object.keys(b.match).length-Object.keys(a.match).length||a.path.localeCompare(b.path))[0] || list.find(r=>!r.match&&!r.preset?.length);
}
export function routeCrumbs(index,route){
  const out=[],seen=new Set();
  for(let r=route;r&&r.path!=="/"&&!seen.has(r.path);r=index?.byPath[r.parent]){
    seen.add(r.path);out.unshift([r.title,r.path]);
  }
  return out;
}
export function positiveInt(value,fallback=1,max=Number.MAX_SAFE_INTEGER){
  if(value==null||value==="")return fallback;
  const n=Number(value);
  return Number.isFinite(n)&&n>=1?Math.min(max,Math.floor(n)):fallback;
}
export function canonicalFilters(preset=[],filters=[]){
  const locked=new Set(preset.map(f=>f.split(":")[0]));
  const valid=f=>typeof f==="string"&&/^[a-z_]+:.+$/i.test(f);
  return [...new Set([...preset.filter(valid),...filters.filter(f=>valid(f)&&!locked.has(f.split(":")[0]))])];
}
export const normalizeSearch = value => String(value??"").normalize("NFKD").replace(/\p{M}/gu,"").toLowerCase().replace(/[^\p{L}\p{N}]+/gu," ").trim().replace(/\s+/g," ");
export function searchRelevance(query,title,secondary=""){
  const q=normalizeSearch(query),t=normalizeSearch(title),s=normalizeSearch(secondary);
  if(!q)return -1;
  if(t===q)return 0;
  if(t.startsWith(q))return 1;
  if(t.includes(q))return 2;
  const tokens=q.split(" ");
  if(tokens.every(x=>t.includes(x)))return 3;
  if(tokens.every(x=>(t+" "+s).includes(x)))return 4;
  return -1;
}
export function rankedRouteSearch(routes,query,limit=8,spoilers=false){
  return routes.filter(r=>r.path!=="/"&&(spoilers||!r.spoiler))
    .map(r=>({r,score:searchRelevance(query,r.title,(r.blurb||"")+" "+r.path)}))
    .filter(x=>x.score>=0).sort((a,b)=>a.score-b.score||a.r.title.localeCompare(b.r.title)||a.r.path.localeCompare(b.r.path))
    .slice(0,limit).map(x=>x.r);
}
export async function collectCatalogue(fetchPage,category){
  const first=await fetchPage(1);
  if(!Array.isArray(first?.items))throw Error("Invalid catalogue response");
  const pages=positiveInt(first.pages);
  // Batch requests to avoid flooding the browser or provider.
  const result=[...first.items];
  for(let i=2;i<=pages;i+=4){
    const batch=await Promise.all(Array.from({length:Math.min(4,pages-i+1)},(_,k)=>fetchPage(i+k)));
    for(const page of batch){if(!Array.isArray(page?.items))throw Error("Invalid catalogue page");result.push(...page.items);}
  }
  const unique=new Map();
  for(const item of result)if(item.category===category&&item.slug)unique.set(item.slug,item);
  return [...unique.values()];
}
