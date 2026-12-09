import { GTA_TOWN_CATEGORIES, toGtaTownEntry } from "./gtatownLive.mjs";

// Opt-in for an independently reviewed build only; never load the legacy
// generated data as a fallback for an unavailable display feed.
export const DISPLAY_ONLY = "gtatown-display-only-v1";
const upstreamCategories = new Set(GTA_TOWN_CATEGORIES);
const key = (row) => row.category + "/" + row.slug;
const slug = (value) => String(value).toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "");
const cmp = (a,b) => a === b ? 0 : a < b ? -1 : 1;
const rankStats = {
  vehicles: new Set(["overall","speed","acceleration","handling","offroad","strength"]),
  weapons: new Set(["overall","damage","fire_rate","accuracy","range"])
};
const tierGroup = {vehicles:"type",weapons:"class"};

const hasSource = (row) => {
  const name=row?.source?.name;
  if (name === "GTA Town") return true;
  try { return new URL(row?.source?.url).origin === "https://gtatown.com"; }
  catch { return false; }
};

function cleanRows(rows) {
  if (!Array.isArray(rows) || rows.some(hasSource)) throw new Error("Not an independently reviewed bootstrap");
  return rows;
}

function overlay(internal, live) {
  const rows=new Map(internal.map(row=>[key(row),row]));
  for (const row of live) {
    const id=key(row), authored=rows.get(id);
    rows.set(id, authored ? {...authored,...row,spoiler:row.spoiler||Boolean(authored.spoiler),
      ...(authored.record?{record:true,pin:0,editorial_summary:authored.editorial_summary||authored.summary}:{}),
      ...(authored.image?{image:authored.image,image_caption:authored.image_caption}:{})} : row);
  }
  return [...rows.values()];
}

const halveEven = (n) => n % 1 === 0.5 ? Math.floor(n) + (Math.floor(n) % 2) : Math.round(n);
export function displayTiers(rows, category, by, group) {
  if (!rankStats[category]?.has(by)) return null;
  const eligible=rows.filter(e=>e.category===category&&!e.spoiler&&(!group||e.facets[tierGroup[category]]===group));
  const ranked=eligible.flatMap(e=>{
    const values=by==="overall" ? Object.values(e.stats).filter(Number.isFinite) : [e.stats[by]].filter(Number.isFinite);
    if (!values.length) return [];
    return [{slug:e.slug,category,name:e.name,subtitle:e.subtitle,facets:e.facets,
      score:Number((values.reduce((sum,n)=>sum+n,0)/values.length).toFixed(2)),source:e.source}];
  }).sort((a,b)=>b.score-a.score||cmp(a.name,b.name));
  let start=0;
  const tiers=[["S",.10],["A",.30],["B",.60],["C",.85],["D",1]].map(([tier,share])=>{
    const end=tier==="D"?ranked.length:Math.max(start,halveEven(ranked.length*share));
    const items=ranked.slice(start,end); start=end; return {tier,items};
  });
  return {total:ranked.length,tiers};
}

export function displayCollections(rows) {
  const groups=new Map();
  for (const row of rows) {
    if (row.category!=="vehicles" || !row.facets.class) continue;
    const name=row.facets.class;
    if (!groups.has(name)) groups.set(name,{name,slug:slug(name),standout:0,slugs:[]});
    const item=groups.get(name);
    item.slugs.push(row.slug);
    item.standout += Number(row.facets.kind==="Standout");
  }
  return {items:[...groups.values()].sort((a,b)=>cmp(a.name,b.name))};
}

