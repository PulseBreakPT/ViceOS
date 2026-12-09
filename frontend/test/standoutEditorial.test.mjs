import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync,existsSync } from "node:fs";
import { standoutEditorial } from "../src/lib/standoutEditorial.mjs";
import { toGtaTownEntry } from "../src/lib/gtatownLive.mjs";
const make=(slug,name,kind,cls,summary,stats,extra={})=>({category:"vehicles",slug,name,summary,facets:{kind,class:cls},stats,source:{name:"GTA Town",url:"https://gtatown.com/garage/vehicles/"+slug},...extra});
test("exact source-described base link and real changed ratings; preserves existing record",()=>{
 const a=make("base","Example Coupe","Base model","Sports",null,{speed:5,handling:6});
 const b=make("custom","Example Custom","Standout","Retro","One-off Example Coupe from the Retro standout set, custom finish and parts.",{speed:7,handling:6});
 const original={key:"vehicles",slug:b.slug,sections:[{title:"Overview",blocks:[{t:"p",text:"Original article"}]}]};
 const r=standoutEditorial(b,[a,b],original);
 assert.equal(r.sections[0],original.sections[0]);
 assert.equal(r.standoutComparison,true);
 assert.match(JSON.stringify(r.sections),/speed rises from 5 to 7/);
 assert.equal(r.sections[1].blocks[1].items[0].ref[1],a.slug);
 assert.equal(standoutEditorial(b,[a,b],r),r);
 assert.equal(standoutEditorial(b,[a,b,{...a,slug:"other",source:{name:"GTA Town",url:"https://gtatown.com/garage/vehicles/other"}}]),null);
 assert.equal(standoutEditorial(b,[{...a,spoiler:true},b]),null);
 assert.equal(standoutEditorial({...b,source:{name:"GTA Town",url:"https://example.com/custom"}},[a,b]),null);
 const back=standoutEditorial(a,[a,b]);
 assert.equal(back.sections[0].blocks[1].items[0].ref[1],b.slug);
});
test("actual dated repository snapshot: over 100 distinct variant-specific changed-rating profiles",()=>{
 const doc=JSON.parse(readFileSync(new URL("../../backend/data/gtatown_vehicles.json",import.meta.url),"utf8"));
 const rows=doc.entries.map(r=>toGtaTownEntry("vehicles",{...r,source:{name:"GTA Town",licence:"Data: GTA Town",url:r.url}}));
 const changed=new Set(),compared=new Set();
 for(const e of rows){
   const path=new URL("../../backend/content/records/vehicles/"+e.slug+".json",import.meta.url);
   const original=existsSync(path)?JSON.parse(readFileSync(path,"utf8")):null;
   const r=standoutEditorial(e,rows,original);
   if(r===original)continue;
   assert.equal(r.slug,e.slug);assert.ok(!changed.has(e.slug));changed.add(e.slug);
   if(r.standoutComparison)compared.add(e.slug);
   assert.ok(r.sections.length>(original?.sections?.length||0));
 }
 console.log("New Standout editorial contexts",changed.size,"changed-rating variant comparisons",compared.size);
 assert.ok(compared.size>=101);
});
