import test from "node:test";
import assert from "node:assert/strict";
import {adaptiveContentPolicy,hubUsesList,routeLinkPresentation,uniqueLinks,knownField} from "../src/lib/adaptiveContent.mjs";
import {scoreAdaptive,tier,observedMetrics} from "../src/lib/adaptiveScore.mjs";
test("policy distinguishes navigation, catalogues, progress and tools",()=>{
 assert.equal(adaptiveContentPolicy({template:"catalog",entity:"vehicles"}).format,"visual");
 assert.equal(adaptiveContentPolicy({template:"catalog",entity:"guides"}).format,"list");
 assert.equal(adaptiveContentPolicy({template:"catalog",entity:"trophies"}).format,"progress");
 assert.equal(adaptiveContentPolicy({template:"catalog",entity:"vehicles"},"car").format,"editorial");
 assert.equal(adaptiveContentPolicy({template:"map"}).format,"map");
 assert.equal(hubUsesList({template:"hub",path:"/tools"}),true);
 assert.equal(hubUsesList({template:"hub",path:"/play"}),false);
 assert.equal(routeLinkPresentation({feature:true}),"feature");
 assert.deepEqual(uniqueLinks(["/a","/a","/b",null]),["/a","/b"]);
 assert.equal(knownField("unknown"),false);assert.equal(knownField(0),true);
});
test("score weights and unknown evidence",()=>{
 assert.equal(scoreAdaptive().score,null);
 const provisional=scoreAdaptive({organization:1,responsiveness:0});
 assert.equal(provisional.score,50);assert.equal(provisional.coverage,30);assert.equal(provisional.tier,null);
 const perfect=scoreAdaptive({organization:1,hierarchy:1,navigation:1,responsiveness:1,performance:1,accessibility:1,consistency:1,integrity:1});
 assert.equal(perfect.score,100);assert.equal(perfect.tier,"SSS");
 assert.equal(tier(97),"SS");assert.equal(tier(69),"C");
 assert.equal(observedMetrics({headingCount:1,nestedCards:0,hasOverflow:false}).performance,null);
});
