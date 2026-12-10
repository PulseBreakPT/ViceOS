import { useApi } from "@/lib/api";
import { rankableEntity, rankingFor } from "@/lib/rankingPalette.mjs";

// Same unfiltered overall endpoint as the Tier Lists page. SWR shares the
// request across all badges, including cards, details and linked rows.
export function TierBadge({ entity, path, className = "", large = false }) {
  const target = rankableEntity(entity, path);
  const { data } = useApi(target ? `/tiers/${target.category}?by=overall` : null, {keepPreviousData:false});
  const ranking = rankingFor(data, target?.slug);
  if (!target || !data || !Array.isArray(data.tiers)) return null;
  if (!ranking) return <span className={`rec-tier entity-tier-badge entity-tier-badge--unranked ${large ? "entity-tier-badge--large" : ""} ${className}`} aria-label="Not ranked" title="Not ranked in the overall tier list" data-testid={`tier-badge-${target.category}-${target.slug}`}>NR</span>;
  return <span className={`rec-tier rec-tier--${ranking.tier} entity-tier-badge ${large ? "entity-tier-badge--large" : ""} ${className}`}
    aria-label={`Overall tier ${ranking.tier}`} title={`Overall tier ${ranking.tier}${Number.isFinite(ranking.score) ? " · " + ranking.score.toFixed(1) + "/10" : ""}`}
    data-testid={`tier-badge-${target.category}-${target.slug}`}>{ranking.tier}</span>;
}
