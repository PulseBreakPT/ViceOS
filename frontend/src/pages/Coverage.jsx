import { Link } from "react-router-dom";
import { API, useApi } from "@/lib/api";
import { tid, useManifest } from "@/lib/routes";
import { usePage } from "@/lib/page";
import { Notice, SectionHead, Status } from "@/components/kit";
import { LinkList, PageHead, Stat } from "@/components/Page";

const REPORTS = ["route-manifest", "navigation-tree", "entity-relations", "route-coverage", "source-sitemap"];

export default function Coverage({ route }) {
  usePage(route.title, route.theme);
  const m = useManifest();
  const { data: cov } = useApi("/coverage");
  return (
    <div className="wrap page-head" data-testid="coverage-page">
      <PageHead route={route} count={m.routes.length} />
      {cov ? (
        <>
          <div className="grid-auto mt-[calc(var(--u)*10)]" style={{ "--min": "14rem" }} data-testid="coverage-stats">
            <Stat id="coverage-local" label="Pages in this companion" value={cov.local_routes.total} sub={`${cov.local_routes.live} live · ${cov.local_routes.sheet} open sheets`} />
            <Stat id="coverage-patterns" label="Dynamic entry routes" value={cov.local_routes.entity_patterns} sub="Route patterns for individual entries" />
            <Stat id="coverage-discovered" label="Reference URLs discovered" value={cov.discovered.toLocaleString()} sub="From the public reference sitemap" />
            <Stat id="coverage-mapped" label="Mapped to a route here" value={`${((cov.mapped / cov.discovered) * 100).toFixed(1)}%`} sub={`${cov.summary.exact} exact · ${cov.summary.pattern.toLocaleString()} pattern · ${cov.summary.parent} parent`} />
          </div>
          <Notice status="community" className="mt-[calc(var(--u)*6)] max-w-[80rem]">{cov.note} Only URL structure is compared: text from the reference site is not copied.</Notice>
          <section className="section" data-testid="coverage-sections">
            <SectionHead title="Reference coverage by area" count={cov.by_section.length} />
            <div className="grid gap-2 max-w-[64rem]">
              {cov.by_section.slice(0, 30).map((s) => (
                <div key={s.section} className="field sm" data-testid={`coverage-row-${tid(`/${s.section}`)}`}>
                  <dt className="!max-w-none">/{s.section}</dt>
                  <dd className="tabular-nums">{s.discovered.toLocaleString()} URLs · {s.live.toLocaleString()} live · {s.sheet.toLocaleString()} sheet{s.unmapped ? ` · ${s.unmapped} unmapped` : ""}</dd>
                </div>
              ))}
            </div>
          </section>
        </>
      ) : <div className="skeleton h-48 mt-[calc(var(--u)*10)]" />}

      <section className="section" data-testid="coverage-reports">
        <SectionHead title="Machine-readable reports" count={REPORTS.length + 1} />
        <LinkList id="report" links={[...REPORTS.map((n) => [`${n}.json`, `api:/reports/${n}`]), ["sitemap.xml", "api:/sitemap.xml"]]} />
        <p className="xs mute mt-3">Generated from the same route registry that builds the menus and breadcrumbs. API base: {API}</p>
      </section>

      {m.sections.map((s) => (
        <section key={s.id} className="section" data-testid={`sitemap-section-${s.id}`}>
          <SectionHead title={s.label} count={s.routes.length} to={s.hub} id={`sitemap-${s.id}`} />
          <ul className="list-none m-0 p-0 grid gap-2 sm:grid-cols-2 xl:grid-cols-3">
            {s.routes.map((p) => {
              const r = m.byPath[p];
              return (
                <li key={p}>
                  <Link to={p} className="hit justify-between" data-testid={`sitemap-link-${tid(p)}`}>
                    <span className="min-w-0"><span className="block truncate font-medium text-white">{r.title}</span><span className="xs mute block truncate">{p}</span></span>
                    {r.status === "sheet" ? <Status value="unknown" label="Sheet" /> : r.count != null ? <span className="count">{r.count.toLocaleString()}</span> : null}
                  </Link>
                </li>
              );
            })}
          </ul>
        </section>
      ))}
    </div>
  );
}
