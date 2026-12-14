import { AQUATIC_PIN, LEGACY_LEVIATHAN_PIN, progressPinKind } from "./mapLayers.mjs";
import { textKey } from "./sssIntelligence.mjs";
// Deterministic page-specific decision rules. All inputs are game-catalogue records.
export const TRACKED = [["missions","Missions","/walkthrough"],["trophies","Trophies","/track/trophies"],["challenges","Challenges","/challenges"],["vehicles","Vehicle collections","/garage/collections"],["outfits","Wardrobe","/style/wardrobe"]];
export const PIN_GROUPS = ["Collectibles","Activities","Crime"];
export const foundKey = (kind,id) => `pin:${progressPinKind(kind,id)}:${id}`;
export const isDone = (done,key) => done?.[key] === true;
export const validBar = v => typeof v==="number"&&Number.isFinite(v)&&v>=0&&v<=10;
const cmp=(a,b)=>a===b?0:a<b?-1:1;
const sum=(list,key)=>list.reduce((a,x)=>a+x[key],0);

export function completionFromIndex(index,done){
  if(!index || !index.entities || !Array.isArray(index.kinds))return null;
  const tally=(ids,keyFor)=>{const unique=[...new Set(ids)];return {total:unique.length,n:unique.filter(id=>isDone(done,keyFor(id))).length};};
  const rows=TRACKED.map(([key,label,to])=>({key,label,to,...tally(index.entities[key]||[],id=>key+"/"+id)}));
  const sets=index.kinds.filter(k=>PIN_GROUPS.includes(k.group)).map(k=>({key:k.key,label:k.name,colour:k.colour,group:k.group,...tally(k.ids||[],id=>foundKey(k.key,id))}));
  const all=[...rows,{key:"pins",label:"Map pins",to:"/map",n:sum(sets,"n"),total:sum(sets,"total")}];
  const got=sum(all,"n"),total=sum(all,"total");
  return {rows:all,sets,got,total,pct:total?got/total*100:0};
}

