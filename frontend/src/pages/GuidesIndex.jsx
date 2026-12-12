import { ChevronDown, ChevronRight, Search } from "lucide-react";
import { Link, useSearchParams } from "react-router-dom";
import useSWR from "swr";
import { DataUnavailable } from "@/components/RouteRecovery";
import { ChoicePicker } from "@/components/ChoicePicker";
import { EntityCard } from "@/components/EntityCard";
import { Credit, Empty, Status } from "@/components/kit";
import { PageHead } from "@/components/Page";
import { fetcher } from "@/lib/api";
import { guideIndex } from "@/lib/catalogueBrowse.mjs";
import { usePage } from "@/lib/page";
import { tid, useManifest } from "@/lib/routes";
import { collectCatalogue } from "@/lib/siteIntelligence.mjs";
import { usePrefs } from "@/lib/store";

export default function GuidesIndex({ route }) {
  usePage(route.title, route.theme);
  const manifest = useManifest();
  const [prefs] = usePrefs();
  const [params, setParams] = useSearchParams();
  const q = (params.get("q") || "").slice(0,120), topic = params.get("topic") || "";
  const sort = ["name","-name"].includes(params.get("sort")) ? params.get("sort") : "default";
  const {data,error,mutate} = useSWR(["guides-by-topic",Boolean(prefs.spoilers)],
    ([, spoilers]) => collectCatalogue(
      page => fetcher(`/catalog/guides?page=${page}&limit=100&spoilers=${spoilers}`), "guides"),
    {revalidateOnFocus:false,dedupingInterval:120000,errorRetryCount:2});

  const patch = (key, value) => setParams(prev => {
    const next = new URLSearchParams(prev);
    if (value) next.set(key, value);
    else next.delete(key);
    next.delete("page");
    return next;
  }, {replace:true});
  const allGroups = guideIndex({entries:data || [], routes:manifest?.routes, spoilers:prefs.spoilers});
  const active = allGroups.some(group => group.key === topic) ? topic : "";
  const matches = guideIndex({entries:data || [], routes:manifest?.routes, spoilers:prefs.spoilers, query:q, sort});
  const displayed = matches.filter(group => !active || active === group.key);
  const count = displayed.reduce((total,group) => total + group.items.length,0);
  const total = allGroups.reduce((sum,group) => sum + group.items.length,0);
  const loading = !data && !error;
  const sources = [...new Map(displayed.flatMap(group => group.items)
    .map(item => item.entry?.source).filter(source => source?.url).map(source => [source.url,source])).values()];
  const clear = () => setParams(prev => {
    const next = new URLSearchParams(prev);
    for (const key of ["q","topic","page"]) next.delete(key);
    return next;
  }, {replace:true});
  return (
    <div className="wrap page-head" data-testid="catalog-page">
      <PageHead route={route} count={data ? total : undefined} />
      <div className="flex flex-wrap items-center gap-3 mt-[calc(var(--u)*10)]">
        <label className="relative flex-1 min-w-[min(100%,13rem)] max-w-[28rem]">
          <span className="sr-only">Search guides</span>
          <Search className="absolute left-[1.1rem] top-1/2 -translate-y-1/2 w-4 h-4 text-[var(--t-300)]" aria-hidden="true" />
          <input type="search" className="input !pl-11" value={q} onChange={(e) => patch("q", e.target.value.slice(0,120))}
            placeholder="Search guides" data-testid="catalog-search-input" />
        </label>
        <ChoicePicker label="Guide category" value={active} onChange={v => patch("topic",v)}
          testId="guide-topic-select" options={[["","All categories"], ...allGroups.map(g => [g.key,g.label])]} />
        <ChoicePicker label="Sort guides within categories" value={sort} onChange={v => patch("sort",v === "default" ? "" : v)}
          testId="catalog-sort-select" options={[["default","Featured order"],["name","Name A–Z"],["-name","Name Z–A"]]} />
      </div>
      <p className="sm soft mt-[calc(var(--u)*5)]" aria-live="polite" data-testid="catalog-result-count">
        {loading ? "Loading…" : `${count.toLocaleString()} ${count === 1 ? "result" : "results"}`}
      </p>
      {error && !data && <DataUnavailable retry={() => mutate()} />}
      {!loading && count === 0 && <Empty title="Nothing matches" action={<button type="button" className="btn mt-2" onClick={clear}>Clear search and category</button>}>
        No guides match the current search and category.
      </Empty>}
      <div data-testid="catalog-text-list" aria-label="Guides by category">
        {displayed.map(({key,label,items},i) => (
          <details key={`${key}:${active}:${Boolean(q.trim())}`} open={Boolean(active || q.trim() || i === 0)}
            className="editorial-contents !max-w-none" data-testid={`guide-topic-${key}`}>
            <summary><span>{label}</span><span className="count">{items.length}</span><ChevronDown aria-hidden="true" /></summary>
            <ul className="text-catalogue pb-4" role="list" aria-label={label}>
              {items.map(item => (
                <li key={item.path}>{item.entry ? <EntityCard e={item.entry} layout="text-list" /> : (
                  <Link to={item.path} className="card card--hover text-catalogue-row text-tool-link"
                    data-testid={item.path === "/guides/field-manual" ? "guides-field-manual-link" : `guide-route-${tid(item.path)}`}>
                    <div className="text-catalogue-row__text">
                      <h3 className="vehicle-card__title">{item.name}</h3>
                      {item.summary && <p className="sm soft m-0">{item.summary}</p>}
                      {item.route.status === "sheet" && <Status value="unknown" label="Awaiting sources" />}
                    </div>
                    <ChevronRight className="text-catalogue-row__chevron" aria-hidden="true" />
                  </Link>
                )}</li>
              ))}
            </ul>
          </details>
        ))}
      </div>
      {sources.length > 0 && <details className="catalogue-sources mt-6">
        <summary className="xs mute cursor-pointer">Catalogue sources</summary>
        <div className="flex flex-wrap gap-3 mt-2">{sources.map(source => <Credit key={source.url} source={source} />)}</div>
      </details>}
    </div>
  );
}
