// SSS v1: shared, deterministic policies. No network, AI guesses or storage writes.
export const textKey = value => String(value ?? "").normalize("NFKD").replace(/\p{M}/gu,"").toLowerCase().replace(/[^\p{L}\p{N}]+/gu," ").trim().replace(/\s+/g," ");
const aliases = {cars:"vehicle",car:"vehicle",automobiles:"vehicle",automobile:"vehicle",vehicles:"vehicle",guns:"weapon",gun:"weapon",weapons:"weapon",achievements:"trophy",achievement:"trophy",trophies:"trophy",outfits:"clothing",outfit:"clothing",cash:"money",collectables:"collectible",collectibles:"collectible",collectable:"collectible",options:"settings"};
const words = s => textKey(s).split(" ").filter(Boolean);
const canonical = w => Object.prototype.hasOwnProperty.call(aliases,w)?aliases[w]:w;
function oneEdit(a,b) {
  if(a===b)return true;
  if(Math.abs(a.length-b.length)>1)return false;
  if(a.length===b.length){
    const dif=[...a].map((c,i)=>c!==b[i]?i:-1).filter(i=>i>=0);
    return dif.length===1||(dif.length===2&&dif[1]===dif[0]+1&&a[dif[0]]===b[dif[1]]&&a[dif[1]]===b[dif[0]]);
  }
  if(a.length>b.length)[a,b]=[b,a];
  let i=0;while(i<a.length&&a[i]===b[i])i++;
  return a.slice(i)===b.slice(i+1);
}
export function fuzzyTitle(query,title) {
  const q=words(query),t=words(title);
  if(!q.length||q.length>8||!t.length)return -1;
  const eq=(x,y)=>canonical(x)===canonical(y);
  const distinct=[...new Set(q.map(canonical))];
  const assign=(match)=> {
    const owners=new Map();
    function visit(i,seen){
      for(let j=0;j<t.length;j++)if(!seen.has(j)&&match(distinct[i],t[j])){
        seen.add(j);
        if(!owners.has(j)||visit(owners.get(j),seen)){owners.set(j,i);return true;}
      }
      return false;
    }
    return distinct.every((_,i)=>visit(i,new Set()));
  };
  if(assign(eq))return 5;
  // Bound fuzzy work; at most one typo across a multi-word query.
  if(distinct.some((word,i)=>assign((x,y)=>eq(x,y)||(x===word&&x.length>=4&&y.length>=4&&oneEdit(x,y)))))return 6;
  return -1;
}
const groups={
  home:"overview",hub:"overview",catalog:"catalogue",detail:"dossier",sheet:"reference",article:"editorial",
  map:"map",media:"media",music:"media",songs:"media",story:"editorial",walkthrough:"editorial",chapters:"editorial",
  about:"editorial",coverage:"reference",online:"reference",editions:"reference",answers:"reference",
  dashboard:"progress",tracker:"progress",planner:"tool",tour:"tool",collections:"catalogue",checklist:"progress",
  "progress-compare":"tool",compare:"tool",tiers:"tool",bestfor:"tool",budget:"tool",money:"tool",heists:"reference",heist:"tool",
  "game-statistics":"reference",quiz:"game",trivia:"game",daily:"game",truefalse:"game",leaderboards:"game",
  account:"account",profile:"account",favorites:"account",history:"account",settings:"account",notifications:"account",saved:"account",stats:"account"
};
export function pagePolicy(route,slug) {
  const template=route?.template||"unknown";
  const intent=slug?"dossier":groups[template]||(template.startsWith("game-")?"game":"reference");
  return {intent, density:["editorial","dossier","reference"].includes(intent)?"reading":"adaptive",
    banner:!slug, media: ["catalogue","media","dossier"].includes(intent)?"responsive":"standard"};
}
export function titleSize(title) {
  const s=String(title||"").trim();
  return s.length<=14?"d1":s.length<=30?"d2":"d3";
}
export function uniqueEntries(items,category) {
  const seen=new Set();
  return (Array.isArray(items)?items:[]).filter(e=>{
    if(!e||typeof e.slug!=="string"||!e.slug||typeof e.category!=="string"||(category&&e.category!==category))return false;
    const k=e.category+"/"+e.slug;
    if(seen.has(k))return false;seen.add(k);return true;
  });
}
export function rankedRelated(route,routes,allowSpoilers=false) {
  const explicit=new Set(Array.isArray(route?.related)?route.related:[]);
  const children=new Set(Array.isArray(route?.children)?route.children:[]);
  return (Array.isArray(routes)?routes:[]).filter(r=>r?.path&&r.path!==route?.path&&(allowSpoilers||!r.spoiler))
    .map((r,i)=>({r,i,score:explicit.has(r.path)?0:children.has(r.path)?1:r.path===route?.parent?2:r.entity&&r.entity===route?.entity?3:r.parent===route?.parent?4:5}))
    .sort((a,b)=>a.score-b.score||a.i-b.i).map(x=>x.r);
}
export function facetOptions(counts={},selected=[]) {
  const chosen=new Set(selected);
  return Object.entries({...Object.fromEntries(selected.map(v=>[v,0])),...counts}).filter(([v,n])=>v&&(chosen.has(v)||(Number.isFinite(n)&&n>0)))
    .sort((a,b)=>Number(chosen.has(b[0]))-Number(chosen.has(a[0]))||String(a[0]).localeCompare(String(b[0])));
}
// Each row is traversed once. With disjunctive facets, counts exclude their
// own dimension but respect every other active dimension and the search.
export function contextualFacets(rows,filters,match) {
  const facets=Object.create(null),active=[...filters];
  for(const row of rows){
    if(match&&!match(row))continue;
    let failed=null, multiple=false;
    for(const [key,values] of active){
      if(values.includes(String(row.facets?.[key])))continue;
      if(failed!==null){multiple=true;break;}
      failed=key;
    }
    if(multiple)continue;
    for(const [key,val] of Object.entries(row.facets||{})){
      if((failed!==null&&failed!==key)||val==null||val==="")continue;
      const bucket=facets[key] ||= Object.create(null);
      bucket[String(val)]=(bucket[String(val)]||0)+1;
    }
  }
  return facets;
}
export function safeSummary(value) {
  // Preserve the supplied text; normalize whitespace only, never invent a summary.
  return typeof value==="string"?value.trim().replace(/\s+/g," "):"";
}
export function imageIdentity(src) {
  if(typeof src!=="string"||!src.trim())return null;
  if(src.startsWith("viceos-official:"))return src;
  try {
    const u=new URL(src,"https://www.rockstargames.com");
    if(!["https:","http:"].includes(u.protocol))return null;
    if(["www.rockstargames.com","rockstargames.com","media-rockstargames-com.akamaized.net"].includes(u.hostname)){
      for(const k of ["akim","imdensity","imwidth"])u.searchParams.delete(k);
    }
    return u.href;
  }catch{return null;}
}
