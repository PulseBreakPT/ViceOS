import { ROLE_OPTIONS, PROFILES, validMode } from "@/lib/tierIntelligence.mjs";
import { scoreTone, rankTone } from "@/lib/rankingPalette.mjs";
import { ChoicePicker } from "@/components/ChoicePicker";
import { useState } from "react";
import { useSearchParams } from "react-router-dom";
import { money, useAll, useApi } from "@/lib/api";
import { CATS, entityPath, slugify } from "@/lib/categories";
import { usePage } from "@/lib/page";
import { EntityCard } from "@/components/EntityCard";
import { Empty, Notice, SectionHead } from "@/components/kit";
import { PageHead, Row, Seg } from "@/components/Page";

const KINDS = [["vehicles", "Vehicles"], ["weapons", "Weapons"]];
const GROUP = { vehicles: ["type", "All types"], weapons: ["class", "All classes"] };
const useKind = (fallback = "vehicles") => {
  const [params, setParams] = useSearchParams();
  const kind = params.get("kind") === "weapons" ? "weapons" : params.get("kind") === "vehicles" ? "vehicles" : fallback;
  const set = (patch) => setParams((prev) => {
    const n = new URLSearchParams(prev);
    Object.entries(patch).forEach(([k, v]) => (v ? n.set(k, v) : n.delete(k)));
    return n;
  }, { replace: true });
  return [kind, params, set];
};
const GroupSelect = ({ kind, value, onChange, meta }) => (
  <ChoicePicker label={`Filter by ${GROUP[kind][0]}`} value={value} onChange={onChange} testId="group-select"
    options={[["", GROUP[kind][1]], ...Object.entries(meta?.facets?.[kind]?.[GROUP[kind][0]] || {}).map(([g, n]) => [g, `${g} (${n})`])]} />
);

