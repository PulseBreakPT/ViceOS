import { createReader as createRecordReader } from "./recordShards.mjs";
import { readStaticMapDetail } from "./mapDetails.mjs";
import { contextualFacets, uniqueEntries } from "./sssIntelligence.mjs";
import { positiveInt, searchRelevance, compareKnown, relatedDossiers } from "./siteIntelligence.mjs";
import { cleanQuestions, validBar } from "./pageIntelligence.mjs";
import { BEST_TIER_SORT, sortByOverallTier } from "./rankingPalette.mjs";
import { createGtaTownClient } from "./gtatownLive.mjs";
import { createDisplayProjection } from "./gtatownDisplay.mjs";
import { makeLiveEditorial } from "./liveEditorial.mjs";
import { standoutEditorial } from "./standoutEditorial.mjs";
import { weaponVariantEditorial } from "./weaponVariantEditorial.mjs";
import { progressEditorial } from "./progressEditorial.mjs";
// Read-only GitHub Pages transport. Uses the same source snapshots as FastAPI.
export const STATIC_DATA_BASE = (process.env.PUBLIC_URL || "").replace(/\/+$/, "") + "/data";
const cache = new Map();
const fail = (status, message) => Object.assign(new Error(message), { response: { status, data: { detail: message } } });
const staticFile = (path, {timeout: timeoutMs = 20000} = {}) => {
  if (!cache.has(path)) {
    const controller=new AbortController();
    const timeout=setTimeout(()=>controller.abort(),timeoutMs);
    const promise = fetch(STATIC_DATA_BASE + "/" + path + ".json", {cache:"no-cache",signal:controller.signal}).then(r => {
      if (!r.ok) throw fail(r.status, "Data unavailable: " + path);
      return r.json();
    }).catch(e => { cache.delete(path); throw e; }).finally(()=>clearTimeout(timeout));
    cache.set(path, promise);
  }
  return cache.get(path);
};
// This is an experimental path only; the verified production configuration
// continues to use the standing redistribution gate.
const live = process.env.REACT_APP_GTA_TOWN_DISPLAY_ONLY === "true"
  ? createDisplayProjection({local:staticFile,provider:createGtaTownClient()}) : null;
