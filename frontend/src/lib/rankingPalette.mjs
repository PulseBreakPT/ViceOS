// Presentation only: tier labels come from the API and are never recalculated here.
// Absolute scores use the game's 0–10 scale, independently of percentile-based tiers.
export function scoreTone(value) {
  if (value == null || value === "" || typeof value === "boolean") return undefined;
  const n = Number(value);
  if (!Number.isFinite(n) || n < 0 || n > 10) return undefined;
  return String(Math.round(n));
}
export function rankTone(position) {
  return Number.isInteger(position) && position >= 1 && position <= 3 ? String(position) : undefined;
}

const RANKABLE = new Set(["vehicles", "weapons"]);
const TIER_LABEL = /^[SABCDF]$/;
const cache = new WeakMap();
export function rankingFor(data, slug) {
  if (!data || !Array.isArray(data.tiers) || !slug) return null;
  let index = cache.get(data);
  if (!index) {
    index = new Map();
    for (const group of data.tiers) {
      if (!TIER_LABEL.test(group.tier)) continue;
      for (const item of group.items || []) {
        if (item.slug) index.set(item.slug, {tier: group.tier, score: item.score, ...(item.coverage != null ? {coverage:item.coverage, known:item.known, expected:item.expected, rank:item.rank, globalTotal:item.globalTotal, classRank:item.classRank, classTotal:item.classTotal, strongest:item.strongest, weakest:item.weakest} : {})});
      }
    }
    cache.set(data,index);
  }
  return index.get(slug) || null;
}
export function rankableEntity(entity, path) {
  if (entity) return !entity.masked && RANKABLE.has(entity.category) && entity.slug ? entity : null;
  const match = typeof path === "string" && path.match(/^\/(?:garage|db)\/(vehicles|weapons)\/([a-z0-9-]+)\/?$/i);
  return match ? {category:match[1],slug:match[2]} : null;
}

export const BEST_TIER_SORT = "-tier";
export const BEST_TIER_LABEL = "Best tier (S–D)";
const TIER_ORDER = ["S","A","B","C","D","F"];
export function sortByOverallTier(items, rankings) {
  const lookup = (e) => e.masked || e.spoiler ? null : rankingFor(rankings?.[e.category], e.slug);
  return [...items].sort((a,b) => {
    const x=lookup(a), y=lookup(b);
    const rank = v => v ? TIER_ORDER.indexOf(v.tier) : TIER_ORDER.length;
    return rank(x)-rank(y) || (y?.score ?? -Infinity)-(x?.score ?? -Infinity)
      || String(a.name || "").localeCompare(String(b.name || "")) || String(a.slug).localeCompare(String(b.slug));
  });
}
