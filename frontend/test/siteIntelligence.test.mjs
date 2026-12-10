import test from "node:test";
import assert from "node:assert/strict";
import {readFileSync} from "node:fs";
import {validManifest,createRouteIndex,resolveRoute,chooseParent,routeCrumbs,positiveInt,canonicalFilters,searchRelevance,rankedRouteSearch,collectCatalogue} from "../src/lib/siteIntelligence.mjs";
const manifest=JSON.parse(readFileSync(new URL("../../backend/generated/route-manifest.json",import.meta.url),"utf8"));
test("every registered route resolves to its exact template, with trailing slash compatibility",()=>{
  assert.equal(validManifest(manifest),true);
  const index=createRouteIndex(manifest);
  for(const route of manifest.routes){
    assert.equal(resolveRoute(index,route.path).route,route,route.path);
    assert.equal(resolveRoute(index,route.path+"/").route,route,route.path);
    if(route.detail&&["sheet","catalog"].includes(route.template)){
      const result=resolveRoute(index,route.path+"/test-record-slug");
      assert.equal(result.parent,route,route.path);
      assert.equal(result.slug,"test-record-slug");
    }
    const crumbs=routeCrumbs(index,route);
    assert.equal(new Set(crumbs.map(x=>x[1])).size,crumbs.length);
  }
  assert.equal(resolveRoute(index,"/garage/vehicles/%2Fbad").parent,undefined);
  assert.equal(resolveRoute(index,"/garage/vehicles/%E0%A4%A").parent,undefined);
  assert.equal(resolveRoute(index,"/not-a-registered-route").route,undefined);
  assert.equal(createRouteIndex({routes:[{}],sections:[]}),null);
});
test("canonical parent selects the most specific known matching route",()=>{
  const base={path:"/all"},type={path:"/cars",match:{type:"Car"}},specific={path:"/sports",match:{type:"Car",class:"Sports"}};
  assert.equal(chooseParent([base,type,specific],{type:"Car",class:"Sports"}),specific);
  assert.equal(chooseParent([base,type,specific],{type:"Bike"}),base);
});
test("invalid query values and conflicting preset filters cannot break a catalogue",()=>{
  for(const value of ["NaN","Infinity","-1","0",""])assert.equal(positiveInt(value),1);
  assert.equal(positiveInt("2.7"),2);
  assert.equal(positiveInt("1000",24,100),100);
  assert.deepEqual(canonicalFilters(["type:Car"],["type:Boat","class:Sports","class:Sports","bad"]),["type:Car","class:Sports"]);
});
test("search prioritizes exact names, tolerates accents and punctuation, hides spoilers",()=>{
  assert.equal(searchRelevance("São Paulo","Sao-Paulo"),0);
  assert.equal(searchRelevance("sport car","Car Sport"),3);
  assert.equal(searchRelevance("unknown","Vehicles","Cars"),-1);
  const routes=[{path:"/a",title:"Other",blurb:"Weapons catalogue"},{path:"/b",title:"Weapons"},{path:"/c",title:"Weapons",spoiler:true}];
  assert.deepEqual(rankedRouteSearch(routes,"WEAPONS").map(r=>r.path),["/b","/a"]);
});
test("complete catalogue collection includes pages beyond 300 and deduplicates results",async()=>{
  const requested=[];
  const data=await collectCatalogue(async page=>{
    requested.push(page);
    const items=Array.from({length:100},(_,i)=>({category:"vehicles",slug:"vehicle-"+((page-1)*100+i)}));
    if(page===5)items.push({category:"vehicles",slug:"vehicle-0"},{category:"weapons",slug:"unrelated"});
    return {pages:5,items};
  },"vehicles");
  assert.equal(data.length,500);
  assert.deepEqual(requested,[1,2,3,4,5]);
  await assert.rejects(collectCatalogue(async()=>({pages:1}),"vehicles"));
});

test("manifest has no orphan parent, child or section references",()=>{
 const paths=new Set(manifest.routes.map(r=>r.path));
 const sectionIds=new Set(manifest.sections.map(s=>s.id));
 for(const route of manifest.routes){
   if(route.parent)assert.ok(paths.has(route.parent),route.path);
   if(route.section)assert.ok(sectionIds.has(route.section),route.path);
   for(const child of route.children||[])assert.ok(paths.has(child),child);
 }
 for(const section of manifest.sections)for(const path of section.routes)assert.ok(paths.has(path),path);
});
