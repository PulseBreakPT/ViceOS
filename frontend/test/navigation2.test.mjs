import test from "node:test";
import assert from "node:assert/strict";
import { currentRouteManifest } from "./currentRouteManifest.mjs";
import { createRouteIndex } from "../src/lib/siteIntelligence.mjs";
import { NAV_GROUPS, navigationModel, navLocation, initialNavigation, contextualLinks, quickLinks, recentPages, favoriteShortcuts, compactCrumbs } from "../src/lib/navigation2.mjs";
const m=createRouteIndex(currentRouteManifest());
const routes=groups=>groups.flatMap(g=>[g.overview,...g.topics.flatMap(t=>t.routes)].filter(Boolean));

test("unified hierarchy covers each current route exactly once, with Home separate",()=>{
  const all=routes(navigationModel(m,true)).map(r=>r.path);
  assert.equal(NAV_GROUPS.length,6);
  assert.equal(new Set(all).size,all.length);
  assert.deepEqual(all.sort(),m.routes.filter(r=>r.path!=="/").map(r=>r.path).sort());
  for(const r of m.routes.filter(r=>r.path!=="/"))assert.ok(navLocation(r),r.path);
});
test("personalized recommendations respect spoilers but complete navigation retains all routes",()=>{
  const shown=routes(navigationModel(m,false));
  assert.ok(shown.every(r=>!r.spoiler));
  assert.equal(routes(navigationModel(m,true)).length,m.routes.length-1);
  for(const r of m.routes){
    const related=contextualLinks(r,m,false);
    assert.ok(related.length<=6);
    assert.ok(related.every(x=>!x.spoiler&&x.path!==r.path&&m.byPath[x.path]));
    assert.equal(new Set(related.map(x=>x.path)).size,related.length);
  }
});
test("all navigation destinations have an existing registered path",()=>{
  for(const g of NAV_GROUPS){
    assert.ok(m.byPath[g.hub],g.hub);
    for(const t of g.topics)for(const p of t.paths)assert.ok(m.byPath[p],p);
  }
});
test("direct links, mobile back paths and local history remain deterministic",()=>{
  assert.deepEqual(initialNavigation(m,"/",null,null),{group:null,topic:null});
  assert.deepEqual(initialNavigation(m,"/garage/vehicles",null,null),{group:"garage",topic:null});
  assert.deepEqual(initialNavigation(m,"/",null,"guides"),{group:"guides",topic:null});
  const hist=[{path:"/map"},{path:"/map"},{path:"/garbage"},{path:"/cheats"}];
  assert.deepEqual(recentPages(m,hist,"/").map(r=>r.path),["/map","/cheats"]);
  assert.ok(quickLinks(m,hist,{},"/").length<=6);
  assert.ok(favoriteShortcuts(m,{"vehicles/a":{category:"vehicles",slug:"a"}}).every(r=>m.byPath[r.path]));
  assert.deepEqual(compactCrumbs([["Home","/"],["Explore","/explore"],["Locations","/locations"],["Example"]]),[["Locations","/locations"],["Example"]]);
});
test("future or non-menu routes retain a deterministic discoverable fallback",()=>{
  const extended={...m,routes:[...m.routes,{path:"/future-unknown",title:"Future",template:"article",section:"unrecognized",nav:false}]};
  const all=routes(navigationModel(extended,true));
  assert.equal(all.filter(r=>r.path==="/future-unknown").length,1);
});

test("contextual navigation prioritizes the registered parent",()=>{
  const child=m.routes.find(r=>r.parent&&m.byPath[r.parent]&&!m.byPath[r.parent].spoiler&&r.parent!=="/");
  assert.ok(child);
  assert.equal(contextualLinks(child,m,false)[0].path,child.parent);
});
