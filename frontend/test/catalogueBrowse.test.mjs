import test from "node:test";
import assert from "node:assert/strict";
import { guideIndex, primaryCatalogueFacet } from "../src/lib/catalogueBrowse.mjs";

const route = (slug, title, extra={}) => ({path:"/guides/"+slug,parent:"/guides",title, ...extra});
const entry = (slug, name, type, extra={}) => ({category:"guides",slug,name,facets:{type}, ...extra});
const tracks = groups => groups.flatMap(group => group.items.map(item => item.path));

test("classifies routed guides and all reference records, preserving unique URLs and filtering spoilers", () => {
  const options = {
    routes: [route("field-manual","Field Manual"),route("controls","Controls"),route("future","Future guide"),
      route("spoiler","Ending",{spoiler:true}),route("outside","Outside",{parent:"/story"})],
    entries: [entry("controls","Controls record","Equipment"), entry("binoculars","Binoculars","Equipment"),
      entry("completion-reference-races","Unique races","100% completion"),
      entry("card-set-reference-sample","Card set","Collectible card sets"),
      entry("bank-vault-jobs","Bank Vault Jobs"), entry("hidden","Masked record",null,{masked:true})],
  };
  const groups = guideIndex(options);
  assert.deepEqual(groups.map(g=>g.key),["start","play","money","completion","collectibles","other"]);
  assert.equal(tracks(groups).length,7);
  assert.equal(new Set(tracks(groups)).size,7);
  assert.equal(groups[0].items.find(i=>i.path.endsWith("/controls")).entry.slug,"controls");
  assert.ok(tracks(guideIndex({...options,spoilers:true})).includes("/guides/spoiler"));
  assert.ok(!tracks(guideIndex({...options,query:"Ending"})).includes("/guides/spoiler"));
});

test("searches routed article titles and record summaries and sorts within category", () => {
  const routes=[route("ps5-cloud-save-check","Zulu Cloud",{blurb:"Download a save"}),
    route("ps5-remote-play","Alpha Remote",{blurb:"Stream your own console"})];
  const entries=[entry("using-the-map","Map",null,{summary:"Interactive pins for Vice City"})];
  assert.deepEqual(tracks(guideIndex({routes,entries,query:"own console"})),["/guides/ps5-remote-play"]);
  assert.deepEqual(tracks(guideIndex({routes,entries,query:"interactive pins"})),["/guides/using-the-map"]);
  assert.deepEqual(guideIndex({routes,sort:"name"})[0].items.map(i=>i.name),["Alpha Remote","Zulu Cloud"]);
});

test("large-catalogue shortcuts use a real facet without overriding route presets", () => {
  for (const cat of ["landmarks","animals","businesses","shops","clothing","vehicles"]) assert.equal(primaryCatalogueFacet(cat),"type");
  assert.equal(primaryCatalogueFacet("characters"),"role");
  assert.equal(primaryCatalogueFacet("secrets"),"collection");
  assert.equal(primaryCatalogueFacet("weapons",["class"]),null);
  assert.equal(primaryCatalogueFacet("news"),null);
});
