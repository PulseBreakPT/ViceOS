import { facetOptions, uniqueEntries } from "@/lib/sssIntelligence.mjs";
import { usesTextList } from "@/lib/cataloguePresentation.mjs";
import { primaryCatalogueFacet } from "@/lib/catalogueBrowse.mjs";
import GuidesIndex from "@/pages/GuidesIndex";
import "@/catalogue-navigation.css";
import { canonicalFilters, positiveInt } from "@/lib/siteIntelligence.mjs";
import { DataUnavailable } from "@/components/RouteRecovery";
import { useDialogReturnFocus } from "@/hooks/useDialogReturnFocus";
import { ChoicePicker } from "@/components/ChoicePicker";
import { useCallback, useEffect, useRef, useState } from "react";
import { useSearchParams } from "react-router-dom";
import * as Dialog from "@radix-ui/react-dialog";
import { Eye, EyeOff, Search, SlidersHorizontal, X } from "lucide-react";
import { useApi } from "@/lib/api";
import { cat, slugify } from "@/lib/categories";
import { usePrefs } from "@/lib/store";
import { usePage } from "@/lib/page";
import { scrollToY } from "@/lib/fx";
import { EntityCard } from "@/components/EntityCard";
import { Credit, Empty, Notice, Pager, PlatformToggle } from "@/components/kit";
import { PageHead } from "@/components/Page";
import { CHEAT_UNLOCK_SOURCE } from "@/lib/cheatUnlocks";

const MIN = { media: "15rem", spec: "21rem", rows: "20rem", sets: "15rem", cheats: "21rem" };
const SKELETON = { cheats: "h-56" };
const NONE = [];


