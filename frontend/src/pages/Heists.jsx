import { validTake, midTake, runsForGoal } from "@/lib/pageIntelligence.mjs";
import { ChoicePicker } from "@/components/ChoicePicker";
import { useState } from "react";
import { Link } from "react-router-dom";
import { Copy, MapPin, Minus, Plus, Search } from "lucide-react";
import { toast } from "sonner";
import { money, useApi } from "@/lib/api";
import { slugify } from "@/lib/categories";
import { useStored } from "@/lib/store";
import { usePage } from "@/lib/page";
import { Credit, Empty, Notice, SectionHead } from "@/components/kit";
import { PageHead, Stat } from "@/components/Page";

const NONE = [];
const take = (t) => (t.min === t.max ? money(t.min) : `${money(t.min)} – ${money(t.max)}`);
const avg = midTake;
const rankTargets=(items,mode="typical")=>[...items].filter(validTake).sort((a,b)=>(mode==="conservative"?b.min-a.min:mode==="optimistic"?b.max-a.max:avg(b)-avg(a))||b.min-a.min||String(a.name).localeCompare(String(b.name)));
const useHeists = () => {
  const { data } = useApi("/heists");
  return data;
};
const Loading = ({ route }) => <div className="wrap page-head"><PageHead route={route} /><div className="skeleton h-[40vh] mt-[calc(var(--u)*10)]" /></div>;

const Target = ({ t, children, id }) => (
  <article className="card p-[calc(var(--u)*5)] gap-3" data-testid={`${id}-${t.id}`}>
    <div className="flex items-start justify-between gap-3">
      <div className="min-w-0"><p className="d4">{t.kind}</p><h3 className="h3 !text-white mt-2">{t.name}</h3></div>
      <span className="d3 flex-none text-right">{take(t)}</span>
    </div>
    <p className="sm soft m-0 line-clamp-2">{t.text}</p>
    <div className="flex flex-wrap items-center gap-2 mt-auto">
      {t.area && <span className="chip">{t.area}</span>}
      {t.security && <span className="chip">Security: {t.security}</span>}
      {t.gang && <span className="chip">{t.gang}</span>}
      <Link to={`/map?pin=${encodeURIComponent(t.id)}`} className="chip chip--on" data-testid={`${id}-map-${t.id}`}><MapPin aria-hidden="true" /> Map</Link>
      {children}
    </div>
  </article>
);
const KindFilter = ({ items, value, onChange }) => (
  <div className="flex flex-wrap gap-2" role="group" aria-label="Target type">
    {["All", ...new Set(items.map((t) => t.kind))].map((k) => <button key={k} type="button" className="chip" aria-pressed={value === k} onClick={() => onChange(k)} data-testid={`heist-kind-${slugify(k)}`}>{k}</button>)}
  </div>
);

export function Targets({ route }) {
  usePage(route.title, route.theme);
  const data = useHeists();
  const [kind, setKind] = useState("All");
  const [shown, setShown] = useState(18);
  if (!data) return <Loading route={route} />;
  const list = rankTargets(data.items.filter((t) => kind === "All" || t.kind === kind),"optimistic");
  return (
    <div className="wrap page-head" data-testid="targets-page">
      <PageHead route={route} count={data.items.length} />
      <div className="flex flex-wrap items-center gap-3 mt-[calc(var(--u)*8)]">
        <Link to="/robberies/planner" className="btn" data-testid="targets-planner-link">Plan a run</Link>
        <Link to="/money/calculator" className="btn btn--ghost" data-testid="targets-money-link">Money calculator</Link>
      </div>
      <div className="mt-[calc(var(--u)*8)]"><KindFilter items={data.items} value={kind} onChange={(k) => { setKind(k); setShown(18); }} /></div>
      <p className="sm soft mt-[calc(var(--u)*5)] mb-[calc(var(--u)*4)]" data-testid="targets-count">{list.length} targets, highest take first.</p>
      <div className="grid-auto" style={{ "--min": "21rem" }} data-testid="targets-grid">{list.slice(0, shown).map((t) => <Target key={t.id} t={t} id="target" />)}</div>
      {shown < list.length && <div className="flex justify-center mt-[calc(var(--u)*8)]"><button type="button" className="btn btn--ghost" onClick={() => setShown((n) => n + 18)} data-testid="targets-show-more">Show more ({list.length - shown} left)</button></div>}
      <Credit source={data.source} className="inline-block mt-[calc(var(--u)*8)]" />
    </div>
  );
}

