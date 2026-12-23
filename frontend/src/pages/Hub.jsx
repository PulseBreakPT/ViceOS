import { useState } from "react";
import { usePrefs } from "@/lib/store";
import { Link } from "react-router-dom";
import { ChevronRight, Search } from "lucide-react";
import "@/catalogue-navigation.css";
import { hubUsesList, uniqueLinks } from "@/lib/adaptiveContent.mjs";
import { CATS, SECTION_ICONS, TEMPLATE_ICONS } from "@/lib/categories";
import { tid, useManifest } from "@/lib/routes";
import { usePage } from "@/lib/page";
import { SectionHead, Status } from "@/components/kit";
import { PageHead, RouteCard } from "@/components/Page";

export default function Hub({ route }) {
  usePage(route.title, route.theme);
  const m = useManifest();
  const [prefs]=usePrefs();
  const [query,setQuery]=useState("");
  const sec = m?.sectionById[route.section];
  const own = sec?.hub === route.path ? sec.routes.filter((p) => p !== route.path) : route.children || [];
  const items = uniqueLinks([...own, ...(route.related || [])]).filter(p=>p!==route.path).map((p) => m?.byPath[p]).filter(r=>r&&(prefs.spoilers||!r.spoiler));
  const live = items.filter((r) => r.status !== "sheet");
  const open = items.filter((r) => r.status === "sheet");
  const lead = live.filter((r) => r.count != null).slice(0, 4);
  const rest = live.filter((r) => !lead.includes(r));
  if (hubUsesList(route)) {
    const isTools = route.path === "/tools";
    const searchLabel = isTools ? "Search tools" : `Search ${route.title}`;
    const term = query.trim().toLowerCase();
    const matching = rows => rows.filter(r => !term || `${r.title} ${r.blurb || ""}`.toLowerCase().includes(term));
    const visibleLive = matching([...lead, ...rest]);
    const visibleOpen = matching(open);
    const rows = (items, title, testId) => (
      <ul className="text-catalogue plain-hub-list hub-tiles" role="list" aria-label={title} data-testid={testId}>
        {items.map((r) => {
          const Icon = CATS[r.entity]?.icon || TEMPLATE_ICONS[r.template] || SECTION_ICONS[r.section];
          return <li key={r.path}>
          <Link to={r.path} className="adaptive-route-row hub-tile" data-testid={`route-card-${tid(r.path)}`}>
            {Icon && <Icon className="hub-tile__icon" aria-hidden="true" />}
            <div className="text-catalogue-row__text">
              <h3 className="vehicle-card__title">{r.title}</h3>
              {r.blurb && <p className="sm soft m-0">{r.blurb}</p>}
              {r.status === "sheet" && <div><Status value="unknown" label="Awaiting sources" /></div>}
            </div>
            <span className="text-catalogue-row__actions">
              {r.count != null && <span className="count tabular-nums">{r.count.toLocaleString()}</span>}
              <ChevronRight className="text-catalogue-row__chevron" aria-hidden="true" />
            </span>
          </Link>
        </li>;
        })}
      </ul>
    );
    return (
      <div className="wrap page-head" data-testid="hub-page">
        <PageHead route={route} count={items.length} />
        <div className="catalogue-nav"><label className="catalogue-nav__search"><span className="sr-only">{searchLabel}</span><Search className="absolute left-[1.1rem] top-1/2 -translate-y-1/2 w-4 h-4 text-[var(--t-300)]" aria-hidden="true" /><input className="input !pl-11" type="search" value={query} onChange={e=>setQuery(e.target.value)} placeholder={searchLabel} data-testid={isTools ? "tools-search-input" : "hub-search-input"} /></label>{term && <button className="chip" onClick={()=>setQuery("")}>Clear search</button>}</div>
        <p className="sm soft mt-4" aria-live="polite">{visibleLive.length+visibleOpen.length} results</p>
        <div className="mt-[var(--space-block)]">{rows(visibleLive, route.title, isTools ? "hub-tools-list" : "hub-route-list")}</div>
        {!visibleLive.length && !visibleOpen.length && <p className="soft">No results match your search.</p>}
        {visibleOpen.length > 0 && <section className="section" data-testid="hub-open-sheets">
          <SectionHead title="Open sheets" count={visibleOpen.length} />
          <p className="sm soft max-w-[64ch] -mt-2 mb-[calc(var(--u)*5)]">These pages have their structure in place. Facts are added only when a licensed source exists, so nothing here is guessed.</p>
          {rows(visibleOpen, "Open sheets", "hub-tools-open-list")}
        </section>}
      </div>
    );
  }
  return (
    <div className="wrap page-head" data-testid="hub-page">
      <PageHead route={route} count={items.length} />
      <div className="mt-[var(--space-block)]" data-testid="hub-grid">
        {lead.length > 0 && <div className="hub-lead">{lead.map((r) => <RouteCard key={r.path} route={r} feature />)}</div>}
        {rest.length > 0 && <div className={`hub-rest${route.path === "/play" ? " arcade" : ""}`}>{rest.map((r) => <RouteCard key={r.path} route={r} />)}</div>}
      </div>
      {open.length > 0 && (
        <section className="section" data-testid="hub-open-sheets">
          <SectionHead title="Open sheets" count={open.length} />
          <p className="sm soft max-w-[64ch] -mt-2 mb-[calc(var(--u)*5)]">These pages have their structure in place. Facts are added only when a licensed source exists, so nothing here is guessed.</p>
          <div className="grid-auto" style={{ "--min": "14rem" }}>
            {open.map((r) => <RouteCard key={r.path} route={r} small />)}
          </div>
        </section>
      )}
    </div>
  );
}
