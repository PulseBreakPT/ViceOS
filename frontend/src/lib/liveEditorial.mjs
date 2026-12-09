/** On-demand source-labelled editorial context; no copied feed or persistent dataset. */
export function makeLiveEditorial(entry, all, original = null) {
  // Licensed runtime display only. Never persist or export these records.
  const sourceFor = e => ["vehicles","weapons"].includes(e?.category) &&
    e?.source?.name === "GTA Town" && typeof e.slug === "string" &&
    /^[a-z0-9][a-z0-9-]{0,179}$/.test(e.slug) &&
    e.source.url === `https://gtatown.com/garage/${e.category}/${e.slug}`;
  if (!sourceFor(entry) || entry.masked) return original;
  const norm = v => String(v ?? "").normalize("NFKD").toLowerCase().replace(/[\p{M}]/gu,"").replace(/[^\p{L}\p{N}]+/gu," ").trim();
  const sections = [...(original?.sections || [])];
  const knownText = norm([original?.summary || entry.summary || "", JSON.stringify(sections)].join(" "));
  const known = v => norm(v).length > 2 && knownText.includes(norm(v));
  const consumed = new Set();
  const fields = new Map((entry.fields || []).filter(pair => Array.isArray(pair) && pair.length === 2));
  const valid = s => typeof s === "string" && s.trim().length > 0 && !/^(?:unknown|n\/a|none|tbc|not known|unconfirmed|[-—]+)$/i.test(s.trim());
  const field = name => valid(fields.get(name)) ? fields.get(name).trim() : null;
  let added = 0;
  function add(title, paragraphs, usedFields = []) {
    const texts = [...new Set(paragraphs.filter(valid).map(x=>x.trim()))].filter(x=>!known(x));
    if (!texts.length || sections.some(s=>norm(s.title)===norm(title))) return;
    sections.push({title,spoiler:Boolean(entry.spoiler),blocks:texts.map(text=>({t:"p",text}))});
    usedFields.forEach(x=>consumed.add(x));
    added++;
  }
  if (original?.summary && valid(entry.summary) && !known(entry.summary)) add("Catalogue context",[entry.summary]);
  const vehicle = entry.category === "vehicles";
  const real = field("Real-life counterpart");
  if (real && !known(real)) add("Design inspiration",[`GTA Town identifies ${real} as the real-world reference for this in-game ${vehicle?"vehicle":"weapon"}. This is a reported design comparison, not an official licensing claim.`],["Real-life counterpart"]);
  if (!vehicle) {
    const unlock=field("How to unlock"), attachments=field("Attachments");
    if (unlock&&!known(unlock)) add("How to obtain it",[unlock],["How to unlock"]);
    if (attachments&&!known(attachments)) add("Available customization",[`The catalogue lists these attachments: ${attachments.replaceAll(" ·",",")}. Individual attachment prices or availability conditions are not assumed.`],["Attachments"]);
  }
  const price=field("Price");
  if (Number.isFinite(entry.price)&&entry.price>0&&price&&!known(price)) add("Acquisition reference",[`The catalogue lists an in-game price of ${price}. That figure alone does not establish a dealer, spawn location or unlock requirement.`],["Price"]);
  const cls=entry.facets?.class, kind=entry.facets?.kind;
  if (cls&&cls!=="Other"&&(!vehicle||["Base model","Standout"].includes(kind))&&!sections.some(s=>/where it ranks|relative performance in its class/i.test(s.title))) {
    const peers=new Map();
    for(const o of all||[]) {
      if(o.category!==entry.category||o.slug===entry.slug||o.spoiler||o.masked||!sourceFor(o)||o.facets?.class!==cls||(vehicle&&o.facets?.kind!==kind))continue;
      peers.set(o.slug,o);
    }
    const labels=vehicle?{speed:"speed",acceleration:"acceleration",handling:"handling",offroad:"off-road capability",strength:"strength"}:{damage:"damage",fire_rate:"fire rate",accuracy:"accuracy",range:"range"};
    const finite=v=>typeof v==="number"&&Number.isFinite(v)&&v>=0&&v<=10;
    const ranks=[];
    for(const [stat,label] of Object.entries(labels)){
      const v=entry.stats?.[stat];if(!finite(v))continue;
      const values=[...peers.values()].map(e=>e.stats?.[stat]).filter(finite);
      if(values.length<2)continue;
      const lower=values.filter(x=>x<v).length,higher=values.filter(x=>x>v).length,ties=values.length-lower-higher;
      if(!lower&&!higher)continue;
      ranks.push({label,lower,higher,ties,total:values.length,score:(lower-higher)/values.length});
    }
    ranks.sort((a,b)=>b.score-a.score||a.label.localeCompare(b.label));
    if(ranks.length){
      const describe=r=>`${r.label}: ${r.lower} lower, ${r.higher} higher${r.ties?` and ${r.ties} tied`:""} among ${r.total} other comparable entries with a known rating.`;
      const first=ranks[0],last=ranks[ranks.length-1];
      const group=vehicle?`${cls} (${kind.toLowerCase()} entries)`:cls;
      const paragraphs=[`Within ${group}, its best relative result among the available rating comparisons is ${describe(first)}`];
      if(last!==first&&last.score<first.score)paragraphs.push(`Its weakest relative result is ${describe(last)}`);
      paragraphs.push("These comparisons use the catalogue's in-game ratings, excluding spoiler-marked peers and missing values. They are not measurements of actual speed or combat performance.");
      add("Relative performance in its class",paragraphs);
    }
  }
  if(!added)return original;
  const sources=[...(original?.sources||[])];
  if(!sources.some(s=>s.url===entry.source.url))sources.push({...entry.source});
  return {...(original||{key:entry.category,slug:entry.slug,name:entry.name,summary:null,status:"community",source:entry.source,metrics:[]}),sections,sources,liveEditorial:true,liveEditorialFields:[...consumed]};
}
