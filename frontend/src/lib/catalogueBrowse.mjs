import { routeSearchTerms, searchRelevance } from "./siteIntelligence.mjs";

export const GUIDE_TOPICS = [
  ["start", "Getting started & settings"], ["platform", "Platforms & troubleshooting"],
  ["play", "Gameplay & equipment"], ["world", "Explore Leonida"],
  ["money", "Money, editions & benefits"], ["activities", "Races & activities"],
  ["completion", "100% completion"], ["collectibles", "Collectibles & card sets"],
  ["other", "Other guides"],
];
const routeTopics = new Map([
  ["start", ["/answers","/guides/beginners-guide","/guides/field-manual","/guides/controls","/guides/best-settings","/guides/saving","/guides/hud"]],
  ["platform", ["/guides/console-setup","/guides/pc-version","/guides/glitches","/guides/ps5-gameplay-captures","/guides/ps5-remote-play","/guides/ps5-cloud-save-check","/guides/ps5-download-licence-fixes","/guides/patch-symptom-checks"]],
  ["play", ["/cheats","/online","/guides/gear","/guides/phone-apps","/guides/wanted-level","/guides/health","/guides/combat","/guides/stealth","/guides/ammunition","/guides/armor","/guides/focus"]],
  ["world", ["/guides/fuel-and-charging","/guides/public-buses","/guides/fast-travel","/guides/aircraft","/guides/enterable-buildings","/guides/waink-field-routes","/guides/wildlife-fieldwork"]],
  ["money", ["/money","/editions","/guides/money-and-buckme"]],
  ["activities", ["/guides/fitness-and-gyms","/guides/arcade-games","/guides/nightclubs","/guides/race-medal-workshop","/guides/race-meet-playbook"]],
  ["collectibles", ["/guides/tree-effigies"]],
].flatMap(([topic, paths]) => paths.map(path => [path, topic])));

function entityTopic(entry) {
  switch (entry.facets?.type) {
    case "100% completion": return "completion";
    case "Collectibles":
    case "Collectible card sets": return "collectibles";
    case "Equipment": return "play";
    default:
      if (["editions-compared","gta-plus-benefits","bank-vault-jobs"].includes(entry.slug)) return "money";
      return entry.slug === "using-the-map" ? "world" : "other";
  }
}

export function guideIndex({ entries = [], routes = [], spoilers = false, query = "", sort = "default" }) {
  // A routed article and a catalogue record can share an actual URL. Prefer
  // the existing catalogue card on that URL so its saved-item control survives.
  const byPath = new Map();
  for (const route of routes) {
    if (route.parent !== "/guides" || !route.path || route.path === "/guides" || (route.spoiler && !spoilers)) continue;
    byPath.set(route.path, { path:route.path, name:route.title, summary:route.blurb, topic:routeTopics.get(route.path) || "other", route });
  }
  for (const entry of entries) {
    if (entry.category !== "guides" || !entry.slug || (!spoilers && (entry.spoiler || entry.masked))) continue;
    const path = "/guides/" + encodeURIComponent(entry.slug);
    byPath.set(path, { path, name:entry.name, summary:entry.summary, topic:byPath.get(path)?.topic || entityTopic(entry), entry });
  }
  const input = query.trim();
  const matches = [...byPath.values()].map(item => ({...item, score: input ? searchRelevance(input, item.name, routeSearchTerms(item.route || {path:item.path, blurb:item.summary})) : 0})).filter(item => item.score >= 0);
  const alphabetic = sort === "name" ? 1 : sort === "-name" ? -1 : 0;
  if (alphabetic) matches.sort((a,b) => alphabetic * a.name.localeCompare(b.name) || a.path.localeCompare(b.path));
  else if (input) matches.sort((a,b) => a.score-b.score);
  return GUIDE_TOPICS.map(([key,label]) => ({key,label,items:matches.filter(i => i.topic === key)})).filter(group => group.items.length);
}

// Use an existing verified facet rather than guessing categories from titles.
const PRIMARY = new Map([
  ["landmarks", "type"], ["businesses", "type"], ["animals", "type"],
  ["characters", "role"], ["shops", "type"], ["clothing", "type"],
  ["vehicles", "type"], ["weapons", "class"], ["missions", "type"],
  ["secrets", "collection"], ["outfits", "source"],
]);
export const primaryCatalogueFacet = (category, locked = []) => {
  const facet = PRIMARY.get(category);
  return facet && !locked.includes(facet) ? facet : null;
};
