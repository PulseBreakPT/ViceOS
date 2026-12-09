import { useManifest } from "@/lib/routes";
import { usePage } from "@/lib/page";
import { SectionHead } from "@/components/kit";
import { PageHead, RouteCard } from "@/components/Page";

export default function Hub({ route }) {
  usePage(route.title, route.theme);
  const m = useManifest();
  const sec = m.sectionById[route.section];
  const own = sec.hub === route.path ? sec.routes.filter((p) => p !== route.path) : route.children || [];
  const items = [...new Set([...own, ...(route.related || [])])].map((p) => m.byPath[p]).filter(Boolean);
  const live = items.filter((r) => r.status !== "sheet");
  const open = items.filter((r) => r.status === "sheet");
  const lead = live.filter((r) => r.count != null).slice(0, 4);
  const rest = live.filter((r) => !lead.includes(r));
  return (
    <div className="wrap page-head" data-testid="hub-page">
      <PageHead route={route} count={items.length} />
      <div className="grid-auto mt-[var(--space-block)]" style={{ "--min": "17rem" }} data-testid="hub-grid">
        {lead.map((r) => <RouteCard key={r.path} route={r} feature />)}
        {rest.map((r) => <RouteCard key={r.path} route={r} />)}
      </div>
      {open.length > 0 && (
        <section className="section" data-testid="hub-open-sheets">
          <SectionHead title="Awaiting sources" count={open.length} />
          <div className="grid-auto" style={{ "--min": "14rem" }}>
            {open.map((r) => <RouteCard key={r.path} route={r} small />)}
          </div>
        </section>
      )}
    </div>
  );
}
