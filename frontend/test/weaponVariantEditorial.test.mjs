import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync,existsSync } from "node:fs";
import { weaponVariantEditorial } from "../src/lib/weaponVariantEditorial.mjs";
import { toGtaTownEntry } from "../src/lib/gtatownLive.mjs";
const make=(slug,name,summary,stats,extra={})=>({category:"weapons",slug,name,summary,facets:{class:"Pistol"},stats,source:{name:"GTA Town",url:"https://gtatown.com/garage/weapons/"+slug},...extra});
test("links unique named variants and changed fictional ratings without duplicating articles",()=>{
 const a=make("base","Example Pistol","Standard entry",{damage:5,accuracy:6});
 const b=make("custom","Example Named","Unique Example Pistol variant: fixed look and stats, no mods, shared by Jason and Lucia.",{damage:7,accuracy:6});
 const original={key:"weapons",slug:b.slug,sections:[{title:"Overview",blocks:[{t:"p",text:"Original article"}]}]};
 const r=weaponVariantEditorial(b,[a,b],original);
 assert.equal(r.sections[0],original.sections[0]);
 assert.equal(r.weaponVariantComparison,true);
 assert.match(JSON.stringify(r.sections),/damage rating is 7 rather than 5/);
 assert.equal(r.sections[1].blocks[1].items[0].ref[1],a.slug);
 assert.equal(weaponVariantEditorial(b,[a,b],r),r);
 assert.equal(weaponVariantEditorial(b,[a,b,{...a,slug:"other",source:{name:"GTA Town",url:"https://gtatown.com/garage/weapons/other"}}]),null);
 assert.equal(weaponVariantEditorial(b,[{...a,spoiler:true},b]),null);
 assert.equal(weaponVariantEditorial({...b,source:{name:"GTA Town",url:"https://example.com/custom"}},[a,b]),null);
 const back=weaponVariantEditorial(a,[a,b]);
 assert.equal(back.sections[0].blocks[1].items[0].ref[1],b.slug);
 assert.equal(weaponVariantEditorial(a,[a,{...b,spoiler:true}]),null);
});
test("actual dated repository snapshot: at least 101 distinct dossiers receive variant context",()=>{
 const doc=JSON.parse(readFileSync(new URL("../../backend/data/gtatown_weapons.json",import.meta.url),"utf8"));
 const rows=doc.entries.map(r=>toGtaTownEntry("weapons",{...r,source:{name:"GTA Town",licence:"Data: GTA Town",url:r.url}}));
 const changed=new Set(),compared=new Set();
 for(const e of rows){
   const path=new URL("../../backend/content/records/weapons/"+e.slug+".json",import.meta.url);
   const original=existsSync(path)?JSON.parse(readFileSync(path,"utf8")):null;
   const r=weaponVariantEditorial(e,rows,original,true);
   if(r===original)continue;
   assert.equal(r.slug,e.slug);assert.ok(!changed.has(e.slug));changed.add(e.slug);
   if(r.weaponVariantComparison)compared.add(e.slug);
   assert.ok(r.sections.length>(original?.sections?.length||0));
 }
 console.log("New weapon variant editorial contexts",changed.size,"changed-rating variant comparisons",compared.size);
 assert.ok(changed.size>=101);
});
