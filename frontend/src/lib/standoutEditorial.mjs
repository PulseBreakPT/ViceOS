/** On-page Standout context from the current licensed display feed; no export. */
export function standoutEditorial(entry, all, original=null, spoilers=false) {
  const valid=e=>e?.category==="vehicles"&&e.source?.name==="GTA Town"&&typeof e.slug==="string"&&/^[a-z0-9][a-z0-9-]{0,179}$/.test(e.slug)&&e.source.url===`https://gtatown.com/garage/vehicles/${e.slug}`&&!e.masked&&(!e.spoiler||spoilers);
  if(!valid(entry))return original;
  const norm=s=>String(s??"").normalize("NFKD").toLowerCase().replace(/[\p{M}]/gu,"").replace(/[^\p{L}\p{N}]/gu,"");
  const rows=[...new Map((all||[]).filter(valid).map(e=>[e.slug,e])).values()];
  const bases=new Map();
  for(const e of rows.filter(e=>e.facets?.kind==="Base model")){
    const key=norm(e.name); if(!key)continue;
    if(!bases.has(key))bases.set(key,[]);
    bases.get(key).push(e);
  }
  function baseFor(e){
    if(e.facets?.kind!=="Standout"||typeof e.summary!=="string")return null;
    const match=e.summary.match(/^One-off (.+?) from the (.+?) standout set, custom finish and parts\.$/i);
    if(!match||match[2]!==e.facets?.class)return null;
    const found=bases.get(norm(match[1]))||[];
    return found.length===1&&found[0].slug!==e.slug?found[0]:null;
  }
  const sections=[...(original?.sections||[])];
  const knownRefs=new Set(sections.flatMap(s=>(s.blocks||[]).flatMap(b=>(Array.isArray(b.items)?b.items:[]).filter(i=>Array.isArray(i?.ref)).map(i=>i.ref.join("/")))));
  const source=e=>({name:"GTA Town",url:e.source.url,locus:e.name,status:"reported"});
  const sectionExists=title=>sections.some(s=>norm(s.title)===norm(title));
  const sources=[...(original?.sources||[])];
  const credit=e=>{if(!sources.some(s=>s.url===e.source.url))sources.push({...e.source});};
  let changed=false,comparison=false;
  const base=baseFor(entry);
  if(base){
    const title="Original model and custom build";
    if(!sectionExists(title)&&!knownRefs.has("vehicles/"+base.slug)){
      sections.push({title,spoiler:Boolean(entry.spoiler||base.spoiler),blocks:[
        {t:"p",text:`This named custom build belongs to the ${entry.facets.class} Standout collection. GTA Town identifies the original model below; registering the ordinary vehicle should not be confused with identifying this separately named build.`,claim_source:source(entry)},
        {t:"list",items:[{title:base.name,text:`Original model · ${base.facets.class||"Vehicle"}`,ref:["vehicles",base.slug],claim_source:source(base)}]}
      ]});credit(base);changed=true;
    }
    const compareTitle="Changes from the original model";
    if(!sectionExists(compareTitle)){
      const labels={speed:"speed",acceleration:"acceleration",handling:"handling",offroad:"off-road capability",strength:"strength"};
      const finite=v=>typeof v==="number"&&Number.isFinite(v)&&v>=0&&v<=10;
      const changes=[];
      for(const [k,label] of Object.entries(labels)){
        const a=base.stats?.[k], b=entry.stats?.[k];
        if(!finite(a)||!finite(b)||a===b)continue;
        changes.push(`${label} ${b>a?"rises":"falls"} from ${a} to ${b}`);
      }
      if(changes.length){
        sections.push({title:compareTitle,spoiler:Boolean(entry.spoiler||base.spoiler),blocks:[
          {t:"p",text:`Compared with ${base.name}, the published in-game bars differ as follows: ${changes.join("; ")}. These are catalogue ratings on a ten-point scale, not measured speed or proof of a particular mechanical modification.`,claim_source:source(entry)},
          {t:"p",text:"The comparison uses the original model's separately published ratings.",claim_source:source(base)}
        ]});credit(base);changed=true;comparison=true;
      }
    }
  }else if(entry.facets?.kind==="Base model"){
    const variants=rows.filter(e=>baseFor(e)?.slug===entry.slug&&!knownRefs.has("vehicles/"+e.slug)).sort((a,b)=>a.name.localeCompare(b.name));
    const title="Documented Standout builds";
    if(variants.length&&!sectionExists(title)){
      sections.push({title,spoiler:Boolean(entry.spoiler||variants.some(e=>e.spoiler)),blocks:[
        {t:"p",text:`These ${variants.length} separately named builds explicitly identify this vehicle as their original model in the source catalogue. Collection membership is listed per build; the list does not assert a shared spawn or acquisition method.`,claim_source:source(entry)},
        {t:"list",items:variants.map(e=>({title:e.name,text:`${e.facets.class} collection`,ref:["vehicles",e.slug],claim_source:source(e)}))}
      ]});variants.forEach(credit);changed=true;
    }
  }
  if(!changed)return original;
  credit(entry);
  return {...(original||{}),key:entry.category,slug:entry.slug,name:entry.name,summary:original?.summary??null,status:original?.status||"community",source:original?.source||entry.source,metrics:original?.metrics||[],sections,sources,standoutEditorial:true,standoutComparison:comparison};
}
