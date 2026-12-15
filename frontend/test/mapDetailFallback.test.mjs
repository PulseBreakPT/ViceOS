import assert from "node:assert/strict";
import test from "node:test";
import {mapDetailBucket,readStaticMapDetail} from "../src/lib/mapDetails.mjs";

const id="public-transport-006";
const unknown="unknown-example";
const version="a".repeat(64);
const pin={id,name:"Ambrosia Station"};
const shard=(key)=>"map/detail-shards/"+version+"/"+String(mapDetailBucket(key)).padStart(2,"0");
const boot={detailsVersion:version,pins:[[id,0,1,1,pin.name]]};
function setup(data,index=boot) {
  const calls=[];
  const load=async path=>{
    calls.push(path);
    if(path==="map/pins")return index;
    if(path==="map/details")return {[id]:pin};
    if(data instanceof Error)throw data;
    return data;
  };
  return [load,calls];
}

test("complete versioned map bucket avoids the monolith",async()=>{
  const [load,calls]=setup({[id]:pin});
  assert.deepEqual(await readStaticMapDetail(load,id),pin);
  assert.deepEqual(calls,["map/pins",shard(id)]);
});

test("incomplete or mislabelled bucket falls back only for a known pin",async()=>{
  for(const payload of [{},{[id]:{id:unknown}}, {[id]:null}, new Error("unavailable")]){
    const [load,calls]=setup(payload);
    assert.deepEqual(await readStaticMapDetail(load,id),pin);
    assert.deepEqual(calls,["map/pins",shard(id),"map/details"]);
  }
  const [load,calls]=setup({});
  assert.equal(await readStaticMapDetail(load,unknown),undefined);
  assert.deepEqual(calls,["map/pins",shard(unknown)]);
});

test("unversioned deployments still read the monolith",async()=>{
  const [load,calls]=setup({}, {pins:boot.pins});
  assert.deepEqual(await readStaticMapDetail(load,id),pin);
  assert.deepEqual(calls,["map/pins","map/details"]);
});
