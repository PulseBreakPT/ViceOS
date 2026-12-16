import { navigationModel } from "@/lib/navigation2.mjs";
import { routeMatchesWords } from "@/lib/siteIntelligence.mjs";
import { Link, useSearchParams } from "react-router-dom";
import { API, useApi } from "@/lib/api";
import { tid, useManifest } from "@/lib/routes";
import { usePage } from "@/lib/page";
import { Notice, SectionHead } from "@/components/kit";
import { LinkList, PageHead, Stat } from "@/components/Page";

const groupsForFilter=["map","garage","guides","progress","news","site"];
const REPORTS = ["route-manifest", "navigation-tree", "entity-relations", "route-coverage", "source-sitemap"];

export default function Coverage({ route }) {
  usePage(route.title, route.theme);
  const m = useManifest();
  const { data: cov } = useApi("/coverage");
  const [params,setParams]=useSearchParams();
  const query=(params.get("q")||"").slice(0,120);
  const requested=params.get("category");
  const category=groupsForFilter.includes(requested)?requested:null;
  const groups=navigationModel(m,true);
  const setFilter=(key,value,replace=false)=>setParams(previous=>{
    const next=new URLSearchParams(previous);
    if(value)next.set(key,value);else next.delete(key);
    return next;
  },{replace});
  const allowed=category?new Set(groups.filter(g=>g.id===category).flatMap(g=>[g.overview,...g.topics.flatMap(t=>t.routes)].filter(Boolean).map(r=>r.path))):null;
  const matches=r=>r&&(!allowed||allowed.has(r.path))&&routeMatchesWords(r,query);
  const total=m.routes.filter(matches).length;
  const pageLink=r=><li key={r.path}><Link to={r.path} className="hit nav2-index-link" data-sitemap-path={r.path} data-testid={`sitemap-link-${tid(r.path)}`}><span className="min-w-0"><span className="block font-medium">{r.title}</span>{r.spoiler&&<small className="nav2-spoiler">Spoilers</small>}</span></Link></li>;
  return (
    <div className="wrap page-head" data-testid="coverage-page">
      <PageHead route={route} count={m.routes.length} />
      <section className="section" aria-label="All pages" data-testid="navigation-index">
        <SectionHead title="All pages" count={m.routes.length} />
        <p className="body soft">Every registered page is listed here, grouped by the same categories as the main menu. Individual entries are accessible from their catalogues. Spoiler pages are marked.</p>
        <div className="flex flex-wrap items-center gap-3 mb-6">
          <label className="flex flex-col gap-1 min-w-0"><span className="sm">Find a page</span><input type="search" className="input" value={query} maxLength={120} onChange={e=>setFilter("q",e.target.value,true)} placeholder="Search pages…" data-testid="sitemap-search"/></label>
          {query&&<button type="button" className="chip" onClick={()=>setFilter("q","",true)}>Clear search</button>}
          <span className="sm soft" aria-live="polite">{total} of {m.routes.length} pages</span>
        </div>
        <nav className="flex flex-wrap gap-2 mb-6" aria-label="Filter by category"><button type="button" className="chip" aria-pressed={!category} onClick={()=>setFilter("category",null)}>All categories</button>{groups.map(g=><button type="button" className="chip" aria-pressed={category===g.id} key={g.id} onClick={()=>setFilter("category",g.id)}>{g.label}</button>)}</nav>
        {matches(m.byPath["/"])&&<ul className="list-none p-0 mb-4">{pageLink(m.byPath["/"])}</ul>}
        {groups.map(g=>{
          const topics=g.topics.map(t=>({...t,routes:t.routes.filter(matches)})).filter(t=>t.routes.length);
          const overview=matches(g.overview)?g.overview:null;
          if(!overview&&!topics.length)return null;
          return <section key={g.id} id={"directory-"+g.id} className="mt-8 nav2-directory-section" data-testid={`sitemap-section-${g.id}`}>
            <h2 className="d3 mb-4">{g.label}</h2>
            {overview&&<ul className="list-none p-0 mb-4">{pageLink(overview)}</ul>}
            {topics.map(t=><div key={t.id} className="mb-5">
              <h3 className="h3 mb-2">{t.label}</h3>
              <ul className="list-none m-0 p-0 grid gap-2 sm:grid-cols-2 xl:grid-cols-3">{t.routes.map(pageLink)}</ul>
            </div>)}
          </section>;
        })}
        {!total&&<p role="status" className="soft">No matching page. Try a shorter search or clear the filter.</p>}
      </section>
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


    </div>
  );
}
