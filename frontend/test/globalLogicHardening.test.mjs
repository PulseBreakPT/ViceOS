import test from "node:test";
import assert from "node:assert/strict";
import {compareKnown,relatedDossiers,canonicalFilters,collectCatalogue,searchRelevance} from "../src/lib/siteIntelligence.mjs";
import {fuzzyTitle} from "../src/lib/sssIntelligence.mjs";
import {cleanQuestions,rankRound} from "../src/lib/pageIntelligence.mjs";
test("unknown numbers remain last in either sorting direction",()=>{
 for(const dir of [-1,1]) {
  const values=[null,8,NaN,0,3,undefined];
  const sorted=values.sort((a,b)=>compareKnown(a,b,dir,true));
  assert.deepEqual(sorted.slice(0,3),dir===1?[0,3,8]:[8,3,0]);
 }
});
test("related dossiers favor several verified facets and do not reveal hidden entries",()=>{
 const e={category:"vehicles",slug:"a",facets:{type:"Car",manufacturer:"Vapid",region:"unknown"}};
 const make=(slug,facets,extra={})=>({category:"vehicles",slug,name:slug,facets,...extra});
 const rows=[make("b",{type:"Car"}),make("c",{type:"Car",manufacturer:"Vapid"}),make("hidden",{type:"Car",manufacturer:"Vapid"},{spoiler:true}),make("d",{region:"unknown"})];
 assert.deepEqual(relatedDossiers(e,rows).map(x=>x.slug),["c","b"]);
 assert.deepEqual(relatedDossiers({...e,spoiler:true},rows),[]);
});
test("filter sanitization is safe on partial or malformed input",()=>{
 assert.deepEqual(canonicalFilters([null,"type:Car"],["type:Boat","brand: ","class:Sports",3]),["type:Car","class:Sports"]);
 assert.deepEqual(canonicalFilters(null,null),[]);
});
test("catalogue detects inconsistent pagination instead of returning partial data",async()=>{
 await assert.rejects(collectCatalogue(async p=>({items:[],pages:p===1?2:3,page:p})),/changed/);
 await assert.rejects(collectCatalogue(async p=>({items:[],pages:2,page:1})),/unexpected/);
});
test("short search terms require word starts, and typo matching uses distinct words",()=>{
 assert.equal(searchRelevance("ar","Car"),-1);
 assert.equal(searchRelevance("ca","Car"),1);
 assert.equal(fuzzyTitle("sport spore","Sport"),-1);
 assert.equal(fuzzyTitle("sport vehicel","Sport Vehicle"),6);
});
test("quiz removes contradictory prompts and normalizes duplicate answers",()=>{
 const q={prompt:"Who?",options:["A","B"],answer:0};
 assert.deepEqual(cleanQuestions([q,{...q,prompt:"WHO!",answer:1}]),[]);
 assert.deepEqual(cleanQuestions([{...q,options:["São","Sao"]}]),[]);
 const items=[{slug:"a",value:8},{slug:"b",value:8},{slug:"c",value:7},{slug:"d",value:6}];
 assert.equal(rankRound(items,["a","a","c","d"]).score,3);
});