export function Money({ route }) {
  usePage(route.title, route.theme);
  const data = useHeists();
  const [savedGoal, setGoal] = useStored("vi.goal", 1000000);
  const goal=Number.isFinite(savedGoal)&&savedGoal>=0?savedGoal:1000000;
  const [mode,setMode]=useState("typical");
  if (!data) return <Loading route={route} />;
  const items = data.items.filter(validTake);
  const calc = route.mode === "calculator";
  const top = rankTargets(items,mode).slice(0,calc?24:8);
  const highest=rankTargets(items,"optimistic")[0];
  const byKind = {};
  items.forEach((t) => { const k = (byKind[t.kind] = byKind[t.kind] || { n: 0, min: 0, max: 0 }); k.n += 1; k.min += t.min; k.max += t.max; });
  const all = { min: items.reduce((a, t) => a + t.min, 0), max: items.reduce((a, t) => a + t.max, 0) };
  return (
    <div className="wrap page-head" data-testid="money-page">
      <PageHead route={route} />
      {!calc && <Link to="/guides/money-and-buckme" className="btn btn--ghost mt-4" data-testid="money-buckme-guide">Story Mode Money and BuckMe</Link>}
      <div className="grid-auto mt-[calc(var(--u)*10)]" style={{ "--min": "15rem" }}>
        <Stat id="money-targets" label="Targets with a known take" value={items.length} to="/robberies/heists" sub="See every target" />
        <Stat id="money-best" label="Highest single take" value={highest?money(highest.max):"—"} sub={highest?.name} />
        <Stat id="money-all" label="Every target once" value={`${money(all.min)}+`} sub={`Up to ${money(all.max)}`} />
      </div>
      <Notice status="unknown" className="mt-[calc(var(--u)*6)] max-w-[76rem]">Take values come from community map pins. Whether a target can be hit again, and how long it takes to reset, is not in the database — so the calculator counts runs, not hours.</Notice>

      <section className="section grid gap-[calc(var(--u)*6)] lg:grid-cols-[minmax(0,4fr)_minmax(0,8fr)] items-start" data-testid="money-calculator">
        <div className="card p-[calc(var(--u)*6)] gap-4">
          <h2 className="d3">Cash goal</h2>
          <label><span className="label">Target amount in dollars</span>
            <input type="number" min="0" step="50000" className="input" value={goal} onChange={(e) => setGoal(Math.max(0, Number(e.target.value) || 0))} data-testid="money-goal-input" />
          </label>
          <div className="flex flex-wrap gap-2">{[250000, 1000000, 5000000].map((g) => <button key={g} type="button" className="chip" aria-pressed={goal === g} onClick={() => setGoal(g)} data-testid={`money-goal-${g}`}>{money(g)}</button>)}</div>
          <ChoicePicker label="Estimate" value={mode} onChange={setMode} options={[["conservative","Lower payout"],["typical","Midpoint payout"],["optimistic","Upper payout"]]} testId="money-estimate-mode" /><p className="sm soft m-0">Compare the documented payout range. Repeatability is not confirmed, and the midpoint is not a measured average.</p>
        </div>
        <div className="grid gap-2" data-testid="money-runs">
          {top.map((t) => (
            <div key={t.id} className="tick">
              <span className="min-w-0 flex-1"><Link to={`/map?pin=${encodeURIComponent(t.id)}`} className="tick__name block truncate" data-testid={`money-target-${t.id}`}>{t.name}</Link><span className="xs mute block truncate">{t.kind} · {take(t)}{t.security ? ` · ${t.security} security` : ""}</span></span>
              <span className="chip chip--on flex-none tabular-nums" data-testid={`money-runs-${t.id}`}>{runsForGoal(goal,t)?.[mode]==null?"Unknown":`${runsForGoal(goal,t)[mode].toLocaleString()} runs`}</span>
            </div>
          ))}
        </div>
      </section>

      <section className="section" data-testid="money-kinds">
        <SectionHead title={calc ? "More on money" : "By target type"} count={calc ? undefined : Object.keys(byKind).length} to="/robberies" id="money-kinds" />
        <div className="flex flex-wrap gap-3 mb-[calc(var(--u)*5)]">
          <Link to={calc ? "/money" : "/money/calculator"} className="btn btn--ghost btn--sm" data-testid="money-switch-link">{calc ? "Money Making guide" : "Open the full calculator"}</Link>
          <Link to="/robberies/planner" className="btn btn--ghost btn--sm" data-testid="money-planner-link">Plan a heist run</Link>
        </div>
        <dl className={`grid gap-2 m-0 max-w-[64rem] ${calc ? "hidden" : ""}`}>
          {Object.entries(byKind).sort((a, b) => b[1].max - a[1].max).map(([k, v]) => <div key={k} className="field sm"><dt>{k} · {v.n}</dt><dd className="tabular-nums">{money(v.min)} – {money(v.max)}</dd></div>)}
        </dl>
        <Credit source={data.source} className="inline-block mt-[calc(var(--u)*5)]" />
      </section>
    </div>
  );
}

