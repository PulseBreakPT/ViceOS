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
        if (item.slug) index.set(item.slug, {tier: group.tier, score: item.score});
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