export function createDisplayProjection({local, provider, now=Date.now}) {
  const memory=new Map();
  const boot=async()=>{
    const data=await local("meta");
    if (data.catalogueDistribution!==DISPLAY_ONLY) throw new Error("Display-only mode requires a reviewed bootstrap");
    return data;
  };

  function live(category) {
    const old=memory.get(category);
    if (old && old.expires>now()) return old.promise;
    const promise=boot().then(()=>provider.load(category)).then(rows=>rows.map(r=>({...toGtaTownEntry(category,r),pin:1})))
      .catch(error=>{ if (memory.get(category)?.promise===promise) memory.delete(category); throw error; });
    memory.set(category,{promise,expires:now()+5*60*1000});
    return promise;
  }

  async function manufacturers() {
    const sets = await Promise.allSettled(["vehicles", "weapons"].map(live));
    return sets.flatMap((result, i) => {
      if (result.status !== "fulfilled") return [];
      const kind = i ? "weapons" : "vehicles";
      const label = i ? "Weapons" : "Vehicles";
      const groups = new Map();
      for (const row of result.value) {
        const name = row.facets.manufacturer;
        if (!name) continue;
        if (!groups.has(name)) groups.set(name, []);
        groups.get(name).push(row);
      }
      return [...groups].map(([name, rows]) => ({
        category: "brands", slug: slug(name) + "-" + kind, name,
        subtitle: i ? "Weapon manufacturer" : "Vehicle manufacturer",
        summary: rows.length + " " + kind + " in the database.",
        count: rows.length, pin: 1, order: 999, status: "community", spoiler: false,
        search: name.toLowerCase(), fields: [], stats: {}, facets: {type:label},
        extra:{models:rows.filter(r=>!r.spoiler).slice(0,40).map(({slug,name})=>({category:kind,slug,name}))},
        source:{name:"GTA Town",url:"https://gtatown.com/garage/" + kind},
      }));
    });
  }

  async function guides() {
    const specs = [
      {slug:"how-cheats-work",name:"How Cheats Work",theme:"plum",category:"cheats",to:"/cheats"},
      {slug:"trophy-roadmap",name:"Trophy & Achievement Roadmap",theme:"wine",category:"trophies",to:"/track/trophies"},
      {slug:"story-structure",name:"Story Structure",theme:"indigo",category:"missions",to:"/track/missions"},
    ];
    const out = await Promise.allSettled(specs.map(async ({slug,name,theme,category,to}) => {
      const rows = await live(category);
      if (!rows.length) return null;
      const documented = rows.filter(r=>!r.spoiler);
      const summary = category === "cheats" ? "Find a cheat, its available inputs and any limits on saving or trophies." :
        category === "trophies" ? "Plan your trophy run without revealing hidden objectives." :
        "Find where you are in the story and distinguish story tasks from full missions.";
      const sections = category === "cheats" ? [
        {h:"Find the code",p:[rows.filter(r=>r.extra.inputs?.length||r.extra.phone).length + " cheats have a published input sequence or phone number. Check each entry for its effect and unlock requirement."]},
        {h:"Keep a clean save",p:["Check the saving and trophy restrictions on the cheat before using it."]},
      ] : category === "trophies" ? [
        {h:"Plan your run",p:[rows.length + " trophies are listed. Hidden names and descriptions stay masked unless you enable spoilers."]},
        {h:"Missable trophies",p:[documented.length ? "Check each trophy entry for missable requirements before advancing." : "Use the spoiler setting if you want to check hidden requirements."]},
      ] : [{h:"Browse by chapter",p:["Use the catalogue to filter by chapter, mission type or protagonist. Enable spoilers only when you want to reveal story details."]}];
      return {category:"guides",slug,name,summary,status:"community",order:999,pin:1,spoiler:false,facets:{},stats:{},fields:[],search:(name+" "+summary).toLowerCase(),
        extra:{theme,sections,links:[{label:"Open the catalogue",to}]},
        source:{name:"GTA Town",url:"https://gtatown.com"+to}};
    }));
    return out.flatMap(r=>r.status==="fulfilled"&&r.value?[r.value]:[]);
  }

  async function catalogue(category) {
    if (category === "guides") return overlay(cleanRows(await local("catalog/guides")),await guides());
    if (category === "brands") {
      const base = await local("catalog/brands").catch(e=>{if(e.response?.status===404)return [];throw e;});
      return overlay(cleanRows(base), await manufacturers());
    }
    if (!upstreamCategories.has(category)) return local("catalog/"+encodeURIComponent(category));
    const internal=local("catalog/"+category).catch(e=>{if(e.response?.status===404)return [];throw e;});
    const [base,remote]=await Promise.all([internal,live(category)]);
    return overlay(cleanRows(base),remote);
  }

  async function index() {
    const [base, liveSets, brands, derivedGuides] = await Promise.all([local("search-index"),Promise.allSettled(GTA_TOWN_CATEGORIES.map(live)),manufacturers(),guides()]);
    return overlay(cleanRows(base),[...liveSets.flatMap(s=>s.status==="fulfilled"?s.value:[]),...brands,...derivedGuides]).map(({extra,fields,...row})=>row);
  }

  async function meta() {
    const [base,rows]=await Promise.all([boot(),index()]);
    const counts=Object.create(null),facets=Object.create(null);
    for(const row of rows) {
      counts[row.category]=(counts[row.category]||0)+1;
      const cats=facets[row.category] ||= Object.create(null);
      for(const [k,v] of Object.entries(row.facets || {})) {
        const bucket=cats[k] ||= Object.create(null);
        bucket[v]=(bucket[v]||0)+1;
      }
    }
    return {...base,counts,facets};
  }

  async function routes() {
    const [base,rows]=await Promise.all([local("routes"),index()]);
    return {...base,routes:base.routes.map(r=>{
      if(r.template!=="catalog"||!upstreamCategories.has(r.entity))return r;
      const preset=(r.preset||[]).map(f=>[f.slice(0,f.indexOf(":")),f.slice(f.indexOf(":")+1)]);
      return {...r,count:rows.filter(e=>e.category===r.entity&&preset.every(([k,v])=>e.facets?.[k]===v)).length};
    })};
  }

  return {catalogue,index,meta,routes,
    collections:async()=>displayCollections(await catalogue("vehicles")),
    tiers:async(category,by,group)=>rankStats[category]?.has(by)?displayTiers(await catalogue(category),category,by,group):null};
}
