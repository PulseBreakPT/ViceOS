import test from "node:test";
import assert from "node:assert/strict";
import {spawnSync} from "node:child_process";
import {fileURLToPath} from "node:url";
import {PROFILES, METRICS, scoreEntry, rankEquipment} from "../src/lib/tierIntelligence.mjs";
const v=(slug,stats,cls="Sports",type="Car",spoiler=false)=>({slug,name:slug,category:"vehicles",subtitle:null,source:null,facets:{class:cls,type},stats,spoiler});
const w=(slug,stats,cls="Pistol")=>({slug,name:slug,category:"weapons",subtitle:null,source:null,facets:{class:cls},stats,spoiler:false});
const bars=n=>({speed:n,acceleration:n,handling:n,offroad:n,strength:n});
const rows=[v("best",bars(9)),v("tie-a",bars(8)),v("tie-b",bars(8),"SUV","Truck"),v("balanced",bars(7)),v("weak",bars(2)),v("hidden",bars(10),"Sports","Car",true),v("missing",{speed:10}),v("partial",{speed:9,acceleration:8,handling:8}),v("invalid",{speed:11,acceleration:-1,handling:NaN}),w("pistol",{damage:6,accuracy:7,range:5,fire_rate:4}),w("rifle",{damage:8,accuracy:9,range:8,fire_rate:6},"Rifle"),w("partial-gun",{damage:8,accuracy:7,range:6}),w("unknown",{damage:null,accuracy:"8"})];
const flatten=result=>result.tiers.flatMap(t=>t.items.map(e=>({...e,tier:t.tier})));
test("overall excludes incomplete, invalid and spoiler rows; ties share global grade",()=>{
 const result=rankEquipment(rows,"vehicles");
 const ranked=flatten(result);
 assert.equal(result.total,6);
 assert.equal(result.unranked,2);
 assert.equal(ranked.find(x=>x.slug==="best").tier,"S");
 assert.equal(ranked.find(x=>x.slug==="tie-a").tier,ranked.find(x=>x.slug==="tie-b").tier);
 assert.equal(ranked.find(x=>x.slug==="tie-a").rank,ranked.find(x=>x.slug==="tie-b").rank);
 assert.equal(ranked.find(x=>x.slug==="partial").coverage,75);
 assert.equal(scoreEntry(v("bad",{speed:10}),"vehicles"),null);
 assert.equal(scoreEntry(v("zero",bars(0)),"vehicles").score,0);
});
test("filtering preserves score, tier and global/class positions",()=>{
 const all=flatten(rankEquipment(rows,"vehicles"));
 const subset=flatten(rankEquipment(rows,"vehicles","overall","Truck"));
 assert.deepEqual(subset,all.filter(e=>e.facets.type==="Truck"));
});
test("balanced equipment outranks equally averaged but unbalanced bars; profiles respond to their weights",()=>{
 const balanced=scoreEntry(v("a",bars(7)),"vehicles");
 const unbalanced=scoreEntry(v("b",{speed:9,acceleration:9,handling:3,offroad:7,strength:7}),"vehicles");
 assert.ok(balanced.score>unbalanced.score);
 const car=v("road",{speed:9,acceleration:9,handling:9,offroad:1,strength:1});
 assert.ok(scoreEntry(car,"vehicles","road").score>scoreEntry(car,"vehicles","terrain").score);
 assert.equal(scoreEntry(v("only",{speed:8}),"vehicles","speed").score,8);
});
test("weak pools never force an S tier; scores remain bounded",()=>{
 const weak=Array.from({length:20},(_,i)=>v("w"+i,bars(i%4)));
 assert.equal(rankEquipment(weak,"vehicles").tiers[0].items.length,0);
 for(const item of flatten(rankEquipment(weak,"vehicles"))) assert.ok(item.score>=0&&item.score<=10);
});
test("Python and JS engines produce identical results for every supported mode and group",()=>{
 const cases=Object.keys(PROFILES).flatMap(cat=>[...Object.keys(PROFILES[cat]),...METRICS[cat]].flatMap(by=>[null,cat==="vehicles"?"Truck":"Pistol"].map(group=>({cat,by,group}))));
 const root=fileURLToPath(new URL("../../",import.meta.url));
 const process=spawnSync("python3",["-c","import json,sys; sys.path.insert(0,'backend'); from tier_intelligence import rank_equipment; d=json.load(sys.stdin); print(json.dumps([rank_equipment(d['rows'],c['cat'],c['by'],c['group']) for c in d['cases']]))"],{cwd:root,input:JSON.stringify({rows,cases}),encoding:"utf8"});
 assert.equal(process.status,0,process.stderr);
 assert.deepEqual(JSON.parse(process.stdout),cases.map(c=>rankEquipment(rows,c.cat,c.by,c.group)));
});
