import { ChevronRight, Search, X, SlidersHorizontal } from "lucide-react";
import { useEffect, useRef } from "react";
import { Link, useSearchParams } from "react-router-dom";
import useSWR from "swr";
import { DataUnavailable } from "@/components/RouteRecovery";
import { ChoicePicker } from "@/components/ChoicePicker";
import "@/catalogue-navigation.css";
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
  const focusNext = useRef(false);
  const topics = useRef(null);
  const result = useRef(null);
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
  const overview = !active && topic !== "all" && !q.trim();
  const matches = guideIndex({entries:data || [], routes:manifest?.routes, spoilers:prefs.spoilers, query:q, sort});
  const displayed = matches.filter(group => active ? active === group.key : overview ? group.key === (allGroups.find(g => g.key === "start") || allGroups[0])?.key : true);
  const count = displayed.reduce((total,group) => total + group.items.length,0);
  const total = allGroups.reduce((sum,group) => sum + group.items.length,0);
  const search = value => setParams(prev => {
    const next = new URLSearchParams(prev);
    if (value) next.set("q", value.slice(0,120)); else next.delete("q");
    next.delete("page");
    return next;
  }, {replace:true});
  const selectedTopic=allGroups.find(group=>group.key===active);
  const browseTopic = key => {
    focusNext.current = true;
    setParams(previous=>{
      const next=new URLSearchParams(previous);
      if(key)next.set("topic",key);else next.delete("topic");
      if(!key)next.delete("q");
      next.delete("page");
      return next;
    });
  };
  const loading = !data && !error;
  useEffect(() => {
    if (!focusNext.current) return;
    focusNext.current = false;
    (overview ? topics.current : result.current)?.focus();
  }, [overview, active, topic]);
  const sources = [...new Map(displayed.flatMap(group => group.items)
    .map(item => item.entry?.source).filter(source => source?.url).map(source => [source.url,source])).values()];
  const clear = () => setParams(prev => {
    const next = new URLSearchParams(prev);
    for (const key of ["q","topic","page","sort"]) next.delete(key);
    return next;
  }, {replace:true});
  return (
    <div className="wrap page-head" data-testid="catalog-page">
      <PageHead route={route} count={data ? total : undefined} />
      <div className="catalogue-nav" aria-label="Find a guide">
        <label className="catalogue-nav__search">
          <span className="sr-only">{selectedTopic ? "Search in "+selectedTopic.label : "Search all guides"}</span>
          <Search className="absolute left-[1.1rem] top-1/2 -translate-y-1/2 w-4 h-4 text-[var(--t-300)]" aria-hidden="true" />
          <input type="search" className="input !pl-11" value={q} onChange={e => search(e.target.value)}
            placeholder={selectedTopic ? "Search within this topic" : "Search all guides"} maxLength={120} data-testid="catalog-search-input" />
        </label>
        {q && <button type="button" className="icon-btn" onClick={()=>search("")} aria-label="Clear search"><X /></button>}
        <details className="catalogue-nav__options">
          <summary className="btn btn--ghost"><SlidersHorizontal aria-hidden="true" /> Sort</summary>
          <ChoicePicker label="Sort guides" value={sort} onChange={v => patch("sort",v === "default" ? "" : v)}
            testId="catalog-sort-select" options={[["default","Featured order"],["name","Name A–Z"],["-name","Name Z–A"]]} />
        </details>
      </div>
      <div className={overview ? "guide-desk" : undefined}>
      {overview && <nav ref={topics} tabIndex={-1} className="guide-topics" aria-label="Guide categories" data-testid="guide-topic-nav">
        <h2 className="h3 m-0">Browse by topic</h2>
        <div className="guide-topics__grid">
          {allGroups.map(g => <button key={g.key} type="button" className="guide-topic" aria-pressed={active === g.key}
            onClick={() => browseTopic(g.key)} data-testid={`guide-browse-${g.key}`}>
            <span className="guide-topic__name">{g.label}</span><span className="guide-topic__count">{g.items.length} <span>{g.items.length === 1 ? "guide" : "guides"}</span></span>
            <span className="guide-topic__pages" aria-hidden="true">{g.items.map(item => <i key={item.path} />)}</span>
          </button>)}
          <button type="button" className="guide-topic" aria-pressed={topic === "all" && !q} onClick={() => browseTopic("all")} data-testid="guide-browse-all">
            <span className="guide-topic__name">All guides</span><span className="guide-topic__count">{total} <span>guides</span></span>
            <span className="guide-topic__pages" aria-hidden="true">{allGroups.flatMap(g => g.items).map((item, i) => <i key={`${item.path}-${i}`} />)}</span>
          </button>
        </div>
      </nav>}
      <div className="min-w-0">
      <div ref={result} tabIndex={-1} className="catalogue-nav__result">
        <p className="sm soft m-0" aria-live="polite" data-testid="catalog-result-count">
          {loading ? "Loading…" : `${(overview ? total : count).toLocaleString()} ${(overview ? total : count) === 1 ? "result" : "results"}`}
        </p>
        {(active || q || topic === "all") && <button type="button" className="chip" onClick={()=>browseTopic(null)}>Back to topics</button>}
        {active&&q.trim()&&<button type="button" className="chip" onClick={()=>browseTopic("all")}>Search all guides</button>}
      </div>
      {error && !data && <DataUnavailable retry={() => mutate()} />}
      {!loading && count === 0 && <Empty title="Nothing matches" action={<button type="button" className="btn mt-2" onClick={clear}>Clear search and category</button>}>
        No guides match the current search and category.
      </Empty>}
      <div data-testid="catalog-text-list" aria-label="Guides by category">
        {displayed.map(({key,label,items}) => (
          <details key={key+":"+topic+":"+q} open className="guide-result-section" data-testid={`guide-topic-${key}`}>
            <summary className="h3 cursor-pointer">{overview ? "Start here" : label} <span className="count">{items.length}</span></summary>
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
      </div>
      </div>
      {sources.length > 0 && <details className="catalogue-sources mt-6">
        <summary className="xs mute cursor-pointer">Catalogue sources</summary>
        <div className="flex flex-wrap gap-3 mt-2">{sources.map(source => <Credit key={source.url} source={source} />)}</div>
      </details>}
    </div>
  );
}