const json = (path) => {
  if (!live) return staticFile(path);
  if (path === "meta") return live.meta();
  if (path === "search-index") return live.index();
  if (path === "routes") return live.routes();
  if (path === "collections") return live.collections();
  if (path.startsWith("catalog/")) return live.catalogue(decodeURIComponent(path.slice(8)));
  return staticFile(path);
};
// Only isolated static previews currently provide this exact-export manifest.
function releaseRecordManifest() {
  try {
    return JSON.parse(process.env.REACT_APP_RECORD_SHARDS || "null");
  } catch {
    return null;
  }
}
const readRecord = createRecordReader(staticFile, releaseRecordManifest());
const own = (obj, key) => Object.prototype.hasOwnProperty.call(obj, key) ? obj[key] : undefined;
const slugify = s => String(s).toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "");
const mask = (entry, spoilers, full = true) => {
  const { search, rev, retired, masked_name, ...rest } = entry;
  if (!full) { delete rest.extra; delete rest.fields; }
  if (entry.spoiler && !spoilers) {
    Object.assign(rest, { name: masked_name || "Hidden — spoiler", summary: null, masked: true, fields: [], stats: {} });
    delete rest.extra;
    delete rest.image;
    delete rest.image_caption;
    delete rest.subtitle;
  }
  return rest;
};
const cmp = (a, b) => a === b ? 0 : a == null ? -1 : b == null ? 1 : a < b ? -1 : 1;
const rank = (a,b) => cmp(a.pin,b.pin) || cmp(a.order,b.order) || cmp(a.name,b.name);
const shuffle = (a, rng = Math.random) => {
  const out = [...a];
  for(let i=out.length-1;i>0;i--) { const j=Math.floor(rng()*(i+1)); [out[i],out[j]]=[out[j],out[i]]; }
  return out;
};
const seeded = (seed) => {
  if(!seed) return Math.random;
  let n=2166136261;
  for(const c of seed) n=Math.imul(n^c.charCodeAt(0),16777619);
  return () => { n=(Math.imul(n,1664525)+1013904223)|0; return (n>>>0)/4294967296; };
};
async function questions(params) {
  const optionalCatalogue = (key) => json("catalog/" + key).catch(error => {
    if (!live) throw error;
    return [];
  });
  const [off, vehicles, weapons] = await Promise.all([json("official"), optionalCatalogue("vehicles"), optionalCatalogue("weapons")]);
  const rng=seeded(params.get("seed")), qs=[];
  const add=(topic,prompt,pool,correct,explain=null,source=null)=>{
    if(!correct) return;
    const others=shuffle([...new Set(pool.filter(x=>x&&x!==correct))],rng);
    if(others.length<3) return;
    const options=shuffle([...others.slice(0,3),correct],rng);
    qs.push({topic,prompt,options,answer:options.indexOf(correct),explain,source});
  };
  const chars=off.characters, regions=off.regions, radio=off.radio, tracks=off.album.tracks;
  for(const c of chars) {
    if(c.quotes?.length) add("Characters","Who says: “"+c.quotes[0]+"”",chars.map(x=>x.name),c.name,c.tagline);
    add("Characters","Which character is introduced with: “"+c.tagline+"”",chars.map(x=>x.name),c.name,c.intro);
  }
  for(const r of regions) {
    add("Locations","Which region is described as: “"+r.tagline+"”",regions.map(x=>x.name),r.name,r.body);
    add("Locations","Which region carries the line “"+r.eyebrow+"”?",regions.map(x=>x.name),r.name,r.tagline);
  }
  for(const st of radio) {
    add("Radio","Which station is hosted by "+st.hosts+"?",radio.map(x=>x.name),st.name,st.description);
    add("Radio","What does "+st.name+" play?",radio.map(x=>x.genre),st.genre,st.description);
  }
  for(const t of tracks) add("Music","Who performs “"+t.title+"”?",tracks.map(x=>x.artist),t.artist);
  for(const [topic,rows,key] of [["Vehicles",vehicles,"manufacturer"],["Weapons",weapons,"class"]]) {
    const known=rows.filter(e=>!e.spoiler&&e.facets?.[key]);
    for(const e of known) add(topic,topic==="Vehicles"?"Which manufacturer makes the "+e.name+"?":"Which weapon class does the "+e.name+" belong to?",known.map(x=>x.facets[key]),e.facets[key],null,e.source);
  }
  const topics=["Characters","Locations","Radio","Music","Vehicles","Weapons"];
  let selected=shuffle(cleanQuestions(qs).filter(q=>!params.get("topic")||q.topic===params.get("topic")),rng);
  const n=Math.max(3,positiveInt(params.get("n"),10,20));
  const focus=params.get("focus")?.split(",")||[];
  if(focus.length){const first=selected.filter(q=>focus.includes(q.topic)).slice(0,Math.floor(n/2));selected=shuffle([...first,...selected.filter(q=>!first.includes(q)).slice(0,n-first.length)],rng);}
  return {questions:selected.slice(0,n),topics};
}
async function request(path) {
  const url = new URL(path, "https://viceos.invalid"), p=url.searchParams;
  const [kind, cat, id]=url.pathname.split("/").filter(Boolean).map(decodeURIComponent);
  const spoilers=p.get("spoilers")==="true";
  if(kind==="catalog"&&cat) {
    const rows=uniqueEntries(await json("catalog/"+encodeURIComponent(cat)).catch(e=>{if(e.response?.status===404)return [];throw e;}),cat);
    if(id) {
      const entity=rows.find(e=>e.slug===id);
      if(!entity)throw fail(404,"Not found");
      const related=relatedDossiers(entity,rows,spoilers).map(e=>mask(e,spoilers,false));
      const shown=mask(entity,spoilers);
      const eligible=Boolean(entity.record||(live&&["vehicles","weapons","missions","challenges","trophies"].includes(cat)));
      const original=await readRecord(cat,id,{eligible,masked:shown.masked});
      const links=[], areas=[];
      if(!shown.masked){
        const f=entity.facets||{}, want=[];
        if(["vehicles","weapons"].includes(cat)&&f.manufacturer)want.push(["Manufacturer","brands",slugify(f.manufacturer)+"-"+cat]);
        if(cat==="characters"&&f.region)want.push(["Region","locations",slugify(f.region)]);
        if(cat==="missions")for(const [n,s] of [["Jason","jason-duval"],["Lucia","lucia-caminos"]])if([n,"Both","Either"].includes(f.protagonist))want.push(["Played as","characters",s]);
        if(f.area)want.push(["District","locations",slugify(f.area)]);
        const all=await json("search-index");
        for(const [label,c,s] of want){const e=all.find(x=>x.category===c&&x.slug===s);if(e&&(spoilers||!e.spoiler))links.push({label,category:c,slug:s,name:e.name,facets:e.facets});}
        if(cat==="locations"){const area=entity.extra?.district||entity.name, counts={};for(const e of all)if((spoilers||!e.spoiler)&&e.facets?.area===area)counts[e.category]=(counts[e.category]||0)+1;for(const [category,count] of Object.entries(counts))areas.push({category,count,area});areas.sort((a,b)=>b.count-a.count);}
      }
      let record=live&&!shown.masked?makeLiveEditorial(entity,rows,original):original;
      if(live&&!shown.masked&&["missions","challenges","trophies"].includes(cat)){
        const crossCategory=cat==="missions"?"trophies":cat==="trophies"?"missions":null;
        const cross=crossCategory?await json("catalog/"+crossCategory).catch(()=>[]):[];
        record=progressEditorial(entity,rows,cross,record,spoilers);
      }
      if(live&&!shown.masked&&cat==="vehicles")record=standoutEditorial(entity,rows,record,spoilers);
      if(live&&!shown.masked&&cat==="weapons")record=weaponVariantEditorial(entity,rows,record,spoilers);
      return {entity:shown,record,related,links,areas};
    }
    const filters=new Map();
    for(const f of p.getAll("f")){const i=f.indexOf(":");if(i>0){const k=f.slice(0,i);if(!filters.has(k))filters.set(k,[]);filters.get(k).push(f.slice(i+1));}}
    const q=(p.get("q")||"").trim().toLowerCase(),max=p.has("max_price")?Number(p.get("max_price")):null;
    const matchesText=e=>(!q||((spoilers||!e.spoiler)&&searchRelevance(q,e.name,e.search)>=0))&&(max===null||(!e.spoiler&&e.price>0&&e.price<=max));
    const matching=rows.filter(matchesText);
    const list=matching.filter(e=>[...filters].every(([k,v])=>v.includes(String(e.facets?.[k]))));
    const facets=p.get("facets")==="true"?contextualFacets(matching,filters,e=>spoilers||!e.spoiler):undefined;
    const sort=p.get("sort")||"default", field=sort.replace(/^-/,""), direction=sort.startsWith("-")?-1:1;
    const numeric=field!=="name";
    const val=e=>!spoilers&&(e.spoiler||e.masked)?null:field.startsWith("stats.")?e.stats?.[field.slice(6)]:e[field];
    if(sort===BEST_TIER_SORT && ["vehicles","weapons"].includes(cat)) {
      const overall=live ? await live.tiers(cat,"overall") : (await json("tiers/"+cat)).overall.all;
      list.splice(0,list.length,...sortByOverallTier(list,{[cat]:overall}));
    } else list.sort(["name","count","price"].includes(field)||field.startsWith("stats.")?(a,b)=>compareKnown(val(a),val(b),direction,numeric)||cmp(!spoilers&&a.spoiler?null:a.name,!spoilers&&b.spoiler?null:b.name)||cmp(a.slug,b.slug):rank);
    const page=positiveInt(p.get("page")),limit=positiveInt(p.get("limit"),24,100);
    return {items:list.slice((page-1)*limit,page*limit).map(e=>mask(e,spoilers,p.get("full")==="true")),total:list.length,page,pages:Math.max(1,Math.ceil(list.length/limit)),...(facets?{facets}:{})};
  }
  if(kind==="search"){
    const q=(p.get("q")||"").trim().slice(0,120),per=positiveInt(p.get("per"),6,20),groups=new Map();
    const matches=uniqueEntries(await json("search-index")).filter(e=>spoilers||!e.spoiler).map(e=>({e,score:searchRelevance(q,e.name,e.search)})).filter(x=>x.score>=0).sort((a,b)=>a.score-b.score||cmp(a.e.name,b.e.name)||cmp(a.e.slug,b.e.slug)).slice(0,600);
    for(const hit of matches){const {e}=hit;if(!groups.has(e.category))groups.set(e.category,[]);groups.get(e.category).push(hit);}
    return {q:p.get("q"),total:matches.length,groups:[...groups].map(([category,items])=>({category,total:items.length,best:items[0].score,items:items.slice(0,per).map(({e})=>mask(e,spoilers,false))})).sort((a,b)=>a.best-b.best||b.total-a.total)};
  }
  if(kind==="page"){const data=own(await json("pages"),p.get("path"));if(!data)throw fail(404,"Not found");return data;}
  if(kind==="records"){const data=own(await json("records"),cat+"/"+id);if(!data)throw fail(404,"Not found");return data;}
  if(kind==="map"&&cat==="pins"&&id){const data=await readStaticMapDetail(json,id);if(!data)throw fail(404,"Not found");return data;}
  if(kind==="tiers" && live) {
    const result=await live.tiers(cat,p.get("by")||"overall",p.get("group"));
    if(!result)throw fail(404,"Unknown stat");
    return result;
  }
  if(kind==="tiers"){const data=own(await json("tiers/"+cat),p.get("by")||"overall");if(!data)throw fail(404,"Unknown stat");return p.get("group")?own(data.groups,p.get("group"))||{total:0,tiers:[]} :data.all;}
  if(kind==="progress-index"){
    const categories=["missions","trophies","challenges","vehicles","outfits"];
    const [lists,map]=await Promise.all([Promise.all(categories.map(c=>json("catalog/"+c))),json("map/pins")]);
    const entities=Object.fromEntries(categories.map((c,i)=>[c,lists[i].filter(e=>e.category===c).map(e=>e.slug)]));
    const kinds=map.kinds.map(k=>({key:k.key,name:k.name,colour:k.colour,group:k.group,ids:[]}));
    for(const pin of map.pins)if(kinds[pin[1]])kinds[pin[1]].ids.push(pin[0]);
    return {entities,kinds};
  }
  if(kind==="quiz")return questions(p);
  if(kind==="play"&&cat==="true-false"){const data=await questions(p);return {statements:data.questions.map(q=>{const truth=Math.random()<.5;const i=truth?q.answer:(q.answer+1)%q.options.length;return {topic:q.topic,statement:q.prompt+" — "+q.options[i],answer:truth,explain:truth?null:q.options[q.answer],source:q.source};})};}
  if(kind==="play"&&cat==="rank"){const stats=[["speed","Speed"],["acceleration","Acceleration"],["handling","Handling"],["offroad","Off-road"],["strength","Strength"]];const [stat,label]=shuffle(stats)[0];const seen=new Set(),items=[];for(const e of shuffle(await json("catalog/vehicles"))){const value=e.stats?.[stat];if(!e.spoiler&&validBar(value)&&!seen.has(value)){seen.add(value);items.push({slug:e.slug,category:e.category,name:e.name,subtitle:e.subtitle,facets:e.facets,value,source:e.source});if(items.length===4)break;}}return {stat,label,items};}
  if(["meta","official","routes","coverage","heists","answers","collections"].includes(kind)&&!cat)return json(kind);
  if(kind==="map"&&["geometry","pins"].includes(cat))return json("map/"+cat);
  if(kind==="reports"&&cat)return json("reports/"+encodeURIComponent(cat));
  throw fail(404,"Endpoint not available in static edition");
}
export const staticHttp = {
  get: async path => ({data:await request(path),status:200}),
  post: async () => { throw fail(503,"Messages require the live API"); }
};
