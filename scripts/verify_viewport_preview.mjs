import { readFile, stat, writeFile } from "node:fs/promises";
import { createHash } from "node:crypto";
import { resolve } from "node:path";
import { pathToFileURL } from "node:url";

export const groups = {
  "tablet-desktop":["tablet","desktop"], "landscape-mobile":["mobile-landscape","mobile"],
  "tv-small":["tv-1080p","mobile-small"], "tv-4k":["tv-4k"],
};
const viewports=Object.values(groups).flat();
const shots=["home.png","guides.png","map.png","garage-compare.png","more-characters.png","track.png"];
const proofFiles=(names,four)=>names.flatMap(v=>[...shots,...(v==="tv-4k"&&four?["guides-chromium-full.png"]:[])].map(p=>`responsive-preview/${v}/${p}`));
const must=(ok,what)=>{if(!ok)throw Error(what);};
const hex=(x,n)=>typeof x==="string"&&x.length===n&&/^[a-f0-9]+$/.test(x);
const key=r=>JSON.stringify([r.viewport,r.path,r.sample]);
const four=(r)=>{
  const x=r.preview4k, controls=["page-title","catalog-search-input","guide-sort-summary","guide-browse-platform"];
  return x?.passed===true&&x.renderer==="full-chromium-headless"&&x.viewport?.join(",")==="3840,2160"&&
    x.touchMode===true&&Array.isArray(x.controls)&&x.controls.length===4&&
    [...x.controls.map(y=>y.id)].sort().join()===controls.sort().join()&&
    x.controls.every(y=>y.visible===true)&&x.screenshots?.includes("guides.png")&&x.screenshots?.includes("guides-chromium-full.png");
};
const good=r=>r.passed===true&&r.failed===0&&Array.isArray(r.results)&&r.results.length===r.checks&&
  r.checks===r.expectedChecks&&r.results.every(x=>x.passed===true&&typeof x.sample==="boolean"&&
    typeof x.path==="string"&&x.path.startsWith("/")&&Array.isArray(x.issues)&&!x.issues.length);
const scalarMatches=(a,b)=>a&&b&&Object.keys(a).length===Object.keys(b).length&&
  Object.keys(a).every(k=>Object.hasOwn(b,k)&&a[k]===b[k]);

export function verify(baseline, fragments, identity) {
  must(hex(identity.sha,40)&&hex(identity.digest,64),"Invalid build identity");
  const same=r=>r.identity?.sha===identity.sha&&r.identity.digest===identity.digest;
  const png=(r,names,extra)=>{const expected=proofFiles(names,extra);must(r.proofs&&Object.keys(r.proofs).length===expected.length&&
    expected.every(name=>hex(r.proofs[name],64)),"Screenshot proof missing or malformed");};
  must(same(baseline)&&!baseline.previewShard&&good(baseline)&&four(baseline),"Invalid full baseline");
  must(baseline.checks===1512&&baseline.registeredRoutes===175&&viewports.every(v=>baseline.results.filter(r=>r.viewport===v).length===216),"Wrong full target inventory");
  for(const gate of ["controls","navigation"]){
    must(baseline[gate]?.length===7&&viewports.every(v=>baseline[gate].filter(r=>r.viewport===v&&r.passed===true).length===1),"Invalid serial gate");
  }
  must(baseline.controls.find(x=>x.viewport==="desktop")?.aholBlistaPickupSpoilerGated===true,"Serial spoiler gate missing");
  png(baseline,viewports,true);
  const keys=new Set(baseline.results.map(key));
  must(keys.size===1512&&fragments.length===4,"Duplicate serial targets or wrong shard count");
  const seen=new Set();
  for(const r of fragments){
    const name=r.previewShard, vs=Object.hasOwn(groups,name)?groups[name]:null;
    must(vs&&!seen.has(name)&&same(r)&&good(r),"Invalid shard identity/status");
    seen.add(name);
    must(r.registeredRoutes===baseline.registeredRoutes&&r.representativeSlugs===baseline.representativeSlugs&&r.checks===vs.length*216,"Shard target mismatch");
    must(name==="tv-4k"?four(r):r.preview4k==null,"Wrong independent 4K gate");
    png(r,vs,name==="tv-4k");
    for(const gate of ["controls","navigation"]){
      must(r[gate]?.length===vs.length&&new Set(r[gate].map(x=>x.viewport)).size===vs.length,"Shard gate list mismatch");
      for(const row of r[gate])must(vs.includes(row.viewport)&&scalarMatches(row,baseline[gate].find(i=>i.viewport===row.viewport)),"Shard gate values differ");
    }
    for(const row of r.results)must(vs.includes(row.viewport)&&keys.delete(key(row)),"Missing, repeated or altered target");
  }
  must(!keys.size&&seen.size===4,"Incomplete parallel coverage");
  return {checks:1512,viewportProfiles:7,shards:4,pngPerStrategy:43,serialAuditMs:baseline.durationMs,
    shardAuditMs:Object.fromEntries(fragments.map(s=>[s.previewShard,s.durationMs]))};
}

async function ingest(folder, names, extra){
  const read=async n=>JSON.parse(await readFile(resolve(folder,n),"utf8"));
  const r=await read("audit.json");
  r.identity=await read("identity.json");
  r.proofs={};
  for(const name of proofFiles(names,extra)){
    const p=resolve(folder,name), s=await stat(p);
    must(s.isFile()&&s.size>=24&&s.size<=20_000_000,"Missing/invalid PNG "+name);
    const bytes=await readFile(p);
    must(bytes.subarray(0,8).equals(Buffer.from([137,80,78,71,13,10,26,10])),"Invalid PNG signature "+name);
    r.proofs[name]=createHash("sha256").update(bytes).digest("hex");
  }
  return r;
}
if(process.argv[1]&&pathToFileURL(resolve(process.argv[1])).href===import.meta.url){
  const [folder,commit,digest,result]=process.argv.slice(2);
  must(folder&&commit&&digest&&result,"Usage: verify_viewport_preview.mjs FOLDER SHA DIGEST RESULT");
  const baseline=await ingest(resolve(folder,"serial"),viewports,true);
  const shards=await Promise.all(Object.entries(groups).map(([id,names])=>ingest(resolve(folder,id),names,id==="tv-4k")));
  const out=verify(baseline,shards,{sha:commit,digest});
  await writeFile(result,JSON.stringify(out,null,2)+"\n");
  console.log(JSON.stringify(out));
}