export function Tiers({ route }) {
  usePage(route.title, route.theme);
  const { data: meta } = useApi("/meta");
  const [kind, params, set] = useKind();
  const [open, setOpen] = useState({});
  const group = params.get("group") || "";
  const requestedMode = params.get("by") || "overall";
  const by = validMode(kind,requestedMode) ? requestedMode : "overall";
  const c = CATS[kind];
  const entries = useAll(kind, false);
  const { data, error } = useApi(`/tiers/${kind}?by=${by}${group ? `&group=${encodeURIComponent(group)}` : ""}`, {keepPreviousData:false});
  return (
    <div className="wrap page-head" data-testid="tiers-page">
      <PageHead route={route} />
      <div className="flex flex-wrap items-center gap-3 mt-[calc(var(--u)*10)]">
        <Seg id="tiers-kind" label="What to rank" value={kind} options={KINDS} onChange={(k) => { setOpen({}); set({ kind: k, group: "", by: "" }); }} />
        <GroupSelect kind={kind} value={group} meta={meta} onChange={(g) => set({ group: g })} />
        <ChoicePicker label="Rank by" value={by} onChange={(v) => set({ by: v === "overall" ? "" : v })}
          testId="tiers-by-select" options={[["overall", "Overall · balanced performance"], ...ROLE_OPTIONS[kind], ...c.stats]} />
      </div>
      <Notice status="community" className="mt-[calc(var(--u)*6)] max-w-[76rem]">
        Tier Intelligence v2 uses documented stat bars, weighted performance, balance and evidence coverage. Tied scores share the same tier. Filters preserve the global grade; role rankings are separate from overall card badges. These are companion scores, not independently measured gameplay performance.
      </Notice>
      <details className="card p-4 mt-4">
        <summary className="cursor-pointer font-semibold">How rankings are calculated</summary>
        <p className="sm soft mt-3">85% weighted performance + 15% weakest documented attribute, minus up to 0.6 points for missing coverage. Overall requires three known bars and at least 60% of the profile weight; role profiles require at least two known bars and 60%. Single-stat rankings use the selected valid bar only.</p>
        <p className="sm soft">S: top 10% and 7.0+; A: top 30% and 6.0+; B: top 60% and 5.0+; C: top 85% and 3.5+; D: remaining. Pools with fewer than five scored entries use score floors only. Equal scores share a midrank percentile.</p>
        {PROFILES[kind][by] && <div className="flex flex-wrap gap-2">{Object.entries(PROFILES[kind][by]).map(([key,weight]) => <span className="chip" key={key}>{c.stats.find(([k])=>k===key)?.[1] || key}: {weight}%</span>)}</div>}
      </details>
      {data && <p className="sm soft mt-4">{data.total} ranked · {data.unranked ?? 0} insufficient data · {data.globalTotal ?? data.total} in global ranking</p>}
      {error ? <Empty title="Ranking unavailable">The current ranking data could not be loaded.</Empty> : !data ? <div className="skeleton h-[40vh] mt-[calc(var(--u)*8)]" /> : data.total === 0 ? (
        <div className="mt-[calc(var(--u)*8)]"><Empty title="Nothing to rank">No entries with stat bars match this filter.</Empty></div>
      ) : (
        <>
        <ol className="podium" aria-label="Highest scores">
          {data.tiers.flatMap((t) => t.items).slice(0, 3).map((e) => (
            <li key={e.slug}>
              <p className="podium__rank"><span className="podium__n"><span className="sr-only">Rank </span>{e.rank}</span> <span>Score {e.score.toFixed(2)}</span></p>
              <EntityCard e={(entries || []).find((x) => x.slug === e.slug) || { category: kind, ...e }} />
            </li>
          ))}
        </ol>
        <div className="tier-bands" data-testid="tiers-list">
          {data.tiers.filter((t) => t.items.length).map((t) => {
            const items = open[t.tier] ? t.items : t.items.slice(0, 12);
            return (
              <section key={t.tier} className="tier-band" aria-label={`Tier ${t.tier}`} data-tier={t.tier} data-testid={`tier-${t.tier}`}>
                <div className="tier-band__mark"><span className={`tier tier--${t.tier}`}>{t.tier}</span><span className="sm soft tabular-nums">{t.items.length} {t.items.length === 1 ? "entry" : "entries"}</span></div>
                <div>
                  <div className="grid gap-2 md:grid-cols-2 2xl:grid-cols-3">
                    {items.map((e) => (
                      <Row key={e.slug} id={`tier-item-${e.slug}`} name={e.name} sub={[e.subtitle, e.facets[GROUP[kind][0]], e.classRank != null ? `Class #${e.classRank}/${e.classTotal}` : null].filter(Boolean).join(" · ")} to={entityPath(e)} source={e.source}>
                        <span className="flex flex-col items-end flex-none"><span className="rank-score font-semibold tabular-nums" data-score-tone={scoreTone(e.score)}>{e.score.toFixed(2)}</span><span className="xs mute" title={`${e.known}/${e.expected} documented bars`}>{e.coverage}% data · #{e.rank}</span></span>
                      </Row>
                    ))}
                  </div>
                  {t.items.length > 12 && (
                    <button type="button" className="chip mt-3" aria-expanded={Boolean(open[t.tier])} onClick={() => setOpen((o) => ({ ...o, [t.tier]: !o[t.tier] }))} data-testid={`tier-toggle-${t.tier}`}>
                      {open[t.tier] ? "Show fewer" : `Show all ${t.items.length}`}
                    </button>
                  )}
                </div>
              </section>
            );
          })}
        </div>
        </>
      )}
    </div>
  );
}

const TopList = ({ stat, label, type }) => {
  const { data } = useApi(`/catalog/vehicles?sort=-stats.${stat}&limit=5&f=${encodeURIComponent(`type:${type}`)}`);
  const items = (data?.items || []).filter((e) => e.stats?.[stat] != null && e.facets.type === type);
  return (
    <section className="card p-[calc(var(--u)*5)] gap-[calc(var(--u)*4)]" data-testid={`bestfor-${stat}`}>
      <div><p className="d4">Best for</p><h2 className="d3 mt-2">{label}</h2></div>
      {!data ? <div className="skeleton h-48" /> : items.length === 0 ? <p className="sm soft m-0">No stat bars for this type.</p> : (
        <ol className="list-none m-0 p-0 grid gap-2">
          {items.map((e, i) => (
            <li key={e.slug} className="best" style={{ "--v": e.stats[stat] / 10 }}>
              <Row id={`bestfor-${stat}-${e.slug}`} name={e.name} sub={e.subtitle} to={entityPath(e)} source={e.source} lead={<span className="count rank-position flex-none" data-rank-tone={rankTone(i + 1)}>{i + 1}</span>}>
                <span className="rank-score font-semibold tabular-nums flex-none" data-score-tone={scoreTone(e.stats[stat])}>{Number(e.stats[stat]).toFixed(1)}</span>
              </Row>
            </li>
          ))}
        </ol>
      )}
    </section>
  );
};