// Framer Motion keeps the outgoing screen mounted briefly. Read the actual browser
// route so an outgoing catalogue never writes its pending query to another page.
const browserRoute = () => {
  const { pathname, hash } = window.location;
  return process.env.REACT_APP_ROUTER_MODE === "hash"
    ? pathname + "#" + hash.slice(1).split(/[?#]/, 1)[0]
    : pathname;
};

export default function Catalog({ route }) {
  return route.path === "/guides" ? <GuidesIndex route={route} /> : <EntityCatalogue route={route} />;
}

function EntityCatalogue({ route }) {
  const category = route.entity;
  const c = cat(category);
  const vehicles = category === "vehicles";
  const textList = usesTextList(category);
  const gridClass = c.layout === "cheats" ? "grid-auto universal-cheat-grid" : "grid-auto vehicle-grid";
  const preset = route.preset || NONE;
  const locked = preset.map((f) => f.split(":")[0]);
  const primary = primaryCatalogueFacet(category,locked) || (c.dock && !locked.includes(c.dock) ? c.dock : c.facets.find(([key]) => !locked.includes(key))?.[0]);
  usePage(route.title, route.theme);
  const [params, setParams] = useSearchParams();
  const [prefs, setPrefs] = usePrefs();
  const { data: meta } = useApi("/meta");
  const [sheet, setSheet] = useState(false);
  const sheetFocus = useDialogReturnFocus();
  const top = useRef(null);
  const resultStatus = useRef(null);

  const q = (params.get("q") || "").trim().slice(0,120);
  const requestedSort = params.get("sort");
  const sort = ["name","-name",...(c.sorts||[]).map(([v])=>v)].includes(requestedSort) ? requestedSort : "default";
  const page = positiveInt(params.get("page"));
  const filters = canonicalFilters([],params.getAll("f")).filter(f=>!locked.includes(f.split(":")[0])&&c.facets.some(([key])=>key===f.split(":")[0]));
  const [draft, setDraft] = useState(q);
  useEffect(() => setDraft(q), [q]);

  const patch = useCallback((fn) => setParams((prev) => {
    const n = new URLSearchParams(prev);
    fn(n);
    return n;
  }, { replace: true }), [setParams]);
  const ownRoute = useRef(browserRoute());
  useEffect(() => {
    if (draft.trim().slice(0,120) === q) return undefined;
    const t = setTimeout(() => {
      if (browserRoute() !== ownRoute.current) return;
      patch((n) => {
        if (draft.trim()) n.set("q", draft.trim().slice(0,120));
        else n.delete("q");
        n.delete("page");
      });
    }, 280);
    return () => clearTimeout(t);
  }, [draft, patch, q]);

  const setFilter = (key, value, single) => patch((n) => {
    const tag = `${key}:${value}`;
    const all = n.getAll("f");
    const rest = all.filter((f) => (single ? !f.startsWith(`${key}:`) : f !== tag));
    n.delete("f");
    rest.forEach((f) => n.append("f", f));
    if (value != null && !all.includes(tag)) n.append("f", tag);
    n.delete("page");
  });
  const pickCategory = (value) => patch((n) => {
    const rest = n.getAll("f").filter(f => !f.startsWith(primary+":"));
    n.delete("f");
    rest.forEach(f => n.append("f", f));
    if (value) n.append("f", `${primary}:${value}`);
    n.delete("page");
  });
  const clear = () => { setDraft(""); patch((n) => { n.delete("f"); n.delete("q"); n.delete("page"); n.delete("sort"); }); };
  const onSort = (value) => patch((n) => {
    if (value === "default") n.delete("sort");
    else n.set("sort", value);
    n.delete("page");
  });
  const onPage = (p) => {
    // The pager is removed while the next data page loads. Move focus to
    // the persistent status before that happens so Tab starts at the cards.
    resultStatus.current?.focus({ preventScroll: true });
    patch((n) => (p > 1 ? n.set("page", String(p)) : n.delete("page")));
    scrollToY((top.current?.getBoundingClientRect().top || 0) + window.scrollY - 140);
  };

  const api = new URLSearchParams({ page: String(page), limit: "24", sort, spoilers: String(prefs.spoilers), facets: "true" });
  if (q) api.set("q", q);
  canonicalFilters(preset,filters).forEach((f) => api.append("f", f));
  if (c.layout === "cheats") api.set("full", "true");
  const { data,error,mutate } = useApi(`/catalog/${category}?${api}`);
  const totalPages=data?.pages;
  useEffect(()=>{if(totalPages&&page>totalPages)patch(n=>{if(totalPages===1)n.delete("page");else n.set("page",String(totalPages));});},[totalPages,page,patch]);
  const fresh = Array.isArray(data?.items) && (!data.items.length || data.items[0].category === category) ? {...data, items:uniqueEntries(data.items,category)} : null;
  const sourceMap = new Map((fresh?.items || []).filter(e => !e.masked && e.source?.url).map(e => [e.source.url, e.source]));
  if (c.layout === "cheats" && fresh?.items.length) sourceMap.set(CHEAT_UNLOCK_SOURCE, {name:"PowerPyx · unlock guide",url:CHEAT_UNLOCK_SOURCE});
  const imageCredits = textList ? [] : [...new Set((fresh?.items || []).filter(e => !e.masked && e.image && e.image_caption).map(e => e.image_caption))];

  const facetMeta = fresh?.facets || meta?.facets?.[category] || {};
  const selectedFor = key => filters.filter(f=>f.startsWith(key+":")).map(f=>f.slice(key.length+1));
  const optionsFor = key => facetOptions(facetMeta[key],selectedFor(key));
  const primaryOptions = primary ? optionsFor(primary) : NONE;
  const primarySelected = primary ? selectedFor(primary) : NONE;
  const showPrimary = primaryOptions.length > 1 || primarySelected.length > 0;
  const primaryLabel = c.facets.find(([key])=>key===primary)?.[1] || "Category";
  const facets = c.facets.filter(([key]) => !locked.includes(key) && (!showPrimary || key !== primary) && (optionsFor(key).length > 1 || selectedFor(key).length));
  const optionsCount = filters.filter(f => !showPrimary || !f.startsWith(primary+":")).length + (sort !== "default" ? 1 : 0);

  return (
    <>
      <div className={`wrap page-head${vehicles ? " vehicle-catalogue" : ""}`} data-testid="catalog-page">
        <PageHead route={route} count={route.count} />
        {route.note && <Notice status="unknown" className="mt-[calc(var(--u)*6)] max-w-[70rem]">{route.note}</Notice>}
        {c.partial && <Notice status="unknown" className="mt-[calc(var(--u)*6)] max-w-[70rem]">{c.partial}</Notice>}

        <div ref={top} className={`catalogue-nav${vehicles ? " vehicle-toolbar" : ""}`}>
          <label className="catalogue-nav__search">
            <span className="sr-only">Search {route.title}</span>
            <Search className="absolute left-[1.1rem] top-1/2 -translate-y-1/2 w-4 h-4 text-[var(--t-300)]" aria-hidden="true" />
            <input type="search" className="input !pl-11" value={draft} onChange={(e) => setDraft(e.target.value)} placeholder={`Search ${route.title.toLowerCase()}`} data-testid="catalog-search-input" />
          </label>
          {showPrimary && (
            <ChoicePicker label={`Browse ${route.title} by ${primaryLabel.toLowerCase()}`}
              value={primarySelected.length > 1 ? undefined : primarySelected[0] || ""}
              placeholder={`Choose ${primaryLabel.toLowerCase()}`}
              onChange={pickCategory} testId="catalog-category-select"
              options={[["","All categories"], ...primaryOptions.map(([value,n]) => [value,`${value} (${n.toLocaleString()})`])]} />
          )}
          {(
            <button type="button" className="btn btn--ghost" onClick={(event) => { sheetFocus.remember(event.currentTarget); setSheet(true); }} aria-haspopup="dialog" data-testid="catalog-filters-button">
              <SlidersHorizontal aria-hidden="true" /> {facets.length ? "Filter & sort" : "Sort"}{optionsCount > 0 && <span className="count" data-testid="catalog-filters-count">{optionsCount}</span>}
            </button>
          )}
          {c.spoilers && (
            <button type="button" className="btn btn--ghost" aria-pressed={prefs.spoilers} onClick={() => setPrefs({ spoilers: !prefs.spoilers })} data-testid="catalog-spoilers-toggle">
              {prefs.spoilers ? <Eye aria-hidden="true" /> : <EyeOff aria-hidden="true" />} {prefs.spoilers ? "Spoilers shown" : "Spoilers hidden"}
            </button>
          )}
          {c.layout === "cheats" && <PlatformToggle />}
        </div>

        {(filters.length > 0 || q || sort !== "default") && (
          <div className="flex flex-wrap items-center gap-2 mt-[calc(var(--u)*4)]" data-testid="catalog-active-filters">
            {filters.map((f) => {
              const [key, ...rest] = f.split(":");
              const value = rest.join(":");
              return (
                <button key={f} type="button" className="chip chip--on chip--wrapping" onClick={() => setFilter(key, value)} aria-label={`Remove filter ${value}`} data-testid={`active-filter-${key}-${slugify(value)}`}>
                  {value} <X aria-hidden="true" />
                </button>
              );
            })}
            {sort !== "default" && <button type="button" className="chip chip--on chip--wrapping" onClick={() => onSort("default")} aria-label="Reset sorting">Sorted <X aria-hidden="true" /></button>}
            <button type="button" className="chip" style={{ backgroundColor: "transparent" }} onClick={clear} data-testid="catalog-clear-filters">Clear all</button>
          </div>
        )}
        <h2 className="sm soft font-medium mt-[calc(var(--u)*5)] mb-[calc(var(--u)*4)]" ref={resultStatus} tabIndex={-1} aria-live="polite" data-testid="catalog-result-count">
          {fresh ? `${fresh.total.toLocaleString()} ${fresh.total === 1 ? "result" : "results"}` : "Loading…"}
          {q && c.spoilers && !prefs.spoilers ? " · entries hidden as spoilers are left out of search" : ""}
          {fresh?.pages > 1 && <span className="sr-only"> · Page {fresh.page} of {fresh.pages}</span>}
        </h2>

        {error && !fresh && <DataUnavailable retry={()=>mutate()} />}
        {!fresh && !error && (textList ? (
          <div className="text-catalogue" aria-hidden="true">
            {Array.from({ length: 5 }, (_, i) => <div key={i} className="skeleton h-24" />)}
          </div>
        ) : (
          <div className={gridClass} style={{ "--min": MIN[c.layout] }}>
            {Array.from({ length: 8 }, (_, i) => <div key={i} className={`skeleton ${c.layout === "cheats" ? SKELETON.cheats : "vehicle-skeleton"}`} />)}
          </div>
        ))}
        {fresh && fresh.total === 0 && (
          <Empty title="Nothing matches" action={<button type="button" className="btn mt-2" onClick={clear} data-testid="catalog-empty-clear">Clear search and filters</button>}>
            Nothing in {route.title} matches the current search and filters.
          </Empty>
        )}
        {fresh && fresh.total > 0 && (textList ? (
          <ul className="text-catalogue" role="list" aria-label={route.title} data-testid="catalog-text-list">
            {fresh.items.map((e) => <li key={e.slug}><EntityCard e={e} layout="text-list" /></li>)}
          </ul>
        ) : (
          <div className={route.entity === "news" ? "news-river" : gridClass} style={{ "--min": MIN[c.layout] }} data-testid="catalog-grid">
            {fresh.items.map((e) => <EntityCard key={e.slug} e={e} />)}
          </div>
        ))}
        {fresh && <Pager page={fresh.page} pages={fresh.pages} onPage={onPage} allowJump />}
        {(sourceMap.size > 0 || imageCredits.length > 0) && <details className="catalogue-sources mt-6"><summary className="xs mute cursor-pointer">{textList ? "Catalogue sources" : "Catalogue sources & image credits"}</summary><div className="flex flex-wrap gap-3 mt-2">{[...sourceMap.values()].map(source => <Credit key={source.url} source={source} />)}{imageCredits.map(credit => <span key={credit} className="xs mute">{credit}</span>)}</div></details>}
      </div>


      <Dialog.Root open={sheet} onOpenChange={setSheet}>
        <Dialog.Portal>
          <Dialog.Overlay className="scrim" />
          <Dialog.Content className="sheet" onCloseAutoFocus={sheetFocus.restore} aria-describedby={undefined} data-testid="catalog-filter-sheet">
            <div className="flex items-center justify-between mb-[calc(var(--u)*6)]">
              <Dialog.Title className="d3 m-0">{facets.length ? "Filter & sort" : "Sort"}</Dialog.Title>
              <Dialog.Close className="icon-btn" aria-label="Close filters" data-testid="filter-sheet-close"><X /></Dialog.Close>
            </div>
            <div className="mb-[calc(var(--u)*7)]">
              <ChoicePicker label={`Sort ${route.title}`} value={sort} onChange={onSort} testId="catalog-sort-select" showLabel
                options={[["default", "Featured order"], ["name", "Name A–Z"], ["-name", "Name Z–A"], ...(c.sorts || [])]} />
            </div>
            {facets.map(([key, label]) => (
              <fieldset key={key} className="mb-[calc(var(--u)*7)] p-0 m-0 border-0">
                <legend className="d4 mb-3 p-0">{label}</legend>
                <div className="flex flex-wrap gap-2 max-h-64 overflow-y-auto">
                  {optionsFor(key).map(([v, n]) => (
                    <button key={v} type="button" className="chip chip--wrapping" aria-pressed={filters.includes(`${key}:${v}`)} onClick={() => setFilter(key, v)} data-testid={`filter-${key}-${slugify(v)}`}>
                      {v} <span className="opacity-60 tabular-nums">{n}</span>
                    </button>
                  ))}
                </div>
              </fieldset>
            ))}
            <div className="sticky bottom-0 flex gap-3 pt-4 pb-1 bg-[var(--t-800)]">
              <button type="button" className="btn btn--ghost" onClick={clear} data-testid="filter-sheet-clear">Clear all</button>
              <Dialog.Close className="btn flex-1" data-testid="filter-sheet-apply">Show {fresh ? fresh.total.toLocaleString() : ""} results</Dialog.Close>
            </div>
          </Dialog.Content>
        </Dialog.Portal>
      </Dialog.Root>
    </>
  );
}