export function quickWins(sets,limit=6){
  return sets.filter(s=>s.n>0&&s.n<s.total).sort((a,b)=>(a.total-a.n)-(b.total-b.n)||b.n/b.total-a.n/a.total||cmp(a.key,b.key)).slice(0,limit);
}
const storyNumber=e=>{const n=String(e.facets?.chapter||"").match(/\bchapter\s+(\d+)/i);return n?Number(n[1]):Infinity;};
export function nextMissions(items,done,limit=6){
  return items.filter(e=>e.facets?.type!=="Side mission"&&!isDone(done,`missions/${e.slug}`)).sort((a,b)=>storyNumber(a)-storyNumber(b)||(Number.isFinite(a.order)?a.order:Infinity)-(Number.isFinite(b.order)?b.order:Infinity)||cmp(a.slug,b.slug)).slice(0,limit);
}
export function normalizedPace(value){const n=Number(value);return Number.isFinite(n)?Math.min(100,Math.max(5,Math.round(n/5)*5)):15;}
export function validProgressCode(obj){
  const allowed=new Set([...TRACKED.map(([key])=>key),"pins"]);
  if(obj?.v!==1||typeof obj.n!=="string"||obj.n.length>80||!Array.isArray(obj.r)||!obj.r.length||obj.r.length>allowed.size)return null;
  const seen=new Set();
  for(const row of obj.r){
    if(!Array.isArray(row)||row.length!==3)return null;
    const [key,n,total]=row;
    if(!allowed.has(key)||seen.has(key)||!Number.isSafeInteger(n)||!Number.isSafeInteger(total)||n<0||total<0||n>total||total>1e7)return null;
    seen.add(key);
  }
  return {v:1,n:obj.n.trim()||"Player",r:obj.r};
}
export function comparableProgress(own,friend){
  const rows=own.flatMap(r=>{const f=friend.find(x=>x[0]===r.key);return f&&r.total===f[2]&&r.total>0?[{key:r.key,total:r.total,own:r.n,theirs:f[1]}]:[];});
  const total=sum(rows,"total");
  return {rows,total,own:total?sum(rows,"own")/total*100:null,theirs:total?sum(rows,"theirs")/total*100:null};
}
export function equipmentComparison(entries,defs){
  const visible=entries.filter(e=>e&&!e.masked);
  const keys=defs.map(([key])=>key);
  const common=visible.length>=2?keys.filter(k=>visible.every(e=>validBar(e.stats?.[k]))):[];
  const best=Object.fromEntries(keys.map(k=>[k,common.includes(k)?Math.max(...visible.map(e=>e.stats[k])):null]));
  const results=Object.fromEntries(visible.map(e=>{
    const known=keys.filter(k=>validBar(e.stats?.[k]));
    const wins=common.filter(k=>e.stats[k]===best[k]&&visible.filter(other=>other.stats[k]===best[k]).length===1).length;
    const ties=common.filter(k=>e.stats[k]===best[k]&&visible.filter(other=>other.stats[k]===best[k]).length>1).length;
    const dominates=visible.filter(other=>other!==e&&common.length===keys.length&&common.every(k=>e.stats[k]>=other.stats[k])&&common.some(k=>e.stats[k]>other.stats[k])).length;
    return [e.slug,{known:known.length,wins,ties,dominates}];
  }));
  return {best,common,results};
}
export function validScore(score,total){return Number.isFinite(score)&&Number.isFinite(total)&&total>0&&score>=0&&score<=total;}
export function cleanQuestions(list){
  if(!Array.isArray(list))return [];
  const byPrompt=new Map(), conflicts=new Set();
  for(const q of list){
    if(!q||typeof q.prompt!=="string"||!textKey(q.prompt)||!Array.isArray(q.options)||q.options.length<2||q.options.some(o=>typeof o!=="string"||!textKey(o))||new Set(q.options.map(textKey)).size!==q.options.length||!Number.isInteger(q.answer)||q.answer<0||q.answer>=q.options.length)continue;
    const key=JSON.stringify([textKey(q.prompt),q.image||""]);
    const prior=byPrompt.get(key);
    if(prior&&textKey(prior.options[prior.answer])!==textKey(q.options[q.answer]))conflicts.add(key);
    if(!prior)byPrompt.set(key,q);
  }
  return [...byPrompt].filter(([key])=>!conflicts.has(key)).map(([,q])=>q);
}
export function rankRound(items,order){
  if(!Array.isArray(items)||items.length!==4||new Set(items.map(e=>e.slug)).size!==4||items.some(e=>!validBar(e.value)))return null;
  const values=new Map(items.map(e=>[e.slug,e.value]));
  const sorted=[...items].sort((a,b)=>b.value-a.value||cmp(a.slug,b.slug));
  const correct=sorted.map(e=>e.slug);
  const seen=new Set();
  const score=(Array.isArray(order)?order:[]).slice(0,items.length).filter((slug,i)=>{
    if(seen.has(slug))return false;
    seen.add(slug);
    return values.has(slug)&&values.get(slug)===sorted[i]?.value;
  }).length;
  return {correct,score};
}
export const validTake=t=>typeof t?.min==="number"&&typeof t.max==="number"&&Number.isFinite(t.min)&&Number.isFinite(t.max)&&t.min>=0&&t.max>=t.min;
export const midTake=t=>(t.min+t.max)/2;
export function runsForGoal(goal,t){
  if(!validTake(t)||!Number.isFinite(goal)||goal<0)return null;
  if(goal===0)return {optimistic:0,typical:0,conservative:0};
  const calc=v=>v>0?Math.ceil(goal/v):null;
  return {optimistic:calc(t.max),typical:calc(midTake(t)),conservative:calc(t.min)};
}
const distance=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1]);
const point=p=>[p[2],p[3]];
export function routeDistance(start,pins){
  let total=0,prev=start;
  for(const p of pins){total+=distance(prev,point(p));prev=point(p);}
  return total;
}
// Nearest neighbour followed by bounded open-path 2-opt. It estimates geometric
// distance only; it has no road graph, traffic or measured travel time.
export function planPins(start,pins){
  if(!Array.isArray(start)||start.length!==2||!start.every(Number.isFinite))return [];
  const pool=pins.filter(p=>Array.isArray(p)&&Number.isFinite(p[2])&&Number.isFinite(p[3])).sort((a,b)=>cmp(String(b[0]),String(a[0])));
  const out=[];let current=start;
  while(pool.length){
    let best=0,dist=Infinity;
    for(let i=0;i<pool.length;i++){const d=distance(current,point(pool[i]));if(d<dist){best=i;dist=d;}}
    const [pin]=pool.splice(best,1);out.push(pin);current=point(pin);
  }
  // Limit work on huge sets so the UI remains usable.
  if(out.length>600)return out;
  for(let pass=0;pass<4;pass++){
    let improved=false;
    for(let i=0;i<out.length-1;i++)for(let j=i+1;j<out.length;j++){
      const before=i?point(out[i-1]):start,a=point(out[i]),b=point(out[j]),after=j+1<out.length?point(out[j+1]):null;
      const old=distance(before,a)+(after?distance(b,after):0);
      const next=distance(before,b)+(after?distance(a,after):0);
      if(next+1e-8<old){out.splice(i,j-i+1,...out.slice(i,j+1).reverse());improved=true;}
    }
    if(!improved)break;
  }
  return out;
}

export function toggleComparison(list,entry){
  if(!entry||!["vehicles","weapons"].includes(entry.category)||!entry.slug)return list;
  const rows=Array.isArray(list)?list:[];
  const same=e=>e.category===entry.category&&e.slug===entry.slug;
  if(rows.some(same))return rows.filter(e=>!same(e));
  const others=rows.filter(e=>e.category!==entry.category);
  const own=rows.filter(e=>e.category===entry.category).slice(-2);
  return [...others,...own,{category:entry.category,slug:entry.slug,name:entry.name}];
}

// Copy a pre-correction dive mark once without deleting either map pin's mark.
// A subsequent unmark is intentional and must not be re-imported on reload.
const AQUATIC_MIGRATION = "migration:aquatic-bones-v1";
export function migrateAquaticBonesProgress(input) {
  const done = input && typeof input === "object" && !Array.isArray(input) ? input : {};
  if (done[AQUATIC_MIGRATION] === true) return done;
  const from = foundKey("x-easter-egg", LEGACY_LEVIATHAN_PIN);
  const to = foundKey("x-easter-egg", AQUATIC_PIN);
  const copy = done[from] === true && done[to] !== true ? { [to]: true } : {};
  return { ...done, ...copy, [AQUATIC_MIGRATION]: true };
}
