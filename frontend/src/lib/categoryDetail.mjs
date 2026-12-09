// Category-specific editorial priorities. Never rewrite a source title, change
// evidence, reorder blocks within a section, or drop an unclassified section.
const intro = /^(overview|introduction|description|about|summary|what (it|this) is)\b/i;
const location = /\b(locations?|where to (find|look|go)|map|spawn|habitat|area|distribution|access)\b/i;
const acquisition = /\b(how to (get|obtain|unlock|buy|acquire)|acquisition|unlock|availability|purchase|requirements?|registration|ownership)\b/i;
const history = /\b(history|background|origins?|appearances?|timeline|story role)\b/i;
const design = /\b(design|appearance|inspiration|real.life|real.world|style)\b/i;
const features = /\b(features|functions?|mechanics|abilities|services|facilities|amenities)\b/i;
const people = /\b(members?|characters?|relationships?|connections?|affiliations?|leadership|allies|rivals)\b/i;
const rewards = /\b(rewards?|payout|earnings?|loot|prizes?|completion|progress)\b/i;
const steps = /\b(walkthrough|steps|objectives?|procedure|how to (complete|play|use|enter)|instructions?|method)\b/i;
const tips = /\b(tips|strategy|strategies|recommendations?|warnings?|missable|difficulty|risks?)\b/i;
const tech = /^(technical (reference|specifications|data)|specifications?|hashes|internal identifiers|data fields)$/i;
const trivia = /\b(trivia|curiosities|interesting facts)\b/i;
const sources = /^(sources?|references?|credits|evidence|verification)(\s.*)?$/i;
const performance = /\b(performance|damage|range|accuracy|fire rate|stats|handling)\b/i;
const customization = /\b(customi[sz]ation|attachments?|modifications?|upgrades?|parts and prices|variants?)\b/i;
const cost = /\b(price|prices|cost|fees?|pricing|value)\b/i;
const catalog = /\b(products?|inventory|line.up|catalogue|catalog|models?|stock|collections?|items?)\b/i;
const media = /\b(gallery|images?|screenshots?|artwork|media)\b/i;
const release = /\b(release|date|version|announcement|platform|availability)\b/i;
const changes = /\b(changes?|fixes|improvements?|patch notes|additions|known issues|bugs|workarounds?)\b/i;
const context = /\b(context|impact|analysis|comparison|reception)\b/i;
const character = [/\b(biography|early life|background|history)\b/i, /\b(personality|appearance|traits)\b/i, /\b(story|role|missions?|events?)\b/i, people, /\b(abilities|skills|quotes)\b/i, trivia];
const place = [location, history, design, features, catalog, people, acquisition, tips, trivia];
const commerce = [location, acquisition, cost, catalog, features, design, history, people, tips];
const style = [design, acquisition, location, cost, customization, features, catalog, trivia];
const progress = [/\b(objectives?|requirements?|criteria|description|goal|task)\b/i, acquisition, location, steps, rewards, tips, history, people];
const guide = [/\b(requirements?|prerequisites?|setup)\b/i, features, steps, tips, /\b(troubleshooting|workaround|fix|limitations?)\b/i, rewards];
const faction = [history, people, /\b(territory|territories|operations?|activities|criminal|business)\b/i, location, features, /\b(story|missions?)\b/i, trivia];
const news = [release, /\b(highlights?|key points|what happened|details|report)\b/i, changes, context, history, tips];
const patch = [release, changes, /\b(affected|symptoms?|issues?)\b/i, steps, tips, context];
const profiles = {
  characters: character,
  weapons: [performance, acquisition, location, customization, features, cost, design, history, trivia],
  brands: [history, catalog, design, location, people, trivia],
  animals: [/\b(species|identification|appearance|classification)\b/i, location, /\b(behavio[u]?r|diet|activity)\b/i, /\b(hunting|fishing|catch|study|track)\b/i, rewards, tips, trivia],
  gangs: faction, organizations: faction, factions: faction,
  locations: place, landmarks: place, "locations-counties": place,
  properties: [location, acquisition, cost, features, customization, history, tips],
  businesses: commerce, shops: commerce, clothing: commerce,
  outfits: style, clothes: style, accessories: style, hairstyles: style, tattoos: style, makeup: style,
  labels: [history, catalog, style[1], location, cost, trivia],
  creators: [history, /\b(work|projects?|portfolio|contributions?)\b/i, media, /\b(links?|socials?|contact)\b/i],
  builds: [performance, customization, cost, acquisition, steps, tips],
  missions: [/\b(chapter|protagonist|story context|mission context)\b/i, acquisition, people, location, steps, rewards, tips, history],
  activities: progress, collectibles: [rewards, location, acquisition, steps, tips, trivia],
  secrets: [location, acquisition, steps, /\b(meaning|reference|easter egg|explanation)\b/i, history, trivia],
  robberies: [location, acquisition, /\b(security|preparation|equipment|approach)\b/i, steps, rewards, tips],
  cheats: [acquisition, /\b(effect|what it does|code|inputs?|button)\b/i, steps, /\b(limitations?|restrictions?|side effects)\b/i, tips],
  trophies: progress, challenges: progress,
  guides: guide, "guides-controls": [/\b(controls?|buttons?|input|bindings)\b/i, guide[0], steps, tips],
  "guides-gear": [features, acquisition, steps, tips], "guides-phone-apps": [features, steps, tips],
  "guides-nightclubs": [location, acquisition, features, cost, tips],
  "story-relationships": [people, history, context, trivia],
  "story-endings": [/\b(conditions?|choices?|requirements?)\b/i, steps, /\b(endings?|outcomes?|consequences?)\b/i, rewards, context],
  "story-epilogues": [history, people, location, steps, context],
  radio: [/\b(genre|format|station)\b/i, /\b(hosts?|djs?|presenters?)\b/i, /\b(tracklist|tracks?|songs?|playlist)\b/i, history, trivia],
  news, "news-community": news, "news-rumours": news,
  updates: patch, patches: patch, bugs: patch, fixes: patch,
  reviews: [release, /\b(scores?|ratings?|verdict)\b/i, context, history],
  sales: [release, /\b(sales|figures|numbers|units|revenue)\b/i, context],
  records: [release, /\b(records?|milestones?|figures|numbers)\b/i, context],
};
export const categoryKeys = Object.freeze(Object.keys(profiles));
export function orderCategoryRecord(record, category) {
  if (!record || category === "vehicles" || !Array.isArray(record.sections)) return record;
  const order = [intro, ...(profiles[category] || [history, features, location, acquisition, steps, rewards, tips, trivia]), media];
  const rank = (section) => {
    const title = section.title || "";
    if (sources.test(title)) return order.length + 2;
    if (tech.test(title)) return order.length + 1;
    const i = order.findIndex(pattern => pattern.test(title));
    return i === -1 ? order.length : i;
  };
  return {...record, sections: record.sections.map((section, index) => ({section,index}))
    .sort((a,b) => rank(a.section) - rank(b.section) || a.index - b.index)
    .map(({section}) => section)};
}
export const isTechnicalSection = (section) => tech.test(section.title || "");
