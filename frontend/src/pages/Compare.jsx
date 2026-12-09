import { TierBadge } from "@/components/TierBadge";
import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { Plus, Search, X } from "lucide-react";
import { useApi } from "@/lib/api";
import { cat, entityPath } from "@/lib/categories";
import { catalogPath } from "@/lib/routes";
import { useCompare, usePrefs } from "@/lib/store";
import { usePage } from "@/lib/page";
import { Bars, Credit, Empty } from "@/components/kit";
import { PageHead } from "@/components/Page";

const KINDS = [["vehicles", "/garage/compare"], ["weapons", "/garage/compare/weapons"]];

export default function Compare({ route }) {
  usePage(route.title, route.theme);
  const category = route.kind;
  const { list, toggle, clear } = useCompare();
  const [prefs] = usePrefs();
  const [q, setQ] = useState("");
  const [term, setTerm] = useState("");
  useEffect(() => {
    const t = setTimeout(() => setTerm(q.trim()), 220);
    return () => clearTimeout(t);
  }, [q]);

  const c = cat(category);
  const picked = list.filter((x) => x.category === category);
  const path = (i) => (picked[i] ? `/catalog/${category}/${picked[i].slug}?spoilers=${prefs.spoilers}` : null);
  const a = useApi(path(0));
  const b = useApi(path(1));
  const d = useApi(path(2));
  const ents = [a, b, d].map((r, i) => (picked[i] && r.data?.entity?.slug === picked[i].slug ? r.data.entity : null)).filter(Boolean);
  const { data: hits } = useApi(term.length >= 2 ? `/catalog/${category}?q=${encodeURIComponent(term)}&limit=8&spoilers=${prefs.spoilers}` : null);
  const options = term.length >= 2 ? (hits?.items || []).filter((e) => e.category === category && !e.masked) : [];

  const best = {};
  c.stats.forEach(([k]) => {
    const vals = ents.map((e) => e.stats?.[k]).filter((v) => v != null);
    best[k] = vals.length > 1 ? Math.max(...vals) : null;
  });
  const labels = [...new Set(ents.flatMap((e) => (e.fields || []).map(([k]) => k)))];

  return (
    <div className="wrap page-head" data-testid="compare-page">
      <PageHead route={route} />

      <div className="flex flex-wrap items-start gap-3 mt-[calc(var(--u)*10)]">
        <div className="inline-flex gap-1 p-1 rounded-full bg-[var(--t-700)]" role="group" aria-label="What to compare">
          {KINDS.map(([k, to]) => (
            <Link key={k} to={to} className="chip" style={{ background: category === k ? "#fff" : "transparent", color: category === k ? "var(--ink)" : undefined }}
              aria-current={category === k ? "page" : undefined} data-testid={`compare-kind-${k}`}>{cat(k).label}</Link>
          ))}
        </div>
        <div className="relative flex-1 min-w-[14rem] max-w-[30rem]">
          <label>
            <span className="sr-only">Find {c.label.toLowerCase()} to compare</span>
            <Search className="absolute left-[1.1rem] top-[calc(var(--btn-h)/2)] -translate-y-1/2 w-4 h-4 text-[var(--t-300)]" aria-hidden="true" />
            <input type="search" className="input !pl-11" value={q} onChange={(e) => setQ(e.target.value)} disabled={picked.length >= 3}
              placeholder={picked.length >= 3 ? "Remove one to add another" : `Add ${c.one.toLowerCase()} by name`} data-testid="compare-search-input" />
          </label>
          {term.length >= 2 && (
            <ul className="list-none m-0 mt-2 p-1 rounded-[var(--radius)] bg-[var(--t-750)] grid gap-1 absolute left-0 right-0 z-10 shadow-2xl" data-testid="compare-search-results">
              {options.length === 0 && <li className="sm soft p-3">{hits ? "No matches." : "Searching…"}</li>}
              {options.map((e) => {
                const inList = picked.some((p) => p.slug === e.slug);
                return (
                  <li key={e.slug}>
                    <button type="button" className="layer" aria-pressed="true" disabled={inList} onClick={() => { toggle(e); setQ(""); }} data-testid={`compare-add-${e.slug}`}>
                      <span className="min-w-0 flex-1"><span className="block truncate">{e.name}</span><span className="xs mute block truncate">{e.facets.class} · {e.subtitle}</span></span>
                      <TierBadge entity={e} />{inList ? <span className="xs mute">Added</span> : <Plus className="w-4 h-4" aria-hidden="true" />}
                    </button>
                  </li>
                );
              })}
            </ul>
          )}
        </div>
        {picked.length > 0 && <button type="button" className="btn btn--ghost" onClick={clear} data-testid="compare-clear">Clear</button>}
      </div>

      <div className="mt-[calc(var(--u)*8)]">
        {picked.length === 0 ? (
          <Empty title="Nothing to compare yet" action={<Link to={catalogPath(category)} className="btn mt-2" data-testid="compare-browse-link">Browse {c.label.toLowerCase()}</Link>}>
            Search above, or use the Compare button on any {c.one.toLowerCase()} card. Selections are kept on this device.
          </Empty>
        ) : (
          <div className="grid gap-[calc(var(--u)*4)] overflow-x-auto pb-2" style={{ gridAutoFlow: "column", gridAutoColumns: "minmax(17rem, 1fr)" }} data-testid="compare-grid">
            {picked.map((p) => {
              const e = ents.find((x) => x.slug === p.slug);
              if (!e) return <div key={p.slug} className="skeleton h-96" />;
              const flags = {};
              c.stats.forEach(([k]) => { flags[k] = best[k] != null && e.stats?.[k] === best[k]; });
              const wins = Object.values(flags).filter(Boolean).length;
              return (
                <article key={e.slug} className="card p-[calc(var(--u)*5)] gap-[calc(var(--u)*5)]" data-testid={`compare-column-${e.slug}`}>
                  <div className="flex items-start justify-between gap-3">
                    <div className="min-w-0">
                      <p className="d4">{e.facets.class}</p>
                      <h2 className="d3 mt-2 break-words"><Link to={entityPath(e)} className="no-underline text-inherit hover:underline" data-testid={`compare-link-${e.slug}`}>{e.name}</Link></h2>
                      {e.subtitle && <p className="sm soft mt-1 mb-0">{e.subtitle}</p>}
                    </div>
                    <div className="flex items-center gap-2"><TierBadge entity={e} /><button type="button" className="icon-btn icon-btn--sm" onClick={() => toggle(e)} aria-label={`Remove ${e.name}`} data-testid={`compare-remove-${e.slug}`}><X /></button></div>
                  </div>
                  {ents.length > 1 && <span className={`chip w-fit ${wins ? "chip--on" : ""}`} data-testid={`compare-wins-${e.slug}`}>Leads in {wins} of {c.stats.length} stats</span>}
                  {e.masked ? <p className="sm soft m-0">Hidden as a spoiler. Switch Spoilers on in the menu to compare it.</p> : <Bars stats={e.stats} defs={c.stats} best={flags} />}
                  <dl className="grid gap-2 m-0">
                    {labels.map((label) => {
                      const v = (e.fields || []).find(([k]) => k === label)?.[1];
                      return <div key={label} className="field sm"><dt>{label}</dt><dd className={v ? "" : "mute"}>{v || "Unknown"}</dd></div>;
                    })}
                  </dl>
                  <Credit source={e.source} className="mt-auto" />
                </article>
              );
            })}
          </div>
        )}
      </div>
    </div>
  );
}
