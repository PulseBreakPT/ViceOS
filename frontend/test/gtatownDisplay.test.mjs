import assert from "node:assert/strict";
import test from "node:test";
import { createDisplayProjection, DISPLAY_ONLY, displayCollections, displayTiers } from "../src/lib/gtatownDisplay.mjs";

const source = {name:"GTA Town",licence:"Data: GTA Town",url:"https://gtatown.com/garage/vehicles/sample"};
const raw = {slug:"sample",name:"Sample",source,manufacturer:"Example",summary:"Game catalogue entry",type:"car",class:"Sports",drivetrain:null,real_life:null,edition:"standard",
  speed:6,acceleration:5,handling:null,offroad:null,strength:null,top_speed_mph:null,seats:2,price:null,spoiler:false};
const safe = {category:"vehicles",slug:"sample",name:"Sample",summary:"Independent article",record:true,facets:{class:"Sports"},pin:0,source:{name:"Example",url:"https://example.invalid/item"}};
const routes = {sections:[],routes:[{path:"/garage/vehicles",template:"catalog",entity:"vehicles",count:0},
  {path:"/garage/cars",template:"catalog",entity:"vehicles",preset:["type:Car"],count:0}]};
const local = async path => ({meta:{catalogueDistribution:DISPLAY_ONLY},routes,"catalog/vehicles":[safe],"search-index":[safe]})[path];
const provider = {load: async (category) => category==="vehicles"?[raw]:[]};

test("live view keeps editorial links, stable IDs and exact record credits",async()=>{
  const adapter=createDisplayProjection({local,provider});
  const [entry]=await adapter.catalogue("vehicles");
  assert.equal(entry.slug,"sample");
  assert.equal(entry.editorial_summary,"Independent article");
  assert.equal(entry.source.url,source.url);
  assert.equal(entry.record,true);
  assert.equal(entry.stats.speed,6);
  assert.deepEqual((await adapter.index()).map(r=>r.category).sort(),["brands","vehicles"]);
  assert.equal((await adapter.meta()).facets.vehicles.class.Sports,1);
  assert.deepEqual((await adapter.routes()).routes.map(x=>x.count),[1,1]);
  assert.deepEqual((await adapter.collections()).items[0].slugs,["sample"]);
});

test("rejects a legacy boot or contaminated index and never returns its old copy on failure",async()=>{
  const old=createDisplayProjection({local:async p=>p==="meta"?{}:local(p),provider});
  await assert.rejects(old.catalogue("vehicles"),/reviewed bootstrap/);
  const tainted=createDisplayProjection({local:async p=>p==="search-index"?[{...safe,source}]:local(p),provider});
  await assert.rejects(tainted.index(),/reviewed bootstrap/);
  const failed=createDisplayProjection({local,provider:{load:async()=>{throw new Error("offline");}}});
  await assert.rejects(failed.catalogue("vehicles"),/offline/);
});

test("tiers preserve order, groups and credits, and exclude spoilers",()=>{
  const rows=[{...safe,source,stats:{speed:6},facets:{class:"Sports",type:"Car"}},{...safe,source,slug:"hidden",spoiler:true,stats:{speed:10},facets:{class:"Sports",type:"Car"}}];
  assert.equal(displayTiers(rows,"vehicles","speed","Car").total,1);
  assert.equal(displayTiers(rows,"vehicles","speed","Boat").total,0);
  assert.equal(displayTiers(rows,"vehicles","not-a-stat"),null);
  assert.equal(displayTiers(rows,"vehicles","speed").tiers.flatMap(t=>t.items)[0].source.url,source.url);
  assert.deepEqual(displayCollections(rows).items[0].slugs,["sample","hidden"]);
});

test("the verified meditation exception does not appear among permanently missable trophies", async () => {
  const town = {
    slug:"positive-mental-attitude", name:"Positive Mental Attitude", grade:"bronze",
    description:"Test trophy", missable:true, hidden:false, spoiler:false,
    source:{name:"GTA Town",licence:"Data: GTA Town",url:"https://gtatown.com/track/trophies/positive-mental-attitude"},
  };
  Object.freeze(town);
  const control = {...town, slug:"another-trophy", name:"Unreviewed trophy",
    source:{...town.source,url:"https://gtatown.com/track/trophies/another-trophy"}};
  const trophyRoutes = {sections:[],routes:[
    {path:"/track/trophies",template:"catalog",entity:"trophies",count:0},
    {path:"/track/missable",template:"catalog",entity:"trophies",preset:["missable:Missable"],count:0},
  ]};
  const a = createDisplayProjection({
    local: async p => ({meta:{catalogueDistribution:DISPLAY_ONLY},routes:trophyRoutes,"search-index":[],"catalog/trophies":[]})[p],
    provider: {load:async category=>category==="trophies"?[town,control]:[]},
  });
  const result = await a.catalogue("trophies");
  const hit = result.find(r=>r.slug===town.slug);
  assert.equal(hit.facets.missable,"Not missable");
  assert.equal(hit.extra.trophyAccess.source.url,"https://www.powerpyx.com/gta-6-all-meditation-spot-locations/");
  assert.deepEqual(hit.source,town.source);
  assert.equal(Object.fromEntries(hit.fields)["Missable (GTA Town flag)"],"Yes");
  assert.equal(town.missable,true);
  const other = result.find(r=>r.slug===control.slug);
  assert.equal(other.facets.missable,"Missable");
  assert.equal(Object.fromEntries(other.fields).Missable,"Yes");
  assert.equal(other.extra?.trophyAccess,undefined);
  assert.deepEqual((await a.routes()).routes.map(x=>x.count),[2,1]);
  assert.equal((await a.meta()).facets.trophies.missable["Not missable"],1);
});
