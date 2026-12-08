import { useState } from "react";
import { useSearchParams } from "react-router-dom";
import { money, useApi } from "@/lib/api";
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
  <label>
    <span className="sr-only">Filter by {GROUP[kind][0]}</span>
    <select className="select" value={value} onChange={(e) => onChange(e.target.value)} data-testid="group-select">
      <option value="">{GROUP[kind][1]}</option>
      {Object.entries(meta?.facets?.[kind]?.[GROUP[kind][0]] || {}).map(([g, n]) => <option key={g} value={g}>{g} ({n})</option>)}
    </select>
  </label>
);

export function Tiers({ route }) {
  usePage(route.title, route.theme);
  const { data: meta } = useApi("/meta");
  const [kind, params, set] = useKind();
  const [open, setOpen] = useState({});
  const group = params.get("group") || "";
  const by = params.get("by") || "overall";
  const c = CATS[kind];
  const { data } = useApi(`/tiers/${kind}?by=${by}${group ? `&group=${encodeURIComponent(group)}` : ""}`);
  return (
    <div className="wrap page-head" data-testid="tiers-page">
      <PageHead route={route} />
      <div className="flex flex-wrap items-center gap-3 mt-[calc(var(--u)*10)]">
        <Seg id="tiers-kind" label="What to rank" value={kind} options={KINDS} onChange={(k) => { setOpen({}); set({ kind: k, group: "", by: "" }); }} />
        <GroupSelect kind={kind} value={group} meta={meta} onChange={(g) => set({ group: g })} />
        <label>
          <span className="sr-only">Rank by</span>
          <select className="select" value={by} onChange={(e) => set({ by: e.target.value === "overall" ? "" : e.target.value })} data-testid="tiers-by-select">
            <option value="overall">Overall (average of all bars)</option>
            {c.stats.map(([k, label]) => <option key={k} value={k}>{label}</option>)}
          </select>
        </label>
      </div>
      <Notice status="community" className="mt-[calc(var(--u)*6)] max-w-[76rem]">
        These tiers are computed by the companion from the in-game stat bars: the top 10% score S, the next 20% A, then 30% B, 25% C and the rest D. They are a ranking of numbers, not an editorial verdict. Spoiler-flagged entries are left out.
      </Notice>
      {!data ? <div className="skeleton h-[40vh] mt-[calc(var(--u)*8)]" /> : data.total === 0 ? (
        <div className="mt-[calc(var(--u)*8)]"><Empty title="Nothing to rank">No entries with stat bars match this filter.</Empty></div>
      ) : (
        <div className="grid gap-[calc(var(--u)*8)] mt-[calc(var(--u)*10)]" data-testid="tiers-list">
          {data.tiers.filter((t) => t.items.length).map((t) => {
            const items = open[t.tier] ? t.items : t.items.slice(0, 12);
            return (
              <section key={t.tier} className="grid gap-[calc(var(--u)*4)] md:grid-cols-[auto_1fr] items-start" data-testid={`tier-${t.tier}`}>
                <div className="flex md:flex-col items-center gap-3"><span className={`tier tier--${t.tier}`}>{t.tier}</span><span className="xs mute tabular-nums">{t.items.length}</span></div>
                <div>
                  <div className="grid gap-2 md:grid-cols-2 2xl:grid-cols-3">
                    {items.map((e) => (
                      <Row key={e.slug} id={`tier-item-${e.slug}`} name={e.name} sub={[e.subtitle, e.facets[GROUP[kind][0]]].filter(Boolean).join(" · ")} to={entityPath(e)} source={e.source}>
                        <span className="font-semibold tabular-nums flex-none">{e.score.toFixed(1)}</span>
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
            <li key={e.slug}>
              <Row id={`bestfor-${stat}-${e.slug}`} name={e.name} sub={e.subtitle} to={entityPath(e)} source={e.source} lead={<span className="count flex-none">{i + 1}</span>}>
                <span className="font-semibold tabular-nums flex-none">{Number(e.stats[stat]).toFixed(1)}</span>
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
        <div className="grid gap-[calc(var(--u)*4)] md:grid-cols-2 xl:grid-cols-3 mt-[calc(var(--u)*6)]" data-testid="bestfor-grid">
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
  const stat = c.stats.some(([k]) => k === params.get("by")) ? params.get("by") : c.stats[0][0];
  const { data: priced } = useApi(`/catalog/${kind}?max_price=1000000000&limit=1`);
  const { data } = useApi(`/catalog/${kind}?max_price=${budget}&sort=-stats.${stat}&limit=12`);
  const fresh = data?.items.every((e) => e.category === kind) ? data : null;
  return (
    <div className="wrap page-head" data-testid="budget-page">
      <PageHead route={route} />
      <div className="flex flex-wrap items-end gap-3 mt-[calc(var(--u)*10)]">
        <Seg id="budget-kind" label="What to shop for" value={kind} options={[["weapons", "Weapons"], ["vehicles", "Vehicles"]]} onChange={(k) => set({ kind: k, by: "" })} />
        <label className="min-w-[11rem]"><span className="label">Budget in dollars</span>
          <input type="number" min="0" step="500" className="input" value={budget} onChange={(e) => set({ budget: e.target.value })} data-testid="budget-input" />
        </label>
        <label><span className="label">Best for</span>
          <select className="select" value={stat} onChange={(e) => set({ by: e.target.value })} data-testid="budget-stat-select">
            {c.stats.map(([k, label]) => <option key={k} value={k}>{label}</option>)}
          </select>
        </label>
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
