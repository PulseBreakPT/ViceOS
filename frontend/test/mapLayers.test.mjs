import test from "node:test";
import assert from "node:assert/strict";
import { readMapLayers, writeMapLayers, mapLayerHref, displayedPinKind } from "../src/lib/mapLayers.mjs";
import { foundKey, completionFromIndex } from "../src/lib/pageIntelligence.mjs";

test("legacy links include gear while new links can filter individually",()=>{
  assert.equal(readMapLayers(new URLSearchParams()),null);
  assert.deepEqual([...readMapLayers(new URLSearchParams("layers=basejump,knife"))],["basejump","knife","parachute"]);
  assert.deepEqual([...readMapLayers(new URLSearchParams("layers=basejump&layers_v=2"))],["basejump"]);
  assert.deepEqual([...readMapLayers(new URLSearchParams("layers=parachute&layers_v=2"))],["parachute"]);
  assert.equal(mapLayerHref("basejump"),"/map?layers=basejump&layers_v=2");
  assert.equal(mapLayerHref("knife"),"/map?layers=knife");
  assert.equal(writeMapLayers("layers=basejump&layers_v=2&pin=abc",[],true).toString(),"pin=abc");
  assert.deepEqual([...readMapLayers(writeMapLayers("",[],false))],[]);
});

test("old gear progress remains found, but badges show it under gear only",()=>{
  const keys = { "pin:basejump:base-jump-001":true, "pin:basejump:parachuting-035":true };
  assert.equal(foundKey("parachute","parachuting-035"),"pin:basejump:parachuting-035");
  assert.equal(foundKey("basejump","base-jump-001"),"pin:basejump:base-jump-001");
  assert.equal(displayedPinKind("basejump","parachuting-035"),"parachute");
  assert.equal(displayedPinKind("basejump","base-jump-001"),"basejump");
  const layer=(key,ids)=>({key,ids,group:"Activities"});
  const before=completionFromIndex({entities:{},kinds:[layer("basejump",["base-jump-001","parachuting-035"])]},keys);
  const after=completionFromIndex({entities:{},kinds:[layer("basejump",["base-jump-001"]),layer("parachute",["parachuting-035"])]},keys);
  assert.equal(after.rows.at(-1).n,before.rows.at(-1).n);
  assert.equal(after.rows.at(-1).total,before.rows.at(-1).total);
  assert.deepEqual(after.sets.map(p=>[p.key,p.n,p.total]),[["basejump",1,1],["parachute",1,1]]);
});
