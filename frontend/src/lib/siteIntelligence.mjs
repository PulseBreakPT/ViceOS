import { fuzzyTitle, textKey, uniqueEntries } from "./sssIntelligence.mjs";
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
  const valid=f=>typeof f==="string"&&/^[a-z_]+:.+$/i.test(f)&&f.slice(f.indexOf(":")+1).trim().length>0;
  const fixed=(Array.isArray(preset)?preset:[]).filter(valid);
  const locked=new Set(fixed.map(f=>f.split(":")[0]));
  return [...new Set([...fixed,...(Array.isArray(filters)?filters:[]).filter(f=>valid(f)&&!locked.has(f.split(":")[0]))])];
}
export const normalizeSearch = textKey;
export function searchRelevance(query,title,secondary=""){
  const q=normalizeSearch(query),t=normalizeSearch(title),s=normalizeSearch(secondary);
  if(!q)return -1;
  if(t===q)return 0;
  // Short queries match complete words or word prefixes, not arbitrary infixes.
  const tokens=[...new Set(q.split(" "))], titleWords=t.split(" "), allWords=(t+" "+s).split(" ");
  const match=(word,list)=>list.some(v=>v===word||(word.length>=2&&v.startsWith(word)));
  if(t.startsWith(q))return 1;
  if(q.length>=3&&t.includes(q))return 2;
  if(tokens.every(x=>match(x,titleWords)))return 3;
  if(tokens.every(x=>match(x,allWords)))return 4;
  return fuzzyTitle(q,t);
}
// A short, curated set of player terms for the most common destinations.
// These explain how players ask for a page; they do not create new routes.
const ROUTE_TERMS={
  "/map":"mapa mapa 2d mapa interativo interactive map",
  "/3d":"mapa 3d mapa tridimensional",
  "/guides":"guia guias ajuda tutoriais dicas",
  "/guides/enterable-buildings":"interiores plantas edifícios exploráveis floor plans",
  "/guides/best-settings":"definições configurações legendas acessibilidade resolução settings",
  "/guides/controls":"controlos comandos controller buttons",
  "/guides/patch-symptom-checks":"erros problemas falhas bugs troubleshooting",
  "/garage/vehicles":"carro carros veículos motos automóveis",
  "/garage/weapons":"arma armas armamento",
  "/garage/compare":"comparar carros comparar veículos vehicle comparison",
  "/track/missions":"missões principais missões da história main missions",
  "/track/trophies":"trofeu troféus platina trophies",
  "/track":"completar 100 por cento progresso",
  "/collectibles":"colecionáveis colecionaveis coleções",
  "/patches":"atualização atualizações notas da atualização update notes",
  "/cheats":"códigos truques cheats códigos batota",
  "/more/radio":"rádio rádios estações radio stations",
};
// Only these verified full phrases are expanded, and only when matching page routes.
// Search fields, URLs, catalogue matching and spoiler filtering keep their original inputs.
const ROUTE_QUERY_ALIASES = new Map([
  ["quero comparar carros", "comparar carros"],
  ["plantas dos interiores", "plantas interiores"],
  ["onde encontrar plantas dos interiores", "plantas interiores"],
  ["edifícios onde posso entrar", "edifícios exploráveis"],
  ["mapa em 3D", "mapa 3d"],
  ["códigos de batota", "códigos batota"],
  ["quero completar o jogo a 100%", "completar 100 por cento"],
].map(([phrase,terms])=>[textKey(phrase),textKey(terms)]));
function routeQueryTerms(value){
  const key=textKey(value);
  return ROUTE_QUERY_ALIASES.get(key)??key;
}
export const routeSearchTerms = route => [route.path, route.blurb, ROUTE_TERMS[route.path]].filter(Boolean).join(" ");
export function routeMatchesWords(route,query,context=""){
  const tokens=routeQueryTerms(query).split(" ").filter(Boolean);
  if(!tokens.length)return true;
  const words=textKey([route.title,routeSearchTerms(route),context].join(" ")).split(" ");
  return tokens.every(token=>words.some(word=>word===token||(token.length>=2&&word.startsWith(token))));
}
export function rankedRouteSearch(routes,query,limit=8,spoilers=false){
  const terms=routeQueryTerms(query);
  return routes.filter(r=>r.path!=="/"&&(spoilers||!r.spoiler))
    .map(r=>({r,score:searchRelevance(terms,r.title,routeSearchTerms(r))}))
    .filter(x=>x.score>=0).sort((a,b)=>a.score-b.score||a.r.title.localeCompare(b.r.title)||a.r.path.localeCompare(b.r.path))
    .slice(0,limit).map(x=>x.r);
}
export async function collectCatalogue(fetchPage,category){
  const first=await fetchPage(1);
  if(!Array.isArray(first?.items)||(first.page!=null&&Number(first.page)!==1))throw Error("Invalid catalogue response");
  const pages=positiveInt(first.pages,1,10000);
  if(first.pages>10000)throw Error("Catalogue page count exceeds safety limit");
  // Batch requests to avoid flooding the browser or provider.
  const result=[...first.items];
  for(let i=2;i<=pages;i+=4){
    const batch=await Promise.all(Array.from({length:Math.min(4,pages-i+1)},(_,k)=>fetchPage(i+k)));
    for(const [offset,page] of batch.entries()){
      if(!Array.isArray(page?.items))throw Error("Invalid catalogue page");
      if(page.page!=null&&Number(page.page)!==i+offset)throw Error("Catalogue returned an unexpected page");
      if(page.pages!=null&&Number(page.pages)!==pages)throw Error("Catalogue changed during collection; retry");
      result.push(...page.items);
    }
  }
  return uniqueEntries(result,category);
}

/** Unknown numeric values always sort last, including descending sorts. */
export function compareKnown(a,b,direction=1,numeric=false){
  const known=v=>numeric?typeof v==="number"&&Number.isFinite(v):typeof v==="string"&&v.trim().length>0;
  const ak=known(a),bk=known(b);
  if(ak!==bk)return ak?-1:1;
  if(!ak)return 0;
  return direction*(numeric?(a-b):a.localeCompare(b,undefined,{numeric:true,sensitivity:"base"}));
}
/** Related dossiers require actual shared facets, with more specific matches first. */
export function relatedDossiers(entry,rows,spoilers=false,limit=8){
  if(!entry||(!spoilers&&(entry.spoiler||entry.masked)))return [];
  const weights={class:5,type:5,chapter:5,category:4,grade:2,region:3,genre:4,group:4,source:1,manufacturer:4,area:3,collection:5,role:3};
  return uniqueEntries(rows,entry.category).filter(e=>e.slug!==entry.slug&&(spoilers||(!e.spoiler&&!e.masked)))
    .map(e=>({e,score:Object.entries(weights).reduce((sum,[key,w])=>{
      const v=entry.facets?.[key];
      return sum+(typeof v==="string"&&v.trim()&&!/^(unknown|not documented|n\/a|—)$/i.test(v)&&e.facets?.[key]===v?w:0);
    },0)})).filter(x=>x.score>0)
    .sort((a,b)=>b.score-a.score||String(a.e.name||"").localeCompare(String(b.e.name||""))||a.e.slug.localeCompare(b.e.slug))
    .slice(0,limit).map(x=>x.e);
}