export function BestFor({ route }) {
  usePage(route.title, route.theme);
  const { data: meta } = useApi("/meta");
  const [params, setParams] = useSearchParams();
  const types = Object.keys(meta?.facets?.vehicles?.type || {});
  const type = types.includes(params.get("type")) ? params.get("type") : types[0];
  return (
    <div className="wrap page-head" data-testid="bestfor-page">
      <PageHead route={route} />
      <div className="flex flex-wrap gap-2 mt-[calc(var(--u)*10)]" role="group" aria-label="Vehicle type">
        {types.map((t) => <button key={t} type="button" className="chip" aria-pressed={t === type} onClick={() => setParams({ type: t }, { replace: true })} data-testid={`bestfor-type-${slugify(t)}`}>{t}</button>)}
      </div>
      <p className="sm soft max-w-[64ch] mt-[calc(var(--u)*5)]">The five highest in-game stat bars for each job, among vehicles that are not flagged as spoilers. Bars use the game's 0 to 10 scale.</p>
      {type && (
        <div className="best-grid mt-[calc(var(--u)*6)]" data-testid="bestfor-grid">
          {CATS.vehicles.stats.map(([k, label]) => <TopList key={`${type}-${k}`} stat={k} label={label} type={type} />)}
        </div>
      )}
    </div>
  );
}

const PRESETS = [1000, 2500, 5000, 10000, 25000];

export function Budget({ route }) {
  usePage(route.title, route.theme);
  const [kind, params, set] = useKind("weapons");
  const c = CATS[kind];
  const budget = Math.max(0, Number(params.get("budget")) || 5000);
  const stat = params.get("by") === "tier" ? "tier" : c.stats.some(([k]) => k === params.get("by")) ? params.get("by") : c.stats[0][0];
  const { data: priced } = useApi(`/catalog/${kind}?max_price=1000000000&limit=1`);
  const { data } = useApi(`/catalog/${kind}?max_price=${budget}&sort=${stat === "tier" ? "-tier" : `-stats.${stat}`}&limit=12`);
  const fresh = data?.items.every((e) => e.category === kind) ? data : null;
  return (
    <div className="wrap page-head" data-testid="budget-page">
      <PageHead route={route} />
      <div className="flex flex-wrap items-end gap-3 mt-[calc(var(--u)*10)]">
        <Seg id="budget-kind" label="What to shop for" value={kind} options={[["weapons", "Weapons"], ["vehicles", "Vehicles"]]} onChange={(k) => set({ kind: k, by: "" })} />
        <label className="min-w-[11rem]"><span className="label">Budget in dollars</span>
          <input type="number" min="0" step="500" className="input" value={budget} onChange={(e) => set({ budget: e.target.value })} data-testid="budget-input" />
        </label>
        <ChoicePicker showLabel label="Best for" value={stat} onChange={(v) => set({ by: v })}
          options={[["tier", "Best tier (S–D)"], ...c.stats]} testId="budget-stat-select" />
      </div>
      <div className="flex flex-wrap gap-2 mt-[calc(var(--u)*4)]" role="group" aria-label="Budget presets">
        {PRESETS.map((p) => <button key={p} type="button" className="chip" aria-pressed={budget === p} onClick={() => set({ budget: String(p) })} data-testid={`budget-preset-${p}`}>{money(p)}</button>)}
      </div>
      {priced && priced.total === 0 ? (
        <Notice status="unknown" className="mt-[calc(var(--u)*8)] max-w-[70rem]">No {c.label.toLowerCase()} in the database have a listed price yet, so a budget cannot be applied. Switch to weapons, where prices are listed.</Notice>
      ) : (
        <section className="section" data-testid="budget-results">
          <SectionHead title={`Within ${money(budget)}`} count={fresh ? fresh.total : undefined} />
          {priced && <p className="sm soft -mt-2 mb-[calc(var(--u)*5)]" data-testid="budget-coverage">{priced.total} {c.label.toLowerCase()} have a listed price. Entries without one are left out rather than guessed.</p>}
          {!fresh ? <div className="skeleton h-64" /> : fresh.total === 0 ? <Empty title="Nothing in budget">No priced {c.label.toLowerCase()} cost {money(budget)} or less. Raise the budget.</Empty> : (
            <div className="grid-auto" style={{ "--min": "19rem" }}>{fresh.items.map((e) => <EntityCard key={e.slug} e={e} />)}</div>
          )}
        </section>
      )}
    </div>
  );
}
