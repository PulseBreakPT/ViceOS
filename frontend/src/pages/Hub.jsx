import { usePrefs } from "@/lib/store";
import { Link } from "react-router-dom";
import { ChevronRight } from "lucide-react";
import { usesTextHub } from "@/lib/cataloguePresentation.mjs";
import { tid, useManifest } from "@/lib/routes";
import { usePage } from "@/lib/page";
import { SectionHead, Status } from "@/components/kit";
import { PageHead, RouteCard } from "@/components/Page";

export default function Hub({ route }) {
  usePage(route.title, route.theme);
  const m = useManifest();
  const [prefs]=usePrefs();
  const sec = m?.sectionById[route.section];
  const own = sec?.hub === route.path ? sec.routes.filter((p) => p !== route.path) : route.children || [];
  const items = [...new Set([...own, ...(route.related || [])])].filter(p=>p!==route.path).map((p) => m?.byPath[p]).filter(r=>r&&(prefs.spoilers||!r.spoiler));
  const live = items.filter((r) => r.status !== "sheet");
  const open = items.filter((r) => r.status === "sheet");
  const lead = live.filter((r) => r.count != null).slice(0, 4);
  const rest = live.filter((r) => !lead.includes(r));
  if (usesTextHub(route.path)) {
    const rows = (items, title, testId) => (
      <ul className="text-catalogue" role="list" aria-label={title} data-testid={testId}>
        {items.map((r) => <li key={r.path}>
          <Link to={r.path} className="card card--hover text-catalogue-row text-tool-link" data-testid={`route-card-${tid(r.path)}`}>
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
        </li>)}
      </ul>
    );
    return (
      <div className="wrap page-head" data-testid="hub-page">
        <PageHead route={route} count={items.length} />
        <div className="mt-[var(--space-block)]">{rows([...lead, ...rest], "Tools", "hub-tools-list")}</div>
        {open.length > 0 && <section className="section" data-testid="hub-open-sheets">
          <SectionHead title="Open sheets" count={open.length} />
          <p className="sm soft max-w-[64ch] -mt-2 mb-[calc(var(--u)*5)]">These pages have their structure in place. Facts are added only when a licensed source exists, so nothing here is guessed.</p>
          {rows(open, "Open sheets", "hub-tools-open-list")}
        </section>}
      </div>
    );
  }
  return (
    <div className="wrap page-head" data-testid="hub-page">
      <PageHead route={route} count={items.length} />
      <div className="grid-auto mt-[var(--space-block)]" style={{ "--min": "17rem" }} data-testid="hub-grid">
        {lead.map((r) => <RouteCard key={r.path} route={r} feature />)}
        {rest.map((r) => <RouteCard key={r.path} route={r} />)}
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
