import test from "node:test";
import assert from "node:assert/strict";
import { groups, verify } from "../scripts/verify_viewport_preview.mjs";

const viewports=Object.values(groups).flat();
const identity={sha:"a".repeat(40),digest:"b".repeat(64)};
const names=["home.png","guides.png","map.png","garage-compare.png","more-characters.png","track.png"];
function proofs(vs,extra){
  return Object.fromEntries(vs.flatMap(v=>[...names,...(v==="tv-4k"&&extra?["guides-chromium-full.png"]:[])]
    .map(p=>[`responsive-preview/${v}/${p}`,"c".repeat(64)])));
}
function fixture(){
  const controls4k=["page-title","catalog-search-input","guide-sort-summary","guide-browse-platform"];
  const four={passed:true,renderer:"full-chromium-headless",viewport:[3840,2160],touchMode:true,
    controls:controls4k.map(id=>({id,visible:true})),screenshots:["guides.png","guides-chromium-full.png"]};
  const screens=viewports.flatMap(viewport=>Array.from({length:216},(_,i)=>({
    viewport,path:"/fixture-"+i,sample:i>=175,passed:true,issues:[],
  })));
  const navigation=viewports.map(viewport=>({viewport,passed:true,menuLinks:175,indexLinks:175}));
  const controls=viewports.map(viewport=>({viewport,passed:true,storySpoilersStillGated:true,
    ...(["desktop","mobile"].includes(viewport)?{recordShardLocalGzipBytes:{total:42}}:{}),
    ...(viewport==="desktop"?{aholBlistaPickupSpoilerGated:true}:{})}));
  const baseline={identity,checks:1512,expectedChecks:1512,failed:0,passed:true,registeredRoutes:175,
    representativeSlugs:41,results:screens,preview4k:four,navigation,controls,proofs:proofs(viewports,true)};
  const shards=Object.entries(groups).map(([name,vs])=>({
    ...baseline, previewShard:name, checks:vs.length*216, expectedChecks:vs.length*216, preview4k:name==="tv-4k"?four:null,
    navigation:navigation.filter(x=>vs.includes(x.viewport)),controls:controls.filter(x=>vs.includes(x.viewport)),
    results:screens.filter(x=>vs.includes(x.viewport)),proofs:proofs(vs,name==="tv-4k"),
  }));
  return [structuredClone(baseline),structuredClone(shards)];
}
test("checks all 1512 paths, all controls and 43 screenshot files per strategy",()=>{
  const [a,b]=fixture(); assert.equal(verify(a,b,identity).pngPerStrategy,43);
});
const mutants={
  "missing shard":d=>d.pop(),
  "other build":d=>d[0].identity.digest="f".repeat(64),
  "other commit":d=>d[0].identity.sha="f".repeat(40),
  "missing control field":d=>delete d[0].controls.find(x=>x.viewport==="desktop").aholBlistaPickupSpoilerGated,
  "4K wrong geometry":d=>d[3].preview4k.viewport=[1920,1080],
  "4K hidden control":d=>d[3].preview4k.controls[2].visible=false,
  "portrait case replaced":d=>d[1].results[0]=d[1].results[1],
  "wrong sample flag":d=>d[0].results[0].sample=true,
  "capture removed":d=>delete d[0].proofs[Object.keys(d[0].proofs)[0]],
  "malformed evidence hash":d=>d[0].proofs[Object.keys(d[0].proofs)[0]]="wrong",
  "changed nested control":d=>d[0].controls.find(x=>x.viewport==="desktop").recordShardLocalGzipBytes.total++,
  "missing nested control":d=>delete d[0].controls.find(x=>x.viewport==="desktop").recordShardLocalGzipBytes.total,
  "control failure":d=>d[0].controls[0].passed=false,
  "issue disguised as success":d=>d[2].results[0].issues=["render failure"],
};
for(const [name,mutate] of Object.entries(mutants))test("reject "+name,()=>{
  const [a,b]=fixture(); mutate(b); assert.throws(()=>verify(a,b,identity));
});
