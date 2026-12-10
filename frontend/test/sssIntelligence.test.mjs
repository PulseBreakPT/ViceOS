import { currentRouteManifest } from "./currentRouteManifest.mjs";
import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { pagePolicy, titleSize, fuzzyTitle, uniqueEntries, rankedRelated, facetOptions, contextualFacets, safeSummary, imageIdentity } from "../src/lib/sssIntelligence.mjs";
import { searchRelevance, createRouteIndex, resolveRoute } from "../src/lib/siteIntelligence.mjs";
const read = file=>readFileSync(new URL(file,import.meta.url),"utf8");
const manifest=currentRouteManifest();
const assignments=JSON.parse(read("../src/lib/pageBannerAssignments.json"));
const app=read("../src/App.js");
const rows=manifest.routes;

test("context and quality: all registered pages resolve to a real page template",()=>{
  const index=createRouteIndex(manifest);
  assert.ok(index);
  const registry=app.split("const TEMPLATES = {")[1].split("\n};")[0];
  const templates=new Set(["home",...Array.from(registry.matchAll(/^\s*(?:"([^"]+)"|([\w-]+)):/gm),m=>m[1]||m[2])]);
  for(const route of rows){
    assert.equal(resolveRoute(index,route.path).route,route);
    assert.ok(templates.has(route.template),route.path+" missing template");
    assert.ok(pagePolicy(route).intent);
    if(route.detail&&["catalog","sheet"].includes(route.template))assert.equal(pagePolicy(route,"example").intent,"dossier");
  }
});
test("image intelligence: every named page has one assigned, unique artwork family",()=>{
  assert.deepEqual(Object.keys(assignments).sort(),rows.map(r=>r.path).sort());
  const keys=Object.values(assignments);
  assert.equal(new Set(keys).size,keys.length);
  const family=key=>key.replace(/_(?:with_logos?|printable|landscape|portrait|square|phone(?:_[ab])?|tablet|ultrawide)(?=_|$)/g,"");
  assert.equal(new Set(keys.map(family)).size,keys.length);
  assert.equal(imageIdentity("/VI/shot.jpg?akim=1&imwidth=720"),imageIdentity("https://www.rockstargames.com/VI/shot.jpg?imwidth=1600"));
  assert.equal(imageIdentity("javascript:alert(1)"),null);
  assert.notEqual(imageIdentity("https://example.com/a?imwidth=1"),imageIdentity("https://example.com/a?imwidth=2"));
});
test("search: exact results outrank bounded synonyms and typos",()=>{
  assert.equal(searchRelevance("vehicles","Vehicles"),0);
  assert.equal(fuzzyTitle("cars","Vehicles"),5);
  assert.equal(fuzzyTitle("vehicels","Vehicles"),6);
  assert.equal(fuzzyTitle("wapon","Weapon"),6);
  assert.equal(fuzzyTitle("unrelated","Vehicles"),-1);
  assert.equal(fuzzyTitle("x","Weapon"),-1);
});
test("filter intelligence: disjunctive counts respect other dimensions and hidden rows",()=>{
  const data=[
    {facets:{class:"Sports",brand:"A"}},{facets:{class:"Sports",brand:"B"}},
    {facets:{class:"SUV",brand:"A"}},{facets:{class:"SUV",brand:"B"},spoiler:true}
  ];
  const counts=contextualFacets(data,new Map([["class",["Sports"]],["brand",["A"]]]),r=>!r.spoiler);
  assert.deepEqual({...counts.class},{Sports:1,SUV:1});
  assert.deepEqual({...counts.brand},{A:1,B:1});
  assert.deepEqual(facetOptions({A:2,B:0},["C"]),[["C",0],["A",2]]);
});
test("data: duplicate and cross-category entries are removed without modifying source records",()=>{
  const a={category:"vehicles",slug:"a",source:{url:"verified"}};
  assert.deepEqual(uniqueEntries([null,a,{...a,name:"duplicate"},{category:"weapons",slug:"a"}],"vehicles"),[a]);
  assert.equal(a.source.url,"verified");
});
test("navigation: editorial relationships rank first, hidden routes are excluded",()=>{
  const route={path:"/a",related:["/d"],children:["/c"],parent:"/home"};
  const pool=[{path:"/b"},{path:"/c"},{path:"/d"},{path:"/home"},{path:"/a"},{path:"/hidden",spoiler:true}];
  assert.deepEqual(rankedRelated(route,pool).map(r=>r.path),["/d","/c","/home","/b"]);
});
test("editorial, visual and layout policies preserve source text and adapt to the task",()=>{
  assert.equal(safeSummary("  Verified   text.\n  Second line. "),"Verified text. Second line.");
  assert.equal(safeSummary(null),"");
  assert.equal(titleSize("Secrets"),"d1");
  assert.equal(titleSize("A long title that needs a smaller display size"),"d3");
  assert.equal(pagePolicy({template:"detail"}).density,"reading");
  assert.equal(pagePolicy({template:"catalog"}).media,"responsive");
  assert.equal(pagePolicy({template:"catalog"},"slug").banner,false);
  assert.equal(pagePolicy({template:"map"}).intent,"map");
});
test("performance and responsive rules are wired into the shared components",()=>{
  const search=read("../src/components/layout/SearchOverlay.jsx");
  const kit=read("../src/components/kit.jsx");
  const layout=read("../src/components/layout/Layout.jsx");
  assert.match(search,/const active = open && term\.length >= 2/);
  assert.match(kit,/<ImageResource key=\{url \|\| "missing"\}/);
  assert.match(kit,/srcSet=\{set \|\| undefined\}/);
  assert.match(layout,/data-page-intent=\{policy\.intent\}/);
  assert.match(read("../src/leonida.css"),/data-content-density="reading"/);
});
