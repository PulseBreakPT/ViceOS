import { useManifest } from "@/lib/routes";
import { usePage } from "@/lib/page";
import { Reveal, SectionHead } from "@/components/kit";
import { PageHead, RouteCard } from "@/components/Page";

export default function Hub({ route }) {
  usePage(route.title, route.theme);
  const m = useManifest();
  const sec = m.sectionById[route.section];
  const own = sec.hub === route.path ? sec.routes.filter((p) => p !== route.path) : route.children || [];
  const items = [...new Set([...own, ...(route.related || [])])].map((p) => m.byPath[p]).filter(Boolean);
  const live = items.filter((r) => r.status !== "sheet");
  const open = items.filter((r) => r.status === "sheet");
  return (
    <div className="wrap page-head" data-testid="hub-page">
      <PageHead route={route} count={items.length} />
      <div className="grid-auto mt-[calc(var(--u)*12)]" style={{ "--min": "17rem" }} data-testid="hub-grid">
        {live.map((r, i) => <Reveal key={r.path} delay={(i % 4) * 0.04}><RouteCard route={r} /></Reveal>)}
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
