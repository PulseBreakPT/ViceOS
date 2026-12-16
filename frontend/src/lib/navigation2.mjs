// Navigation v2 is a presentation layer. The canonical route registry and URLs
// remain unchanged. Every registered route is assigned once, including future routes.
import { resolveRoute } from "./siteIntelligence.mjs";
const group=(id,label,hub,sections,topics)=>({id,label,hub,sections,topics});
const topic=(id,label,paths,match)=>({id,label,paths,match});
const starts=(...prefixes)=>r=>prefixes.some(p=>r.path===p||r.path.startsWith(p+"/"));
export const NAV_GROUPS=[
  group("map","World","/explore",["map"],[
    topic("maps","Maps",["/map","/3d"]),
    topic("places","Places",["/locations","/locations/region","/locations/landmarks","/locations/counties","/locations/businesses","/shops"],starts("/locations","/shops")),
    topic("discover","Discover",["/secrets","/secrets/easter-eggs","/wildlife","/activities"],starts("/secrets","/wildlife","/activities"))
  ]),
  group("garage","Database","/garage",["garage","style"],[
    topic("vehicles","Vehicles",["/garage/vehicles","/garage/free-cars","/garage/compare","/garage/tier-lists","/garage/best-car-for","/garage/collections","/garage/builds","/garage/swap-budget"],starts("/garage/vehicles")),
    topic("weapons","Weapons",["/garage/weapons","/garage/compare/weapons"],starts("/garage/weapons")),
    topic("characters","Characters & factions",["/more/characters","/gangs","/organizations","/factions"],starts("/more/characters","/gangs","/organizations","/factions")),
    topic("clothing","Clothing & style",["/style","/style/outfits","/style/clothes","/style/accessories","/appearance/hairstyles","/appearance/tattoos","/appearance/makeup","/style/wardrobe","/style/create","/style/challenges","/style/creators"],starts("/style","/appearance")),
    topic("brands","Brands & stores",["/brands","/style/brands","/style/stores"],starts("/brands"))
  ]),
  group("story","Story","/story",["story"],[
    topic("missions","Missions & encounters",["/walkthrough","/track/missions","/track/side-missions","/track/random-encounters"],starts("/track/missions","/track/side-missions")),
    topic("chapters","Chapters & endings",["/story/chapters","/story/relationships","/story/endings","/story/epilogues"],starts("/story"))
  ]),
  group("economy","Economy","/money",[],[
    topic("money","Money & property",["/guides/money-and-buckme","/properties"],starts("/money","/properties")),
    topic("heists","Robberies & heists",["/robberies","/robberies/heists"],starts("/robberies"))
  ]),
  group("guides","Guides","/guides",["guides"],[
    topic("gameplay","Gameplay",["/cheats","/guides/beginners-guide","/guides/controls","/guides/combat","/guides/stealth","/guides/wanted-level","/guides/focus","/guides/health","/guides/ammunition","/guides/armor","/guides/gear","/guides/phone-apps","/guides/hud"]),
    topic("world","Exploring & activities",["/guides/field-manual","/guides/waink-field-routes","/guides/wildlife-fieldwork","/guides/race-medal-workshop","/guides/race-meet-playbook","/guides/arcade-games","/guides/tree-effigies","/guides/fuel-and-charging","/guides/public-buses","/guides/fast-travel","/guides/fitness-and-gyms","/guides/aircraft","/guides/enterable-buildings","/guides/nightclubs"]),
    topic("setup","Platform & help",["/editions","/online","/answers","/guides/console-setup","/guides/best-settings","/guides/saving","/guides/pc-version","/guides/glitches","/guides/patch-symptom-checks","/guides/ps5-gameplay-captures","/guides/ps5-remote-play","/guides/ps5-cloud-save-check","/guides/ps5-download-licence-fixes"],starts("/guides"))
  ]),
  group("progress","Progress","/progress",["progress"],[
    topic("completion","Completion",["/track","/track/trophies","/track/achievements","/track/missable","/track/platinum","/challenges","/progress/compare"],starts("/track","/challenges")),
    topic("collectibles","Collectibles",["/collectibles","/collectibles/collectible-cards","/collectibles/hidden-stashes","/collectibles/tour"],starts("/collectibles"))
  ]),
  group("news","Media","/news",["news"],[
    topic("updates","News & updates",["/news/official","/updates","/patches","/bugs","/fixes","/news/rumours","/reviews","/sales","/records","/news/community","/news/industry"],starts("/news","/updates","/patches")),
    topic("media","Screenshots & videos",["/media","/media/wallpapers","/media/in-game"],starts("/media")),
    topic("music","Music & radio",["/music","/more/radio","/music/songs","/music/artists"],starts("/music","/more/radio"))
  ]),
  group("site","Tools","/tools",["tools","play","creators"],[
    topic("tools","Tools",["/gta6-statistics","/money/calculator","/robberies/planner","/track/planner"],starts("/tools")),
    topic("games","Games",["/play","/play/daily","/play/quiz","/play/trivia","/play/true-or-false","/play/who-knows-whom","/play/photo-place-match","/play/rank-it","/play/where-in-leonida","/play/leaderboards"],starts("/play")),
    topic("creators","Creator kit",["/creators","/creators/data","/creators/map-tools","/creators/guide","/creators/graphics","/creators/motion","/creators/music","/creators/sfx","/creators/footage","/creators/widgets","/creators/overlays","/creators/photo-studio"],starts("/creators")),
  ]),
  group("account","Account & help","/account",["account","site"],[
    topic("account","Your account",["/favorites","/account/stats","/account/history","/account/profile","/account/settings","/account/notifications","/account/collections"],starts("/account","/favorites")),
    topic("help","About & help",["/sitemap","/about","/contact","/corrections","/editorial-policy","/methodology","/community-rules","/licence/data","/credits","/privacy","/terms"])
  ])
];
const exact=new Map();
for(const g of NAV_GROUPS){
  exact.set(g.hub,{group:g.id,topic:null});
  for(const t of g.topics)for(const p of t.paths){
    if(exact.has(p))throw Error("Duplicate navigation assignment: "+p);
    exact.set(p,{group:g.id,topic:t.id});
  }
}
export function navLocation(route){
  if(!route||route.path==="/")return null;
  if(exact.has(route.path))return exact.get(route.path);
  for(const g of NAV_GROUPS)for(const t of g.topics)if(t.match?.(route))return {group:g.id,topic:t.id};
  const g=NAV_GROUPS.find(g=>g.sections.includes(route.section))||NAV_GROUPS.at(-1);
  return {group:g.id,topic:"other"};
}
export function navigationModel(manifest,spoilers=false){
  const groups=NAV_GROUPS.map(g=>({...g,overview:null,topics:[...g.topics.map(t=>({...t,routes:[]})),{id:"other",label:"Other pages",routes:[]}]}));
  const byGroup=new Map(groups.map(g=>[g.id,g]));
  for(const r of manifest?.routes||[]){
    if(r.path==="/"||(!spoilers&&r.spoiler))continue;
    const loc=navLocation(r),g=byGroup.get(loc.group);
    if(!loc.topic)g.overview=r;else (g.topics.find(t=>t.id===loc.topic)||g.topics.at(-1)).routes.push(r);
  }
  for(const g of groups){
    g.topics=g.topics.filter(t=>t.routes.length);
    for(const t of g.topics){
      const order=new Map((t.paths||[]).map((p,i)=>[p,i]));
      t.routes.sort((a,b)=>(order.get(a.path)??999)-(order.get(b.path)??999)||a.title.localeCompare(b.title));
    }
  }
  return groups;
}
// Keep the start of each journey fixed across visits. History has its own area.
export const QUICK_PATHS=["/map","/guides","/garage/vehicles","/garage/weapons","/cheats","/track"];
const HOME_PATHS={
  map:["/map","/locations","/secrets"],
  garage:["/garage/vehicles","/garage/weapons","/garage/compare","/more/characters"],
  story:["/walkthrough","/story/chapters","/track/missions","/track/side-missions"],
  economy:["/properties","/robberies","/robberies/heists","/guides/money-and-buckme"],
  guides:["/cheats","/guides/best-settings","/guides/enterable-buildings"],
  progress:["/track","/collectibles","/track/trophies"],
  news:["/patches","/news/official","/music"],
  account:["/favorites","/account/history","/account/settings"],
  site:["/play","/money/calculator","/creators"],
};
export function homeNavigationLinks(group,manifest,spoilers=false){
  return (HOME_PATHS[group.id]||[]).map(p=>manifest?.byPath?.[p])
    .filter(r=>r&&(spoilers||!r.spoiler)&&r.path!==group.overview?.path);
}

