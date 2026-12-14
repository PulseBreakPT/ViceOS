import test from "node:test";
import assert from "node:assert/strict";
import {createReader} from "../src/lib/recordShards.mjs";
const version="a".repeat(64), category="activities", slug="fishing", key=category+"/"+slug;
const row={key:category,slug,sections:[]}, old={...row,legacy:true};
const manifest={version,categories:[category]};
const fixture= mode=>{
  const calls=[];
  const read=createReader(async (path,options)=>{
    calls.push([path,options]);
    if(path==="records") return {[key]:old};
    if(mode==="404") throw Error("not found");
    if(mode==="empty") return {version,category,records:{}};
    if(mode==="wrong-version") return {version:"b".repeat(64),category,records:{[key]:row}};
    if(mode==="malformed") return {version,category,records:[]};
    return {version,category,records:{[key]:row}};
  }, manifest);
  return [read,calls];
};
test("parallel first reads share the same short-timeout shard and skip monolith",async()=>{
  const [read,calls]=fixture("ok");
  assert.deepEqual(await Promise.all([read(category,slug,{eligible:true}),read(category,slug,{eligible:true})]),[row,row]);
  assert.deepEqual(calls,[[`record-shards/${version}/part-activities`,{timeout:2000}]]);
});
test("masked and ineligible requests cause zero reads",async()=>{
  const [read,calls]=fixture("ok");
  assert.equal(await read(category,slug,{eligible:true,masked:true}),null);
  assert.equal(await read(category,slug,{eligible:false,masked:false}),null);
  assert.equal(calls.length,0);
});
for(const mode of ["404","empty","wrong-version","malformed"])test(mode+" falls back",async()=>{
  const [read,calls]=fixture(mode);
  assert.equal(await read(category,slug,{eligible:true}),old);
  assert.equal(calls.at(-1)[0],"records");
});
test("unsupported category cannot inject a resource path", async()=>{
  const [read,calls]=fixture("ok");
  assert.equal(await read("../activities",slug,{eligible:true}),null);
  assert.deepEqual(calls,[["records",undefined]]);
});
test("without release manifest the legacy contract remains",async()=>{
  const calls=[];
  const read=createReader(async path=>{calls.push(path);return {[key]:row};},null);
  assert.equal(await read(category,slug,{eligible:true}),row);
  assert.deepEqual(calls,["records"]);
});
