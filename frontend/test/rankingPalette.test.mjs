import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { scoreTone, rankTone, rankingFor, rankableEntity, sortByOverallTier } from "../src/lib/rankingPalette.mjs";
const css=readFileSync(new URL("../src/App.css",import.meta.url),"utf8");
const tokens=Object.fromEntries([...css.matchAll(/--(rank-[a-z0-9-]+):\s*(#[0-9a-f]{6})/gi)].map(([,name,value])=>[name,value]));
const luminance=(hex)=>hex.slice(1).match(/../g).map(x=>parseInt(x,16)/255).map(v=>v<=.04045?v/12.92:((v+.055)/1.055)**2.4).reduce((a,v,i)=>a+v*[.2126,.7152,.0722][i],0);
const contrast=(a,b)=>{const [l,h]=[luminance(a),luminance(b)].sort((x,y)=>x-y);return (h+.05)/(l+.05);};
test("scores map to nearest integer tone without changing the displayed score",()=>{
 for(let i=0;i<=10;i++) assert.equal(scoreTone(i),String(i));
 assert.equal(scoreTone(6.5),"7");
 for(const v of [null,undefined,"",false,-1,11,NaN]) assert.equal(scoreTone(v),undefined);
});
test("podium colors are limited to the first three places",()=>{
 for(let i=1;i<=3;i++) assert.equal(rankTone(i),String(i));
 assert.equal(rankTone(4),undefined);
});
test("new palette provides readable tier and score contrast on current dark themes",()=>{
 for(const key of ["s","a","b","c","d","f"]) assert.ok(contrast(tokens["rank-tier-"+key],"#0c0d1b")>=4.5,key);
 for(let i=0;i<=10;i++){
  const color=tokens["rank-score-"+i];
  for(const bg of ["#18182d","#1e1728","#151732","#251229","#161733","#0f1e1d","#243152"]) assert.ok(contrast(color,bg)>=4.5,i+" "+bg);
  if(i) assert.ok(luminance(color)>=luminance(tokens["rank-score-"+(i-1)]),String(i));
 }
});

test("badges use exact API tier, not absolute score or local guesses",()=>{
 const data={tiers:[{tier:"S",items:[{slug:"alpha",score:5.2}]},{tier:"D",items:[{slug:"beta",score:4.9}]}]};
 assert.deepEqual(rankingFor(data,"alpha"),{tier:"S",score:5.2});
 assert.deepEqual(rankingFor(data,"beta"),{tier:"D",score:4.9});
 assert.equal(rankingFor(data,"missing"),null);
 assert.equal(rankingFor(undefined,"alpha"),null);
});
test("only weapons and vehicles qualify and masked entities never reveal tiers",()=>{
 assert.equal(rankableEntity({category:"weapons",slug:"alpha",masked:true}),null);
 assert.equal(rankableEntity({category:"characters",slug:"alpha"}),null);
 assert.deepEqual(rankableEntity(null,"/garage/vehicles/alpha"),{category:"vehicles",slug:"alpha"});
 assert.equal(rankableEntity(null,"/garage/vehicles"),null);
 assert.equal(rankableEntity(null,"/garage/compare/weapons"),null);
});

test("best-tier sorting orders complete filtered results before pagination, with NR last",()=>{
 const data={tiers:[{tier:"S",items:[{slug:"alpha",score:9},{slug:"gamma",score:8}]},{tier:"B",items:[{slug:"beta",score:6}]}]};
 const rows=[{slug:"missing",name:"A",category:"vehicles"},{slug:"beta",name:"B",category:"vehicles"},{slug:"gamma",name:"G",category:"vehicles"},{slug:"alpha",name:"Z",category:"vehicles"}];
 assert.deepEqual(sortByOverallTier(rows,{vehicles:data}).map(x=>x.slug),["alpha","gamma","beta","missing"]);
 assert.deepEqual(sortByOverallTier(rows.slice(0,3),{vehicles:data}).map(x=>x.slug),["gamma","beta","missing"]);
 assert.equal(rows[0].slug,"missing");
});
