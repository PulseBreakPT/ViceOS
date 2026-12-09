import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync, existsSync } from "node:fs";
import { progressEditorial } from "../src/lib/progressEditorial.mjs";
import { toGtaTownEntry } from "../src/lib/gtatownLive.mjs";

const read = p => JSON.parse(readFileSync(new URL("../../backend/" + p, import.meta.url), "utf8"));
const paths={missions:"track/missions",trophies:"track/trophies",challenges:"challenges"};
const make=(category,slug,fields={})=>({category,slug,name:slug,source:{name:"GTA Town",url:"https://gtatown.com/"+paths[category]+"/"+slug},facets:{},spoiler:false,...fields});

test("numbered story context does not invent an unlock or reveal hidden missions",()=>{
 const a=make("missions","a",{order:1,facets:{type:"Story mission",chapter:"Chapter 1"}});
 const b=make("missions","b",{order:2,facets:{type:"Story mission",chapter:"Chapter 1"}});
 const c=make("missions","c",{order:3,facets:{type:"Story mission",chapter:"Chapter 1"},spoiler:true});
 const rec=progressEditorial(a,[a,b,c,b],[],null,false);
 assert.equal(rec.progressEditorialLinks,1);
 assert.match(JSON.stringify(rec.sections),/Next numbered story mission/);
 assert.doesNotMatch(JSON.stringify(rec.sections),/track\/missions\/c/);
 assert.equal(progressEditorial(c,[a,b,c],[],null,false),null);
 assert.equal(progressEditorial({...a,source:{name:"GTA Town",url:"https://example.com/a"}},[a,b],[]),null);
});

test("exact trophy relation and source link; preserved article and idempotent overlay",()=>{
 const a=make("missions","gone-fishing",{name:"Gone Fishing"});
 const t=make("trophies","just-like-paradise",{summary:"Complete Gone Fishing."});
 const original={key:"missions",slug:a.slug,summary:"Independent summary",sections:[{title:"Overview",blocks:[{t:"p",text:"Original article"}]}]};
 const rec=progressEditorial(a,[a],[t],original);
 assert.equal(rec.sections[0],original.sections[0]);
 assert.equal(rec.sections[1].blocks[1].items[0].claim_source.url,t.source.url);
 assert.equal(rec.summary,original.summary);
 assert.equal(progressEditorial(a,[a],[t],rec),rec);
 assert.equal(progressEditorial(a,[a],[{...t,summary:"Complete Gone Fishing and another mission."}],original),original);
});

test("actual repository source snapshot: more than 100 distinct existing dossiers receive new linked editorial context",()=>{
 const groups=Object.fromEntries(Object.keys(paths).map(category=>[category,read("data/gtatown_"+category+".json").entries.map(row=>toGtaTownEntry(category,{...row,source:{name:"GTA Town",licence:"Data: GTA Town",url:row.url}}))]));
 const identities=new Set(),counts={};
 for(const [category,rows] of Object.entries(groups)){
   counts[category]=0;
   for(const e of rows){
     const path="content/records/"+category+"/"+e.slug+".json";
     const original=existsSync(new URL("../../backend/"+path,import.meta.url))?read(path):null;
     const cross=category==="missions"?groups.trophies:category==="trophies"?groups.missions:[];
     const r=progressEditorial(e,rows,cross,original,true);
     if(r===original)continue;
     assert.ok(r.progressEditorialLinks>0);
     assert.equal(r.slug,e.slug);
     assert.equal(r.key,e.category);
     const id=category+"/"+e.slug;
     assert.ok(!identities.has(id));identities.add(id);counts[category]++;
     const items=r.sections.slice(original?.sections?.length||0).flatMap(s=>s.blocks.flatMap(b=>b.items||[]));
     assert.equal(items.length,r.progressEditorialLinks);
     assert.equal(new Set(items.map(i=>i.ref.join("/"))).size,items.length);
     assert.ok(items.every(i=>i.claim_source.url.startsWith("https://gtatown.com/")));
   }
 }
 console.log("New contextual dossiers (offline actual snapshot; local authored records respected):",JSON.stringify(counts),"total",identities.size);
 assert.ok(identities.size>=101);
});
