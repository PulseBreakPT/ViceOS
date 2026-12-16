import test from "node:test";
import assert from "node:assert/strict";
import { currentRouteManifest } from "./currentRouteManifest.mjs";
import { createRouteIndex, rankedRouteSearch, routeMatchesWords } from "../src/lib/siteIntelligence.mjs";
import { navigationCrumbs, NAV_GROUPS, navigationModel, navLocation, initialNavigation, contextualLinks, quickLinks, recentPages, favoriteShortcuts, compactCrumbs, homeNavigationLinks, MENU_PREVIEW_LIMIT, topicPreview, QUICK_PATHS } from "../src/lib/navigation2.mjs";
const m=createRouteIndex(currentRouteManifest());
const routes=groups=>groups.flatMap(g=>[g.overview,...g.topics.flatMap(t=>t.routes)].filter(Boolean));

test("unified hierarchy covers each current route exactly once, with Home separate",()=>{
  const all=routes(navigationModel(m,true)).map(r=>r.path);
  assert.equal(NAV_GROUPS.filter(g=>g.id!=="account").length,8);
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
  assert.deepEqual(compactCrumbs([["Home","/"],["Explore","/explore"],["Locations","/locations"],["Example"]]),[["Explore","/explore"],["Locations","/locations"],["Example"]]);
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

test("collapsed navigation caps each topic and keeps the current page visible",()=>{
  for (const g of navigationModel(m,true)) for (const t of g.topics) {
    const current=t.routes.at(-1)?.path;
    const visible=topicPreview(t.routes,current);
    assert.ok(visible.length<=MENU_PREVIEW_LIMIT);
    assert.ok(visible.some(r=>r.path===current));
    assert.deepEqual(topicPreview(t.routes,current,true),t.routes);
    assert.equal(new Set(visible.map(r=>r.path)).size,visible.length);
  }
  assert.ok(navigationModel(m,true).find(g=>g.id==="guides").topics.some(t=>t.routes.length>=10));
});

test("common journeys stay in place with or without browsing history",()=>{
  const noisyHistory=["/about","/media","/privacy","/news"].map(path=>({path}));
  const noisyFavorites={"weapons/a":{category:"weapons"},"animals/a":{category:"animals"}};
  assert.deepEqual(quickLinks(m,noisyHistory,noisyFavorites,"/").map(r=>r.path),QUICK_PATHS);
  for (const g of navigationModel(m,false)) {
    const paths=homeNavigationLinks(g,m).map(r=>r.path);
    assert.ok(paths.length>=3&&paths.length<=4,g.id);
    assert.equal(new Set(paths).size,paths.length);
    assert.ok(paths.every(path=>m.byPath[path]&&!m.byPath[path].spoiler&&path!==g.overview?.path));
  }
});

test("Portuguese player terms lead to existing pages without changing the route registry",()=>{
  for(const [query,path] of [
    ["plantas interiores","/guides/enterable-buildings"],["mapa interativo","/map"],
    ["missões principais","/track/missions"],["comparar carros","/garage/compare"],
    ["códigos batota","/cheats"],["troféus","/track/trophies"],
  ]){
    assert.ok(rankedRouteSearch(m.routes,query,8,false).some(x=>x.path===path),query);
    assert.ok(routeMatchesWords(m.byPath[path],query),query);
  }
  assert.ok(!routeMatchesWords(m.byPath["/garage/vehicles"],"mapa 3d"));
});

test("visible sections and breadcrumbs share one hierarchy",()=>{
  assert.deepEqual(NAV_GROUPS.map(g=>g.label),["World","Database","Story","Economy","Guides","Progress","Media","Tools","Account & help"]);
  for(const [path,id] of [["/track/missions","story"],["/properties","economy"],["/money/calculator","site"],["/garage/vehicles","garage"]]){
    const page=m.byPath[path];
    assert.equal(navLocation(page).group,id);
    const group=NAV_GROUPS.find(g=>g.id===id);
    assert.deepEqual(navigationCrumbs(m,page,[[page.title,path]]),[[group.label,group.hub],[page.title,path]]);
  }
});
