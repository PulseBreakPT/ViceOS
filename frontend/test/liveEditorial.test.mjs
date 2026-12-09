import test from "node:test";
import assert from "node:assert/strict";
import { makeLiveEditorial } from "../src/lib/liveEditorial.mjs";
const make = (category,slug,stat,fields=[],extra={})=>({category,slug,name:slug,source:{name:"GTA Town",url:`https://gtatown.com/garage/${category}/${slug}`},facets:{class:category==="vehicles"?"Sports":"Pistol",kind:"Base model"},stats:stat,fields,price:null,...extra});
test("editorial context uses exact source identities and comparable public peers",()=>{
  const a=make("vehicles","a",{speed:8,handling:3},[["Real-life counterpart","Example coupe"]]);
  const peers=[a,make("vehicles","b",{speed:6,handling:5}),make("vehicles","c",{speed:4,handling:7}),make("vehicles","hidden",{speed:10,handling:10},[],{spoiler:true}),make("vehicles","b",{speed:6,handling:5})];
  const rec=makeLiveEditorial(a,peers);
  assert.equal(rec.key,"vehicles");
  assert.equal(rec.slug,"a");
  assert.equal(rec.sources[0].url,a.source.url);
  assert.deepEqual(rec.liveEditorialFields,["Real-life counterpart"]);
  assert.equal(rec.sections.length,2);
  assert.match(rec.sections[1].blocks[0].text,/2 lower, 0 higher/);
  assert.match(rec.sections[1].blocks[1].text,/0 lower, 2 higher/);
  assert.equal(makeLiveEditorial({...a,masked:true},peers),null);
  assert.equal(makeLiveEditorial({...a,source:{name:"GTA Town",url:"https://evil.example/garage/vehicles/a"}},peers),null);
  assert.equal(makeLiveEditorial({...a,source:{name:"GTA Town",url:"https://gtatown.com/garage/vehicles/b"}},peers),null);
});
test("preserves authored records and skips already documented facts",()=>{
  const a=make("weapons","a",{damage:5},[["How to unlock","Complete example task"],["Attachments","Example grip"]]);
  const original={key:"weapons",slug:"a",summary:"Complete example task",sections:[{title:"Overview",blocks:[{t:"p",text:"Original editorial."}]}],sources:[{name:"Example",url:"https://example.invalid"}]};
  const result=makeLiveEditorial(a,[a],original);
  assert.equal(result.summary,original.summary);
  assert.equal(result.sections[0],original.sections[0]);
  assert.equal(result.sections[1].title,"Available customization");
  assert.deepEqual(result.liveEditorialFields,["Attachments"]);
  assert.equal(original.sections.length,1);
  assert.equal(result.sources.length,2);
});
test("missing and unknown fields do not create fictional content",()=>{
  const a=make("vehicles","a",{speed:null},[["Real-life counterpart","Unknown"],["Price","$0"]],{price:0});
  assert.equal(makeLiveEditorial(a,[a]),null);
});
test("mass editorial projection on 240 distinct synthetic records",()=>{
  const rows=Array.from({length:240},(_,i)=>make("vehicles","model-"+i,{speed:i%10,handling:(i+3)%10},[["Real-life counterpart","Example model "+i]]));
  const records=rows.map(row=>makeLiveEditorial(row,rows));
  assert.equal(records.length,240);
  assert.equal(new Set(records.map(r=>r.slug)).size,240);
  assert.ok(records.every(r=>r.sections.some(s=>s.title==="Relative performance in its class")));
});
