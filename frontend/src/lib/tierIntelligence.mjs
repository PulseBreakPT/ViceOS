// ViceOS Tier Intelligence v2. Scores are editorial indices of recorded 0–10 bars,
// not measured DPS, real-world performance, or hidden gameplay mechanics.
export const MODEL_VERSION = "tier-intelligence-v2";
export const PROFILES = {
  vehicles: {
    overall: {speed:25,acceleration:25,handling:25,offroad:10,strength:15},
    road: {speed:35,acceleration:30,handling:35},
    terrain: {offroad:45,handling:25,strength:20,acceleration:10},
    durability: {strength:65,handling:35}
  },
  weapons: {
    overall: {damage:35,fire_rate:20,accuracy:25,range:20},
    close: {damage:45,fire_rate:35,accuracy:20},
    precision: {accuracy:45,range:35,damage:20},
    sustained: {fire_rate:50,damage:30,range:20}
  }
};
export const METRICS = {
  vehicles: ["speed","acceleration","handling","offroad","strength"],
  weapons: ["damage","fire_rate","accuracy","range"]
};
export const ROLE_OPTIONS = {
  vehicles: [["road","Road performance"],["terrain","Off-road capability"],["durability","Durability & control"]],
  weapons: [["close","Close-range profile"],["precision","Precision profile"],["sustained","Sustained-fire profile"]]
};
export const TIER_RULES = [["S",10,700],["A",30,600],["B",60,500],["C",85,350],["D",100,0]];
export const validMode = (category,mode) => !!PROFILES[category] && (Object.hasOwn(PROFILES[category],mode)||METRICS[category].includes(mode));
const rounded = (n,d=1) => Math.floor((2*n+d)/(2*d));
const validStat = x => typeof x==="number" && Number.isFinite(x) && x>=0 && x<=10;
const cmp=(a,b)=>a===b?0:a<b?-1:1;
const weightMap=(cat,by)=>PROFILES[cat][by] || {[by]:100};
export function scoreEntry(entry, category, by="overall"){
  if (!validMode(category,by)) return null;
  const weights=weightMap(category,by);
  const keys=Object.keys(weights);
  const known=keys.filter(k=>validStat(entry.stats?.[k]));
  const coverage=known.reduce((sum,k)=>sum+weights[k],0);
  const minimum=by==="overall"?3:keys.length===1?1:2;
  if (known.length<minimum || coverage<60) return null;
  const values=known.map(k=>[k,Math.floor(entry.stats[k]*100+0.5)]);
  const sum=values.reduce((s,[k,v])=>s+weights[k]*v,0);
  const low=Math.min(...values.map(([,v])=>v));
  // 85% weighted performance + 15% weakest documented attribute.
  // Missing coverage costs up to 0.6 points; missing bars are never imputed.
  const cents=Math.max(0,rounded(85*sum+15*low*coverage-60*(100-coverage)*coverage,100*coverage));
  const order=[...values].sort((a,b)=>b[1]-a[1]||cmp(a[0],b[0]));
  return {score:cents/100,cents,coverage,known:known.length,expected:keys.length,
    missing:keys.filter(k=>!known.includes(k)),strongest:order[0][0],weakest:order[order.length-1][0]};
}
export function rankEquipment(rows,category,by="overall",group=null,groupKey=category==="vehicles"?"type":"class"){
  if (!validMode(category,by)) return null;
  const eligible=rows.filter(e=>e.category===category&&!e.spoiler);
  const pool=eligible.flatMap(e=>{
    const scored=scoreEntry(e,category,by);
    return scored?[{slug:e.slug,category,name:e.name,subtitle:e.subtitle,facets:e.facets||{},source:e.source,...scored}]:[];
  }).sort((a,b)=>b.cents-a.cents||cmp(a.name,b.name)||cmp(a.slug,b.slug));
  const n=pool.length;
  const tiers=TIER_RULES.map(([tier])=>({tier,items:[]}));
  // Competition ranks share positions across exact ties, even across a tier boundary.
  // Class rank is informational; class filtering never changes the overall grade.
  const peers=new Map();
  for(const item of pool){
    const cls=item.facets.class||item.facets.type||"";
    if(!cls)continue;
    if(!peers.has(cls))peers.set(cls,[]);
    peers.get(cls).push(item);
  }
  for(const list of peers.values()){
    let pos=0,prev;
    list.forEach((item,i)=>{if(item.cents!==prev)pos=i+1;prev=item.cents;item.classRank=pos;item.classTotal=list.length;});
  }
  const visible=e=>!group||e.facets?.[groupKey]===group;
  let i=0;
  while(i<n){
    let j=i+1;
    while(j<n&&pool[j].cents===pool[i].cents)j++;
    // Midrank percentile prevents splitting ties. In tiny pools use score floors only.
    const k=TIER_RULES.findIndex(([,pct,floor])=>pool[i].cents>=floor&&(n<5||100*(i+j)<=2*n*pct));
    for(let p=i;p<j;p++){
      const {cents,...item}=pool[p];
      if(visible(item)) tiers[k].items.push({...item,rank:i+1,globalTotal:n});
    }
    i=j;
  }
  const total=tiers.reduce((s,t)=>s+t.items.length,0);
  return {model:MODEL_VERSION,total,globalTotal:n,unranked:eligible.filter(visible).length-total,tiers};
}
