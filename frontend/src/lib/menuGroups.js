// Display order is editorial; the manifest remains the authority for routes and counts.
export const MENU_GROUPS = [
  { id: "map", label: "Map & Explore", description: "Interactive maps, places and secrets.", sections: ["map"], featured: ["/map", "/3d", "/locations", "/activities", "/shops"], unit: "pins" },
  { id: "guides", label: "Guides & Story", description: "Cheats, missions, walkthroughs and characters.", sections: ["guides", "story"], featured: ["/cheats", "/walkthrough", "/track/missions", "/money", "/more/characters"], categories: ["guides", "cheats", "missions", "characters", "robberies", "gangs", "organizations", "factions"] },
  { id: "garage", label: "Garage & Style", description: "Vehicles, weapons, builds and outfits.", sections: ["garage", "style"], featured: ["/garage/vehicles", "/garage/weapons", "/garage/compare", "/garage/free-cars", "/style/outfits"], categories: ["vehicles", "weapons", "brands", "builds", "outfits", "clothes", "accessories", "hairstyles", "tattoos", "makeup", "clothing", "labels", "creators"] },
  { id: "progress", label: "Progress", description: "Collectibles, trophies and 100% completion.", sections: ["progress", "tools"], featured: ["/gta6-statistics", "/track", "/collectibles", "/track/trophies", "/challenges", "/wildlife"], categories: ["collectibles", "trophies", "challenges", "animals"] },
  { id: "news", label: "News & Media", description: "Updates, screenshots, music and creator tools.", sections: ["news", "creators"], featured: ["/news", "/updates", "/patches", "/media", "/music", "/more/radio"], categories: ["news", "radio"] },
  { id: "site", label: "More", description: "Daily games, your saved items and site help.", sections: ["play", "account", "site"], featured: ["/play", "/account", "/favorites", "/account/settings", "/sitemap"] },
];

const MOVED = ["/music", "/music/songs", "/music/artists", "/more/radio"];
const DECLUTTER = {
  "/map": "2D map of Leonida with searchable pins.",
  "/3d": "Browse the same pins on a rotatable map.",
  "/track/missions": "Mission list with spoilers hidden by default.",
  "/garage/vehicles": "Browse cars, bikes, boats and aircraft.",
  "/garage/weapons": "Browse weapons, stats and unlocks.",
  "/more/characters": "Character profiles and cast credits.",
  "/cheats": "PS5 and Xbox codes and unlock requirements.",
  "/track": "Track everything you need for 100%.",
  "/news": "Official GTA VI announcements.",
  "/media": "Official videos, screenshots and artwork.",
};

export const menuGroupFor = (route) =>
  (MOVED.includes(route?.path) ? MENU_GROUPS.find(g => g.id === "news") :
    MENU_GROUPS.find(g => g.sections.includes(route?.section)))?.id;

export const menuEntries = (group, manifest) => {
  const featured = group.featured.map(p => manifest.byPath[p]).filter(Boolean);
  const seen = new Set(featured.map(r => r.path));
  const remaining = group.sections.map(id => {
    const section = manifest.sectionById[id];
    const routes = (section?.routes || []).filter(p => !seen.has(p) && !MOVED.includes(p)).map(p => manifest.byPath[p]).filter(Boolean);
    return { id, label: section?.label, routes };
  });
  const extra = group.id === "news" ? MOVED.filter(p => !seen.has(p)).map(p => manifest.byPath[p]).filter(Boolean) : [];
  if (extra.length) remaining.push({ id: "audio", label: "Music", routes: extra });
  return { featured, remaining: remaining.filter(g => g.routes.length) };
};

export const menuDescription = route => DECLUTTER[route.path] || route.blurb || "";
export const menuCount = (route, meta) =>
  route.template === "map" && Number.isInteger(meta?.pins) ? [meta.pins, "pins"] :
    Number.isInteger(route.count) ? [route.count, "entries"] : null;

export const groupCount = (group, entries, meta) => {
  if (group.unit === "pins" && Number.isInteger(meta?.pins)) return [meta.pins, "pins"];
  const known = (group.categories || []).map(k => meta?.counts?.[k]).filter(Number.isInteger);
  if (known.length) return [known.reduce((sum, n) => sum + n, 0), "entries"];
  return [entries.featured.length + entries.remaining.reduce((sum, s) => sum + s.routes.length, 0), "pages"];
};
