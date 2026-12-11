import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { currentRouteManifest } from "./currentRouteManifest.mjs";
import { densityMode,densityPolicy,catalogueView,sectionAnchors } from "../src/lib/adaptiveDensity.mjs";
const manifest=currentRouteManifest();
const read=path=>readFileSync(new URL("../src/"+path,import.meta.url),"utf8");

test("all registered routes and dynamic detail types receive a reversible density policy",()=>{
  assert.equal(new Set(manifest.routes.map(r=>r.path)).size,manifest.routes.length);
  for(const route of manifest.routes){
    const p=densityPolicy(route,null,"adaptive");
    assert.equal(p.mode,"compact");
    assert.equal(p.template,route.template);
    assert.ok(p.intent);
    assert.equal(densityPolicy(route,null,"comfortable").mode,"comfortable");
    if(route.detail||route.template==="collections"){
      assert.equal(densityPolicy(route,"example","adaptive").intent,"dossier");
      assert.equal(densityPolicy(route,"example","adaptive").template,"detail");
    }
  }
  assert.equal(densityMode("invalid"),"compact");
  assert.equal(densityPolicy({template:"map"},null,"adaptive").intent,"map");
});
test("catalogue view preserves text-only catalogue presentation and supports URL list/grid state",()=>{
  assert.equal(catalogueView("list"),"list");
  assert.equal(catalogueView("grid"),"grid");
  assert.equal(catalogueView("unknown"),"grid");
  assert.equal(catalogueView("list",true),"text");
  assert.match(read("pages/Catalog.jsx"),/data-catalogue-view=\{view\}/);
  assert.match(read("pages/Catalog.jsx"),/fresh\.items\.map\(\(e\) => <EntityCard/);
});
test("editorial navigation does not change order or duplicate anchor identities",()=>{
  const data=[{heading:"Overview"},{heading:"Overview"},{heading:"Overview 2"},{heading:""}];
  const anchors=sectionAnchors(data,x=>x.toLowerCase().replace(/\s+/g,"-"));
  assert.deepEqual(anchors.map(x=>x.section),data);
  assert.equal(new Set(anchors.map(x=>x.id)).size,data.length);
});
test("density styles are scoped and the previous comfortable layout stays selectable",()=>{
  const css=read("adaptiveDensity.css");
  assert.match(css,/html\[data-ui-density="compact"\]/);
  assert.match(css,/repeat\(auto-fill,minmax/);
  assert.match(css,/min-height:44px/);
  assert.match(read("index.js"),/adaptiveDensity\.css/);
  assert.match(read("components/layout/Layout.jsx"),/dataset\.uiDensity=density\.mode/);
  assert.match(read("pages/Account.jsx"),/density-select/);
});
