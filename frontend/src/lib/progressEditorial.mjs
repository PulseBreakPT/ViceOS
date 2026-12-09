/** On-page editorial navigation from licensed, current GTA Town progress feeds. */
export function progressEditorial(entry, all, cross, original=null, spoilers=false) {
  // Derive contextual reading sections from current, validated display-only rows.
  // Never write a copy of the upstream feed, or infer unlocks from list order.
  const paths={missions:"track/missions",trophies:"track/trophies",challenges:"challenges"};
  const sourceFor=e=>Boolean(e&&Object.hasOwn(paths,e.category)&&e.source?.name==="GTA Town"&&typeof e.slug==="string"&&/^[a-z0-9][a-z0-9-]{0,179}$/.test(e.slug)&&e.source.url===`https://gtatown.com/${paths[e.category]}/${e.slug}`);
  const readable=e=>sourceFor(e)&&!e.masked&&(!e.spoiler||spoilers);
  if(!readable(entry))return original;
  const norm=s=>String(s??"").normalize("NFKD").toLowerCase().replace(/[\p{M}]/gu,"").replace(/[^\p{L}\p{N}]+/gu," ").trim();
  const id=e=>`${e.category}/${e.slug}`;
  const sections=[...(original?.sections||[])];
  const knownRefs=new Set(sections.flatMap(s=>(s.blocks||[]).flatMap(b=>(b.items||[]).filter(i=>Array.isArray(i.ref)).map(i=>i.ref.join("/")))));
  const existingText=norm([original?.summary,JSON.stringify(sections)].join(" "));
  const seen=new Set([id(entry),...knownRefs]);
  const allPeers=[...new Map((all||[]).filter(readable).filter(e=>e.category===entry.category&&e.slug!==entry.slug).map(e=>[id(e),e])).values()];
  const crossPeers=[...new Map((cross||[]).filter(readable).filter(e=>e.category!==entry.category).map(e=>[id(e),e])).values()];
  const claim=e=>({name:"GTA Town",url:e.source.url,locus:e.name,status:"reported"});
  const f=(e,k)=>(e.fields||[]).find(x=>x[0]===k)?.[1];
  const titleExists=title=>sections.some(s=>norm(s.title)===norm(title));
  let links=0;
  function addLinks(title,intro,peers){
    if(titleExists(title))return;
    const items=[];
    for(const {e,text} of peers){
      if(!readable(e)||seen.has(id(e)))continue;
      seen.add(id(e));
      items.push({title:e.name,text,ref:[e.category,e.slug],claim_source:claim(e)});
    }
    if(!items.length)return;
    sections.push({title,blocks:[{t:"p",text:intro,claim_source:claim(entry)},{t:"list",items}],spoiler:Boolean(entry.spoiler||items.some(i=>[...allPeers,...crossPeers].some(e=>id(e)===i.ref.join("/")&&e.spoiler)))});
    links+=items.length;
  }
  const facets=entry.facets||{};
  if(entry.category==="missions"){
    const kind=facets.type,chapter=facets.chapter;
    if(kind==="Story mission"&&Number.isInteger(entry.order)&&entry.order>0&&entry.order<999){
      const neighbors=[];
      for(const delta of [-1,1]){
        const matches=allPeers.filter(e=>e.facets?.type==="Story mission"&&e.order===entry.order+delta);
        if(matches.length===1)neighbors.push({e:matches[0],text:delta===-1?"Previous numbered story mission in the catalogue.":"Next numbered story mission in the catalogue."});
      }
      addLinks("Place in the story","The numbered story catalogue puts this mission between the following entries when they are visible. This is the published order, not a guarantee of an unlock condition.",neighbors);
    }
    if(kind==="Side mission"){
      const giver=f(entry,"Given by");
      if(giver&&norm(giver)!=="unknown"){
        const same=allPeers.filter(e=>e.facets?.type===kind&&norm(f(e,"Given by"))===norm(giver)).sort((a,b)=>a.name.localeCompare(b.name)).slice(0,5);
        addLinks("Connected side assignments",`The catalogue associates the following other assignments with ${giver}. They are related by their listed contact; their exact prerequisites may differ.`,same.map(e=>({e,text:e.facets?.chapter||"Side mission"})));
      }
    }
    if(chapter&&chapter!=="Any chapter"){
      const same=allPeers.filter(e=>e.facets?.chapter===chapter);
      const priority=e=>Number(e.facets?.type===kind)*2+Number(e.facets?.protagonist===facets.protagonist);
      same.sort((a,b)=>priority(b)-priority(a)||((a.order||999)-(b.order||999))||a.name.localeCompare(b.name));
      addLinks("Other assignments in this chapter",`These additional entries are listed in ${chapter}. Side jobs and story tasks are kept distinct from numbered story missions.`,same.filter(e=>!seen.has(id(e))).slice(0,4).map(e=>({e,text:[e.facets?.type,e.facets?.protagonist!=="Unknown"?e.facets?.protagonist:null].filter(Boolean).join(" · ")})));
    }
    const trophies=crossPeers.filter(e=>e.category==="trophies"&&norm(e.summary)===norm(`Complete ${entry.name}`));
    addLinks("Associated achievement","The trophy catalogue names this mission explicitly as a completion requirement.",trophies.map(e=>({e,text:e.summary})));
  }
  // Match whole named objectives, not loose name fragments or guessed mechanics.
  if(entry.category==="trophies"){
    const named=crossPeers.filter(e=>e.category==="missions"&&norm(entry.summary)===norm(`Complete ${e.name}`));
    if(named.length===1)addLinks("Mission requirement","The achievement description explicitly identifies this mission as its objective.",named.map(e=>({e,text:[e.facets?.chapter,e.facets?.type].filter(Boolean).join(" · ")})));
  }
  // Group by exact in-game category and shared specific objective vocabulary.
  // This is a navigation aid, not a claim that one action satisfies both goals.
  if(entry.category==="challenges"||entry.category==="trophies"){
    const stop=new Set("with from this that into have your while complete completing during within without across between times time total game player one two three four five all more least than using must will each before after over under when and the for are you them they any per".split(" "));
    const words=s=>new Set(norm(s).split(" ").filter(w=>w.length>=4&&!stop.has(w)&&!/^\d+$/.test(w)));
    const own=words(entry.summary);
    const matches=allPeers.filter(e=>entry.category!=="challenges"||e.facets?.category===facets.category).map(e=>({e,shared:[...words(e.summary)].filter(w=>own.has(w)).sort()})).filter(x=>x.shared.length>=2);
    matches.sort((a,b)=>b.shared.length-a.shared.length||a.e.name.localeCompare(b.e.name));
    addLinks("Related gameplay objectives","These separately tracked objectives share specific terms in their published requirements. Check each description individually; progress is not assumed to be shared.",matches.slice(0,4).map(({e,shared})=>({e,text:`Shared objective terms: ${shared.slice(0,5).join(", ")}.`})));
    if(entry.category==="challenges"&&facets.category&&facets.difficulty==="Quick win"){
      const quick=allPeers.filter(e=>e.facets?.category===facets.category&&e.facets?.difficulty==="Quick win"&&!seen.has(id(e))).sort((a,b)=>a.name.localeCompare(b.name));
      addLinks("Other quick wins in this category",`These ${facets.category.toLowerCase()} challenges are also marked as quick wins by GTA Town. Their individual requirements still apply.`,quick.slice(0,4).map(e=>({e,text:"Marked quick win in the source catalogue."})));
    }
  }
  if(!links)return original;
  const sources=[...(original?.sources||[])];
  if(!sources.some(s=>s.url===entry.source.url))sources.push({...entry.source});
  return {...(original||{key:entry.category,slug:entry.slug,name:entry.name,summary:null,status:"community",source:entry.source,metrics:[]}),sections,sources,progressEditorial:true,progressEditorialLinks:links};
}
