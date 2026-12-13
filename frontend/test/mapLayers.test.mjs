import test from "node:test";
import assert from "node:assert/strict";
import { readMapFocus, selectMapPinUrl, readMapLayers, writeMapLayers, mapLayerHref, displayedPinKind, visiblePinGroups, aliasLayerIndex } from "../src/lib/mapLayers.mjs";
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

test("dive aliases remain the same marker and saved key in either layer", () => {
  const sub = ["easter-egg-058", 1, 464.6, 734.4, "Sunken Submarine"];
  const galleon = ["underwater-003", 0, 100, 200, "Wrecked Galleon"];
  const data = { kinds: [{ key: "underwater" }, { key: "x-easter-egg" }], pins: [sub, galleon],
    aliases: { [sub[0]]: { layer: "underwater", name: "Wrecked Submarine" } } };
  assert.deepEqual(visiblePinGroups(data, [true, false]), [[sub, galleon], []]);
  assert.deepEqual(visiblePinGroups(data, [false, true]), [[], [sub]]);
  assert.deepEqual(visiblePinGroups(data, [true, true]), [[galleon], [sub]]);
  assert.deepEqual(visiblePinGroups(data, [false, false]), [[], []]);
  assert.equal(aliasLayerIndex(data.kinds, data.aliases[sub[0]]), 0);
  assert.equal(aliasLayerIndex(data.kinds, data.aliases[galleon[0]]), -1);
  assert.equal(foundKey(data.kinds[sub[1]].key, sub[0]), "pin:x-easter-egg:easter-egg-058");
});

const bottle = ["message-bottle-002", 1, 347.2, 505.1, "Bottle 1"];
const secondBottle = ["message-bottle-006", 1, 351, 508, "Bottle 5"];
const aquatic = ["easter-egg-051", 2, 340, 577, "Aquatic Bone"];
const levy = ["easter-egg-113", 2, 344, 585, "Leviathan"];
const pinsById = new Map([bottle, secondBottle, aquatic, levy].map(pin => [pin[0], pin]));
const kinds = [{ key: "underwater" }, { key: "bottle" }, { key: "x-easter-egg" }, { key: "parachute" }];
const aliases = { [aquatic[0]]: { layer: "underwater" } };
const focus = query => readMapFocus(new URLSearchParams(query), pinsById, aliases);

test("each change of the shared link targets exactly the indicated marker", () => {
  assert.equal(focus("pin=message-bottle-002&layers=bottle").pin, bottle);
  assert.equal(focus("pin=message-bottle-006&layers=bottle").pin, secondBottle);
  assert.equal(focus("pin=message-bottle-002&layers=bottle").pin, bottle);
  assert.equal(focus("pin=not-a-pin").pin, null);
  assert.equal(focus("layers=bottle").pin, null);
});

test("pin links win over coordinates; incomplete and non-finite coordinates are ignored", () => {
  assert.deepEqual(focus("pin=message-bottle-002&x=0&y=500"), { pin: bottle, x: null, y: null });
  assert.deepEqual(focus("x=0&y=500.5"), { pin: null, x: 0, y: 500.5 });
  for (const q of ["x=&y=500", "x=300", "x=abc&y=500", "x=Infinity&y=500", "x=300&y=NaN"]) {
    assert.deepEqual(focus(q), { pin: null, x: null, y: null }, q);
  }
});

test("query changes resolve the legacy Aquatic Bone alias only on the underwater-only layer", () => {
  assert.equal(focus("pin=easter-egg-113&layers=underwater").pin, aquatic);
  assert.equal(focus("pin=easter-egg-113&layers=x-easter-egg").pin, levy);
  assert.equal(focus("pin=easter-egg-113&layers=underwater,x-easter-egg").pin, levy);
});

test("a local selection retains filters, only adds a missing layer, and clears coordinate mode", () => {
  const prior = new URLSearchParams("layers=parachute&layers_v=2&x=355&y=507&view=low");
  const next = selectMapPinUrl(prior, bottle, kinds, aliases);
  assert.deepEqual([...readMapLayers(next)], ["bottle", "parachute"]);
  assert.equal(next.get("layers_v"), "2");
  assert.equal(next.get("pin"), bottle[0]);
  assert.equal(next.get("view"), "low");
  assert.equal(next.get("x"), null);
  assert.equal(next.get("y"), null);
  assert.equal(prior.get("x"), "355");
});

test("local alias selection does not turn on the unrequested duplicate layer", () => {
  assert.deepEqual([...readMapLayers(selectMapPinUrl("layers=underwater", aquatic, kinds, aliases))], ["underwater"]);
  assert.equal(readMapLayers(selectMapPinUrl("", bottle, kinds, aliases)), null);
});

test("reviewed clothing pickups keep old URLs and one reversible found key", () => {
  const pickup = "x-clothing-pickups";
  const kinds = [{ key:"shop",group:"Places" }, { key:pickup,group:"Collectibles" }];
  const moved = Array.from({length:14},(_,i) => [`clothing-0${i + 71}`,1,i,20,`Pickup ${i}`]);
  const shop = ["clothing-070",0,10,20,"Shop"];
  const native = ["clothing-pickups-999",1,15,20,"Other pickup"];
  const data = {kinds,pins:[shop,...moved,native]};
  const byId = new Map(data.pins.map(p => [p[0],p]));
  assert.deepEqual(visiblePinGroups(data,[true,false]),[[shop],[]]);
  assert.deepEqual(visiblePinGroups(data,[false,true]),[[],[...moved,native]]);
  assert.equal(visiblePinGroups(data,[true,true]).flat().length,16);
  for (const pin of moved) {
    for (const suffix of ["","&layers=shop",`&layers=${pickup}`]) {
      assert.equal(readMapFocus(new URLSearchParams(`pin=${pin[0]}${suffix}`),byId,{}).pin,pin);
    }
    const key = foundKey("shop",pin[0]);
    assert.equal(foundKey(pickup,pin[0]),key);
    assert.equal(displayedPinKind("shop",pin[0]),pickup);
    const persisted = {[key]:true,"pin:shop:unrelated":true};
    delete persisted[foundKey(pickup,pin[0])];
    const reloaded = JSON.parse(JSON.stringify(persisted));
    assert.equal(reloaded[foundKey("shop",pin[0])],undefined);
    assert.equal(reloaded["pin:shop:unrelated"],true);
  }
  assert.equal(displayedPinKind("shop",shop[0]),"shop");
  assert.equal(displayedPinKind("shop","clothing-085"),"shop");
  assert.equal(foundKey(pickup,native[0]),`pin:${pickup}:${native[0]}`);
  const marked = {"pin:shop:clothing-071":true,"pin:shop:clothing-070":true};
  const progress = completionFromIndex({entities:{},kinds:[{...kinds[1],ids:moved.map(p=>p[0])}]},marked);
  assert.deepEqual(progress.sets.map(p=>[p.key,p.n,p.total]),[[pickup,1,14]]);
});
