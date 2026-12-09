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
