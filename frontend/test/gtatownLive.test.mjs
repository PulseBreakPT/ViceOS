import assert from "node:assert/strict";
import test from "node:test";
import { createGtaTownClient, toGtaTownEntry } from "../src/lib/gtatownLive.mjs";

const now = () => Date.parse("2026-12-09T12:00:00Z");
const fixture = { updated:"2026-12-08", count:1, entries:[{
  slug:"sample", name:"Sample vehicle", url:"https://gtatown.com/garage/vehicles/sample",
  type:"car", class:"Standout: Concept", manufacturer:null, summary:"Test fixture.",
  drivetrain:null, real_life:null, edition:"standard", speed:7.25, acceleration:null, handling:null,
  offroad:null,strength:null,top_speed_mph:null,seats:2,price:null,spoiler:true, unused:"not needed in the renderer",
}]};

const makeResponse = (url, body, headers = {"content-type":"application/json"}) =>
  Object.defineProperty(new Response(typeof body==="string"?body:JSON.stringify(body),{headers}),"url",{value:url});
const clientFor = (doc) => createGtaTownClient({now,fetcher:async url=>makeResponse(url,doc)});

test("uses publisher endpoint, no credentials or storage, and preserves spoilers and the exact credit",async()=>{
  let n=0;
  const client=createGtaTownClient({now,fetcher:async(url,options)=>{
    n++;
    assert.equal(url,"https://gtatown.com/creators/data/vehicles.json");
    assert.equal(options.credentials,"omit");
    assert.equal(options.referrerPolicy,"no-referrer");
    assert.equal(options.mode,"cors");
    assert.equal(options.redirect,"error");
    return makeResponse(url,fixture);
  }});
  const [a,b]=await Promise.all([client.load("vehicles"),client.load("vehicles")]);
  assert.equal(n,1);
  assert.deepEqual(a,b);
  assert.equal(a[0].unused,undefined);
  const entry=toGtaTownEntry("vehicles",a[0]);
  assert.equal(entry.slug,"sample");
  assert.equal(entry.spoiler,true);
  assert.equal(entry.source.licence,"Data: GTA Town");
  assert.equal(entry.source.url,fixture.entries[0].url);
  assert.equal(entry.facets.kind,"Standout");
  assert.equal(entry.stats.speed,7.25);
  assert.equal(entry.price,null);
  await client.load("vehicles");
  assert.equal(n,2);
});

test("rejects stale data, invalid dates, schema drift and duplicate identifiers",async()=>{
  for(const doc of [{...fixture,updated:"2026-10-10"},
    {...fixture,updated:"2026-11-31"},
    {...fixture,count:2,entries:[fixture.entries[0],fixture.entries[0]]},
    {...fixture,entries:[{...fixture.entries[0],spoiler:"false"}]},
    {...fixture,entries:[{...fixture.entries[0],url:"https://unrelated.invalid/garage/vehicles/sample"}]}]){
    await assert.rejects(clientFor(doc).load("vehicles"));
  }
});

test("rejects unexpected categories, redirects, file types and oversized payloads",async()=>{
  const shouldNotFetch=()=>assert.fail("Unexpected upstream call");
  await assert.rejects(createGtaTownClient({now,fetcher:shouldNotFetch}).load("__proto__"));
  await assert.rejects(createGtaTownClient({now,fetcher:async()=>makeResponse("https://unrelated.invalid/vehicles.json",fixture)}).load("vehicles"));
  await assert.rejects(createGtaTownClient({now,fetcher:async url=>makeResponse(url,fixture,{"content-type":"text/html"})}).load("vehicles"));
  await assert.rejects(clientFor(" ".repeat(2*1024*1024+1)).load("vehicles"));
});
