/** On-page variant context from licensed live game data only. */
export function weaponVariantEditorial(entry, all, original=null, spoilers=false) {
  const valid=e=>e?.category==="weapons"&&e.source?.name==="GTA Town"&&typeof e.slug==="string"&&/^[a-z0-9][a-z0-9-]{0,179}$/.test(e.slug)&&e.source.url===`https://gtatown.com/garage/weapons/${e.slug}`;
  const visible=e=>valid(e)&&!e.masked&&(!e.spoiler||spoilers);
  if(!visible(entry))return original;
  const norm=s=>String(s??"").normalize("NFKD").toLowerCase().replace(/[\p{M}]/gu,"").replace(/[^\p{L}\p{N}]/gu,"");
  const rows=[...new Map((all||[]).filter(valid).map(e=>[e.slug,e])).values()];
  const isVariant=e=>/^(?:Unique |Ultimate Edition variant )/i.test(e.summary||"");
  const standard=rows.filter(e=>!isVariant(e));
  function baseFor(e){
    if(!isVariant(e))return null;
    const match=e.summary?.match(/^Unique (.+?) variant: fixed look and stats, no mods, shared by Jason and Lucia\.$/i)||e.summary?.match(/^Ultimate Edition variant of the (.+?)\. Cannot be modified\.$/i);
    if(!match||!e.facets?.class)return null;
    const found=standard.filter(b=>b.slug!==e.slug&&b.facets?.class===e.facets.class&&norm(b.name)===norm(match[1]));
    return found.length===1&&visible(found[0])?found[0]:null;
  }
  const sections=[...(original?.sections||[])];
  const knownRefs=new Set(sections.flatMap(s=>(s.blocks||[]).flatMap(b=>(Array.isArray(b.items)?b.items:[]).filter(i=>Array.isArray(i?.ref)).map(i=>i.ref.join("/")))));
  const sectionExists=title=>sections.some(s=>norm(s.title)===norm(title));
  const source=e=>({name:"GTA Town",url:e.source.url,locus:e.name,status:"reported"});
  const sources=[...(original?.sources||[])];
  const credit=e=>{if(!sources.some(s=>s.url===e.source.url))sources.push({...e.source});};
  let changed=false,comparison=false;
  const base=baseFor(entry);
  if(base){
    const unique=/^Unique /i.test(entry.summary);
    if(!sectionExists("The standard weapon and this edition")&&!knownRefs.has("weapons/"+base.slug)){
      const explanation=unique
        ?`${entry.name} is a separately named version of ${base.name}. The game catalogue describes it as a fixed appearance and rating configuration that cannot be customized, available to both protagonists. It should be tracked separately from the standard entry.`
        :`${entry.name} is identified as an Ultimate Edition version of ${base.name}. The source describes it as non-customizable; the edition-specific unlock and the standard weapon are separate catalogue entries.`;
      sections.push({title:"The standard weapon and this edition",spoiler:Boolean(entry.spoiler||base.spoiler),blocks:[
        {t:"p",text:explanation,claim_source:source(entry)},
        {t:"list",items:[{title:base.name,text:`Standard model · ${base.facets.class}`,ref:["weapons",base.slug],claim_source:source(base)}]}
      ]});credit(base);changed=true;
    }
    const compareTitle="Differences in the game catalogue";
    if(!sectionExists(compareTitle)){
      const labels={damage:"damage rating",fire_rate:"fire-rate rating",accuracy:"accuracy rating",range:"range rating"};
      const finite=v=>typeof v==="number"&&Number.isFinite(v)&&v>=0&&v<=10;
      const changes=[];
      for(const [k,label] of Object.entries(labels)){
        const a=base.stats?.[k], b=entry.stats?.[k];
        if(!finite(a)||!finite(b)||a===b)continue;
        changes.push(`${label} is ${b} rather than ${a}`);
      }
      const capacity=e=>{
        const value=(e.fields||[]).find(x=>x[0]==="Clip size")?.[1];
        return typeof value==="string"&&/^[1-9][0-9]{0,3}$/.test(value)?Number(value):null;
      };
      const a=capacity(base),b=capacity(entry);
      if(a!==null&&b!==null&&a!==b)changes.push(`listed in-game capacity is ${b} rather than ${a}`);
      const p=base.price,q=entry.price;
      if(Number.isFinite(p)&&Number.isFinite(q)&&p>0&&q>0&&p!==q)changes.push(`listed in-game price is $${q.toLocaleString("en-US")} rather than $${p.toLocaleString("en-US")}`);
      if(changes.length){
        sections.push({title:compareTitle,spoiler:Boolean(entry.spoiler||base.spoiler),blocks:[
          {t:"p",text:`Compared with ${base.name}, this version has these documented differences: ${changes.join("; ")}. These are fictional game-catalogue values, not real-world weapon specifications or measured performance. Unknown fields are left out.`,claim_source:source(entry)},
          {t:"p",text:"The comparison uses the separate standard-model entry as its reference.",claim_source:source(base)}
        ]});credit(base);changed=true;comparison=true;
      }
    }
  }else if(!isVariant(entry)){
    const variants=rows.filter(e=>visible(e)&&baseFor(e)?.slug===entry.slug&&!knownRefs.has("weapons/"+e.slug)).sort((a,b)=>a.name.localeCompare(b.name));
    if(variants.length&&!sectionExists("Named editions in the catalogue")){
      sections.push({title:"Named editions in the catalogue",spoiler:Boolean(entry.spoiler||variants.some(e=>e.spoiler)),blocks:[
        {t:"p",text:`The source explicitly connects ${variants.length} named versions to ${entry.name}. Each has its own catalogue entry and may have a separate unlock. A version with fixed modifications is not a new customizable standard model.`,claim_source:source(entry)},
        {t:"list",items:variants.map(e=>({title:e.name,text:/^Ultimate Edition variant/i.test(e.summary)?"Ultimate Edition version":"Fixed named version",ref:["weapons",e.slug],claim_source:source(e)}))}
      ]});variants.forEach(credit);changed=true;
    }
  }
  if(!changed)return original;
  credit(entry);
  return {...(original||{}),key:entry.category,slug:entry.slug,name:entry.name,summary:original?.summary??null,status:original?.status||"community",source:original?.source||entry.source,metrics:original?.metrics||[],sections,sources,liveEditorial:true,weaponVariantEditorial:true,weaponVariantComparison:comparison};
}