export const MENU_PREVIEW_LIMIT=2;
export function topicPreview(routes,current,expanded=false,limit=MENU_PREVIEW_LIMIT){
  if(expanded||routes.length<=limit)return routes;
  const first=routes.slice(0,limit);
  const selected=routes.find(r=>r.path===current);
  return selected&&!first.includes(selected)?[...first.slice(0,-1),selected]:first;
}

export function recentPages(manifest,history,current,spoilers=false,limit=4){
  const out=[],seen=new Set([current,"/"]);
  for(const item of Array.isArray(history)?history:[]){
    const r=manifest?.byPath?.[item?.path];
    // Dynamic entries may contain hidden titles. Only verified named routes
    // are surfaced in the compact menu; the existing history remains intact.
    if(!r||seen.has(r.path)||(!spoilers&&r.spoiler))continue;
    seen.add(r.path);out.push(r);
    if(out.length>=limit)break;
  }
  return out;
}
export function favoriteShortcuts(manifest,favs,spoilers=false){
  const counts=new Map();
  for(const e of Object.values(favs||{})){
    const r=manifest?.parents?.[e?.category]?.find(r=>!r.preset?.length&&!r.match);
    if(r&&(spoilers||!r.spoiler))counts.set(r.path,(counts.get(r.path)||0)+1);
  }
  return [...counts].sort((a,b)=>b[1]-a[1]||a[0].localeCompare(b[0])).slice(0,3).map(([p])=>manifest.byPath[p]);
}
export function quickLinks(manifest,history,favs,current,spoilers=false){
  const ordered=[...QUICK_PATHS.map(p=>manifest?.byPath?.[p]),...favoriteShortcuts(manifest,favs,spoilers),...recentPages(manifest,history,current,spoilers,3)];
  const seen=new Set([current]);
  return ordered.filter(r=>r&&(spoilers||!r.spoiler)&&!seen.has(r.path)&&seen.add(r.path)).slice(0,6);
}
export function initialNavigation(manifest,path,memory,requested){
  const here=resolveRoute(manifest,path);
  const loc=navLocation(here.route||here.parent);
  if(NAV_GROUPS.some(g=>g.id===requested))return {group:requested,topic:null};
  // Always start at the current category (not a deep topic) so all choices remain discoverable.
  // Home keeps the full root with a separate remembered-category shortcut.
  return loc?{group:loc.group,topic:null}:{group:null,topic:null};
}
export function contextualLinks(route,manifest,spoilers=false,limit=6){
  const loc=navLocation(route),group=navigationModel(manifest,spoilers).find(g=>g.id===loc?.group);
  const topic=group?.topics.find(t=>t.id===loc?.topic);
  const candidates=[route.parent,...(route.related||[]),...(route.children||[]),...(topic?.routes||[]).map(r=>r.path),group?.hub];
  const seen=new Set([route.path,"/"]);
  return candidates.map(p=>manifest?.byPath?.[p]).filter(r=>r&&(spoilers||!r.spoiler)&&!seen.has(r.path)&&seen.add(r.path)).slice(0,limit);
}
export function compactCrumbs(items=[]){
  const cleaned=items.filter(x=>Array.isArray(x)&&x[0]&&x[1]!=="/");
  return cleaned.filter((item,i)=>!item[1]||cleaned.findIndex(x=>x[1]===item[1])===i);
}

export function navigationCrumbs(index,route,parents){
  const loc=navLocation(route);
  const group=NAV_GROUPS.find(g=>g.id===loc?.group);
  if(!group||!index?.byPath[group.hub])return parents;
  const chain=parents.filter(([,path])=>navLocation(index.byPath[path])?.group===group.id&&path!==group.hub);
  return [[group.label,group.hub],...chain];
}
