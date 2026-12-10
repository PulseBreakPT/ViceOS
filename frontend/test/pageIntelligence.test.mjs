import test from "node:test";
import assert from "node:assert/strict";
import {completionFromIndex,quickWins,nextMissions,normalizedPace,validProgressCode,comparableProgress,equipmentComparison,cleanQuestions,rankRound,validScore,runsForGoal,planPins,routeDistance,toggleComparison} from "../src/lib/pageIntelligence.mjs";
test("progress counts actual IDs exactly once and ignores obsolete and false marks",()=>{
 const index={entities:{missions:["a","a","b"],vehicles:["car"]},kinds:[{key:"cards",name:"Cards",group:"Collectibles",ids:["p","q"]}]};
 const result=completionFromIndex(index,{"missions/a":true,"missions/obsolete":true,"missions/b":false,"vehicles/car":true,"pin:cards:p":true,"pin:cards:stale":true});
 assert.equal(result.got,3);assert.equal(result.total,5);assert.equal(result.pct,60);
 assert.equal(completionFromIndex(null,{}),null);
});
test("quick wins minimize remaining items and story uses numeric chapter order",()=>{
 assert.equal(quickWins([{key:"a",n:900,total:1000},{key:"b",n:2,total:3}])[0].key,"b");
 const rows=[{slug:"late",facets:{chapter:"Chapter 10"},order:1},{slug:"early",facets:{chapter:"Chapter 2"},order:3},{slug:"side",facets:{chapter:"Chapter 1",type:"Side mission"}}];
 assert.deepEqual(nextMissions(rows,{}).map(e=>e.slug),["early","late"]);
 assert.equal(normalizedPace(0),5);assert.equal(normalizedPace(Infinity),15);
});
test("shared progress validates schema and compares only matching denominators",()=>{
 const good={v:1,n:"Player",r:[["missions",5,10],["pins",5,10]]};
 assert.deepEqual(validProgressCode(good),good);
 for(const r of [[["missions",11,10]],[["missions",-1,10]],[["missions",1,10],["missions",1,10]],[["unknown",1,2]],[["pins",1.5,2]]])assert.equal(validProgressCode({...good,r}),null);
 const result=comparableProgress([{key:"missions",n:4,total:10},{key:"pins",n:10,total:20}],good.r);
 assert.equal(result.own,40);assert.equal(result.theirs,50);assert.equal(result.total,10);
});
test("comparisons exclude missing bars and distinguish tied best from unique wins",()=>{
 const defs=[["speed","Speed"],["handling","Handling"],["strength","Strength"]];
 const result=equipmentComparison([{slug:"a",stats:{speed:8,handling:8,strength:10}},{slug:"b",stats:{speed:8,handling:6}},{slug:"c",stats:{speed:7,handling:5}},{slug:"masked",masked:true,stats:{}}],defs);
 assert.deepEqual(result.common,["speed","handling"]);
 assert.equal(result.results.a.wins,1);assert.equal(result.results.a.ties,1);assert.equal(result.results.a.dominates,0);
 assert.equal(result.best.strength,null);assert.equal(result.results.b.wins,0);
});
test("question sets reject invalid or duplicate choices; rank ties score fairly",()=>{
 const q={prompt:"Test?",options:["A","B"],answer:0};
 assert.deepEqual(cleanQuestions([q,q,{...q,answer:9},{...q,options:["A","a"]}]),[q]);
 const items=[{slug:"a",value:8},{slug:"b",value:8},{slug:"c",value:7},{slug:"d",value:6}];
 assert.equal(rankRound(items,["b","a","c","d"]).score,4);
 assert.equal(rankRound(items.slice(0,3),[]),null);
 assert.equal(validScore(4,3),false);assert.equal(validScore(1,0),false);
});
test("payout calculations distinguish scenarios without inventing timing or income",()=>{
 assert.deepEqual(runsForGoal(100,{min:10,max:30}),{optimistic:4,typical:5,conservative:10});
 assert.equal(runsForGoal(100,{min:0,max:10}).conservative,null);
 assert.equal(runsForGoal(100,{min:30,max:10}),null);
});
test("route optimisation is deterministic, preserves stops and never lengthens nearest-neighbour path",()=>{
 const start=[0,0],pins=[[1,0,3,2],[2,0,5,0],[3,0,1,1],[4,0,1,4],[5,0,7,5]];
 const nearest=[];const pool=[...pins];let prev=start;
 while(pool.length){pool.sort((a,b)=>Math.hypot(a[2]-prev[0],a[3]-prev[1])-Math.hypot(b[2]-prev[0],b[3]-prev[1]));const p=pool.shift();nearest.push(p);prev=[p[2],p[3]];}
 const route=planPins(start,pins);
 assert.deepEqual(route.map(p=>p[0]).sort(),pins.map(p=>p[0]).sort());
 assert.ok(routeDistance(start,route)<=routeDistance(start,nearest)+1e-8);
 assert.deepEqual(planPins(start,[...pins].reverse()),route);
 assert.deepEqual(planPins(start,[]),[]);
});

test("comparison selections are independent by category and limited to three each",()=>{
 let rows=[];
 const e=(category,slug)=>({category,slug,name:slug});
 for(const slug of ["a","b","c","d"])rows=toggleComparison(rows,e("vehicles",slug));
 rows=toggleComparison(rows,e("weapons","w"));
 assert.deepEqual(rows.filter(x=>x.category==="vehicles").map(x=>x.slug),["b","c","d"]);
 assert.equal(rows.filter(x=>x.category==="weapons").length,1);
 rows=toggleComparison(rows,e("vehicles","c"));
 assert.deepEqual(rows.map(x=>x.slug),["b","d","w"]);
});