export function HeistPlanner({ route }) {
  usePage(route.title, route.theme);
  const data = useHeists();
  const [plan, setPlan] = useStored("vi.heist", NONE);
  const [kind, setKind] = useState("All");
  const [q, setQ] = useState("");
  const [shown, setShown] = useState(12);
  if (!data) return <Loading route={route} />;
  const picked = [...new Set(Array.isArray(plan)?plan:[])].map((id) => data.items.find((t) => t.id === id)).filter(validTake);
  const needle = q.trim().toLowerCase();
  const list = data.items.filter((t) => (kind === "All" || t.kind === kind) && (!needle || `${t.name} ${t.area || ""}`.toLowerCase().includes(needle)));
  const toggle = (id) => setPlan((p) => (p.includes(id) ? p.filter((x) => x !== id) : [...p, id]));
  const total = { min: picked.reduce((a, t) => a + t.min, 0), max: picked.reduce((a, t) => a + t.max, 0) };
  const security = {};
  picked.forEach((t) => { const s = t.security || "Unknown"; security[s] = (security[s] || 0) + 1; });
  const copy = async () => {
    const text = [`Heist plan — ${take(total)}`, ...picked.map((t, i) => `${i + 1}. ${t.name} (${t.kind}) — ${take(t)}`)].join("\n");
    try { await navigator.clipboard.writeText(text); toast("Plan copied"); } catch { toast("Copying is not available in this browser"); }
  };
  return (
    <div className="wrap page-head" data-testid="heist-planner-page">
      <PageHead route={route} />
      <div className="grid gap-[calc(var(--u)*8)] lg:grid-cols-[minmax(0,7fr)_minmax(0,5fr)] mt-[calc(var(--u)*10)] items-start">
        <div>
          <div className="flex flex-wrap items-center gap-3">
            <label className="relative flex-1 min-w-[13rem] max-w-[26rem]">
              <span className="sr-only">Search targets</span>
              <Search className="absolute left-[1.1rem] top-1/2 -translate-y-1/2 w-4 h-4 text-[var(--t-300)]" aria-hidden="true" />
              <input type="search" className="input !pl-11" value={q} onChange={(e) => { setQ(e.target.value); setShown(12); }} placeholder="Search by name or district" data-testid="planner-search-input" />
            </label>
          </div>
          <div className="mt-[calc(var(--u)*4)]"><KindFilter items={data.items} value={kind} onChange={(k) => { setKind(k); setShown(12); }} /></div>
          <div className="grid gap-[calc(var(--u)*3)] mt-[calc(var(--u)*6)]" data-testid="planner-targets">
            {list.length === 0 && <Empty title="No targets match">Try another name or type.</Empty>}
            {list.slice(0, shown).map((t) => {
              const on = plan.includes(t.id);
              return (
                <Target key={t.id} t={t} id="planner-target">
                  <button type="button" className={`chip ${on ? "" : "chip--on"}`} aria-pressed={on} onClick={() => toggle(t.id)} data-testid={`planner-toggle-${t.id}`}>
                    {on ? <Minus aria-hidden="true" /> : <Plus aria-hidden="true" />} {on ? "Remove" : "Add to plan"}
                  </button>
                </Target>
              );
            })}
          </div>
          {shown < list.length && <button type="button" className="btn btn--ghost mt-[calc(var(--u)*6)]" onClick={() => setShown((n) => n + 12)} data-testid="planner-show-more">Show more ({list.length - shown} left)</button>}
        </div>
        <aside className="card p-[calc(var(--u)*6)] gap-4 lg:sticky lg:top-[calc(var(--header-h)+var(--u)*2)]" data-testid="planner-summary">
          <p className="d4">Your plan · {picked.length} {picked.length === 1 ? "target" : "targets"}</p>
          <p className="d2 grad-text" data-testid="planner-total">{picked.length ? take(total) : "$0"}</p>
          {picked.length === 0 ? <p className="sm soft m-0">Add targets from the list. The plan is kept on this device.</p> : (
            <>
              <div className="flex flex-wrap gap-2" data-testid="planner-security">{Object.entries(security).map(([s, n]) => <span key={s} className="chip">{s} security × {n}</span>)}</div>
              <ol className="list-none m-0 p-0 grid gap-2">
                {picked.map((t, i) => (
                  <li key={t.id} className="flex items-center gap-3 sm">
                    <span className="count flex-none">{i + 1}</span>
                    <span className="min-w-0 flex-1"><span className="block truncate">{t.name}</span><span className="xs mute block">{take(t)}</span></span>
                    <button type="button" className="icon-btn icon-btn--sm" onClick={() => toggle(t.id)} aria-label={`Remove ${t.name} from the plan`} data-testid={`planner-remove-${t.id}`}><Minus /></button>
                  </li>
                ))}
              </ol>
              <div className="flex flex-wrap gap-2">
                <button type="button" className="btn btn--sm" onClick={copy} data-testid="planner-copy"><Copy aria-hidden="true" /> Copy plan</button>
                <button type="button" className="btn btn--ghost btn--sm" onClick={() => setPlan(NONE)} data-testid="planner-clear">Clear</button>
              </div>
            </>
          )}
          <Credit source={data.source} />
        </aside>
      </div>
    </div>
  );
}
