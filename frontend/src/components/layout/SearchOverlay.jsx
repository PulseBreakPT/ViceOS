import { NAV_GROUPS, navLocation, quickLinks, recentPages } from "@/lib/navigation2.mjs";
import { rankedRouteSearch } from "@/lib/siteIntelligence.mjs";
import { TierBadge } from "@/components/TierBadge";
import { useEffect, useRef, useState } from "react";
import * as Dialog from "@radix-ui/react-dialog";
import { Link, useLocation } from "react-router-dom";
import { ArrowRight, CornerDownLeft, FileText, Search, Settings2, X } from "lucide-react";
import { useApi } from "@/lib/api";
import { cat, entityPath } from "@/lib/categories";
import { catalogPath, tid, useManifest } from "@/lib/routes";
import { useFavorites, useHistory, usePrefs, useStored } from "@/lib/store";
import { Credit } from "@/components/kit";

const NONE = [];

export const SearchOverlay = ({ open, onOpenChange, onCloseAutoFocus }) => {
  const [q, setQ] = useState("");
  const [term, setTerm] = useState("");
  const [scope,setScope]=useState("all");
  const [prefs, setPrefs] = usePrefs();
  const [recent, setRecent] = useStored("vi.recent", NONE);
  const { items: visited } = useHistory();
  const {favs}=useFavorites();
  const {pathname}=useLocation();
  const m = useManifest();
  const quick=quickLinks(m,visited,favs,pathname,prefs.spoilers);
  const recentVisits=recentPages(m,visited,pathname,prefs.spoilers,6);
  const box = useRef(null);
  useEffect(() => {
    const t = setTimeout(() => setTerm(q.trim().slice(0,120)), 220);
    return () => clearTimeout(t);
  }, [q]);
  const active = open && term.length >= 2;
  const { data, isLoading,error,mutate } = useApi(active ? `/search?q=${encodeURIComponent(term)}&spoilers=${prefs.spoilers}` : null);
  const results = active && data?.q?.trim().toLowerCase() === term.trim().toLowerCase() && Array.isArray(data.groups) ? data : null;
  const needle = term.toLowerCase();
  const showPages=scope==="all"||scope==="pages";
  const showEntries=scope==="all"||scope==="entries";
  const pages = active && m ? rankedRouteSearch(m.routes.map(r=>({...r,blurb:(r.blurb||"")+" "+(NAV_GROUPS.find(g=>g.id===navLocation(r)?.group)?.label||"")})),term,8,prefs.spoilers) : [];
  const commands = [
    [`Spoilers: ${prefs.spoilers ? "hide" : "show"}`, "spoilers", () => setPrefs({ spoilers: !prefs.spoilers })],
    [`Motion: turn ${prefs.motion ? "off" : "on"}`, "motion", () => setPrefs({ motion: !prefs.motion })],
    [`Controller glyphs: use ${prefs.platform === "ps5" ? "Xbox" : "PS5"}`, "platform", () => setPrefs({ platform: prefs.platform === "ps5" ? "xbox" : "ps5" })],
  ].filter(([label]) => active && label.toLowerCase().includes(needle.replace(/^>\s*/, "")));
  const done = () => {
    if (active) setRecent((r) => [term, ...r.filter((x) => x !== term)].slice(0, 6));
    onOpenChange(false);
  };
  const onKey = (e) => {
    if (e.key !== "ArrowDown" && e.key !== "ArrowUp") return;
    const hits = [...(box.current?.querySelectorAll("[data-hit]") || [])];
    if (!hits.length) return;
    e.preventDefault();
    const at = hits.indexOf(document.activeElement);
    const next = e.key === "ArrowDown" ? at + 1 : at - 1;
    if (next < 0) box.current.querySelector("input").focus();
    else hits[Math.min(next, hits.length - 1)].focus();
  };
  const empty = scope==="pages" ? active&&!pages.length&&!commands.length : results && (!showEntries||results.total===0) && (!showPages||(!pages.length&&!commands.length));

  return (
    <Dialog.Root open={open} onOpenChange={onOpenChange}>
      <Dialog.Portal>
        <Dialog.Content className="search" onCloseAutoFocus={onCloseAutoFocus} aria-describedby={undefined} data-testid="search-overlay">
          <div className="wrap pb-[calc(var(--u)*16)]" ref={box} onKeyDown={onKey}>
            <div className="menu__bar">
              <Dialog.Title className="d4 m-0">Universal search</Dialog.Title>
              <Dialog.Close className="icon-btn" aria-label="Close search" data-testid="search-close-button"><X /></Dialog.Close>
            </div>
            <label className="relative block">
              <span className="sr-only">Search the whole companion</span>
              <Search className="absolute left-[1.3em] top-1/2 -translate-y-1/2 w-[1.3em] h-[1.3em] text-[var(--accent-1)]" aria-hidden="true" />
              <input autoFocus type="search" className="search__input" value={q} maxLength={120} onChange={(e) => {setQ(e.target.value);if(!e.target.value.trim())setScope("all");}} placeholder="Pages, vehicles, weapons, missions, places…" data-testid="search-input" />
              {q && <button type="button" className="nav3-search-clear icon-btn icon-btn--sm" aria-label="Clear search" onClick={()=>{setQ("");setTerm("");setScope("all");box.current?.querySelector("input")?.focus();}}><X /></button>}
            </label>
            <p className="search-keys xs mute mt-3 mb-0 flex flex-wrap items-center gap-x-4 gap-y-1">
              <span>↑ ↓ to move</span><span className="inline-flex items-center gap-1"><CornerDownLeft className="w-3 h-3" aria-hidden="true" /> to open</span><span>Esc to close</span><span>/ or Ctrl K to search from any page</span>
            </p>

            {active && <nav className="nav3-search-scopes" aria-label="Search scope">{[["all","All results"],["pages","Pages"],["entries","Database"]].map(([key,label])=><button type="button" key={key} className="chip" aria-pressed={scope===key} onClick={()=>setScope(key)} data-testid={`search-scope-${key}`}>{label}</button>)}</nav>}
            {!active && m && (
              <div className="grid gap-[calc(var(--u)*8)] mt-[calc(var(--u)*8)]">
                {recent.length > 0 && (
                  <div>
                    <p className="d4 mb-3">Recent searches</p>
                    <div className="flex flex-wrap gap-2">
                      {recent.map((r) => <button key={r} type="button" className="chip chip--wrapping" onClick={() => setQ(r)} data-testid={`search-recent-${r.replace(/[^a-z0-9]+/gi, "-").toLowerCase()}`}>{r}</button>)}
                      <button type="button" className="chip" style={{ backgroundColor: "transparent" }} onClick={() => setRecent(NONE)} data-testid="search-recent-clear">Clear</button>
                    </div>
                  </div>
                )}
                {recentVisits.length > 0 && (
                  <div data-testid="search-visited">
                    <p className="d4 mb-3">Recently viewed</p>
                    <div className="flex flex-wrap gap-2">
                      {recentVisits.map((v) => <Link key={v.path} to={v.path} className="chip" data-hit onClick={done} data-testid={`search-visited-${tid(v.path)}`}>{v.title}<TierBadge path={v.path} /></Link>)}
                    </div>
                  </div>
                )}
                <div>
                  <p className="d4 mb-3">Jump to</p>
                  <div className="flex flex-wrap gap-2">
                    {quick.map((r) => <Link key={r.path} to={r.path} className="chip" data-hit onClick={done} data-testid={`search-quick-${tid(r.path)}`}>{r.title}</Link>)}
                  </div>
                </div>
                <p className="xs mute m-0">Type at least two characters. {prefs.spoilers ? "Spoilers are shown." : "Entries flagged as spoilers stay out of results until you switch Spoilers on."}</p>
              </div>
            )}

            {showPages && (pages.length > 0 || commands.length > 0) && (
              <div className="grid-auto mt-[calc(var(--u)*8)]" style={{ "--min": "21rem", alignItems: "start" }}>
                {pages.length > 0 && (
                  <section data-testid="search-group-pages">
                    <h3 className="h3 flex items-center gap-2 mb-3">Pages<span className="count">{pages.length}</span></h3>
                    <div className="grid gap-2">
                      {pages.map((r) => (
                        <Link key={r.path} to={r.path} onClick={done} className="hit" data-hit data-testid={`search-page-${tid(r.path)}`}>
                          <FileText aria-hidden="true" />
                          <span className="min-w-0"><span className="block truncate font-medium">{r.title}</span><span className="xs mute block truncate">{NAV_GROUPS.find(g=>g.id===navLocation(r)?.group)?.label || m.sectionById[r.section]?.label || r.section}{r.status === "sheet" ? " · open sheet" : ""}</span></span>
                        </Link>
                      ))}
                    </div>
                  </section>
                )}
                {commands.length > 0 && (
                  <section data-testid="search-group-commands">
                    <h3 className="h3 mb-3">Commands</h3>
                    <div className="grid gap-2">
                      {commands.map(([label, id, run]) => (
                        <button key={id} type="button" className="hit border-0 text-left cursor-pointer text-white" data-hit onClick={run} data-testid={`search-command-${id}`}><Settings2 aria-hidden="true" /><span className="font-medium">{label}</span></button>
                      ))}
                    </div>
                  </section>
                )}
              </div>
            )}
            {showEntries && active && error && <p className="sm soft mt-4" role="alert">Database search unavailable. <button className="chip" onClick={()=>mutate()}>Retry</button></p>}
            {showEntries && active && !results && isLoading && !error && <p className="soft mt-[calc(var(--u)*10)]" data-testid="search-loading">Searching…</p>}
            {empty && <p className="lead mt-[calc(var(--u)*10)] [overflow-wrap:anywhere]" data-testid="search-empty">Nothing in the companion matches “{term}”.</p>}
            {showEntries && results && results.total > 0 && (
              <div className="mt-[calc(var(--u)*8)]" data-testid="search-results">
                <p className="sm soft mb-[calc(var(--u)*5)]" data-testid="search-total">{results.total >= 600 ? "600+" : results.total} database entries</p>
                <div className="grid-auto" style={{ "--min": "21rem", alignItems: "start" }}>
                  {results.groups.map((g) => {
                    const c = cat(g.category);
                    const Icon = c.icon;
                    return (
                      <section key={g.category} data-testid={`search-group-${g.category}`}>
                        <div className="flex items-center justify-between gap-3 mb-3">
                          <h3 className="h3 flex items-center gap-2">{c.label}<span className="count">{g.total}</span></h3>
                          <Link to={`${catalogPath(g.category)}?q=${encodeURIComponent(term)}`} onClick={done} className="icon-btn icon-btn--sm" aria-label={`See all ${c.label} matching ${term}`} data-testid={`search-see-all-${g.category}`}><ArrowRight /></Link>
                        </div>
                        <div className="grid gap-2">
                          {g.items.map((e) => (
                            <div key={e.slug} className="grid gap-1">
                              <Link to={entityPath(e)} onClick={done} className="hit" data-hit data-testid={`search-hit-${e.category}-${e.slug}`}>
                              <Icon aria-hidden="true" />
                              <span className="min-w-0">
                                <span className="block truncate font-medium">{e.name}</span>
                                {e.subtitle && <span className="xs mute block truncate">{e.subtitle}</span>}
                              </span>
                              <TierBadge entity={e} />
                              </Link>
                              {e.source?.name === "GTA Town" && <div className="px-3"><Credit source={e.source} /></div>}
                            </div>
                          ))}
                        </div>
                      </section>
                    );
                  })}
                </div>
              </div>
            )}
          </div>
        </Dialog.Content>
      </Dialog.Portal>
    </Dialog.Root>
  );
};
