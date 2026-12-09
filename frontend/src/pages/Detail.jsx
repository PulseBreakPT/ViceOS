import { Link } from "react-router-dom";
import { Eye, MapPin } from "lucide-react";
import { fmtDate, useApi } from "@/lib/api";
import { cat, mapPath } from "@/lib/categories";
import { catalogPath, crumbsFor } from "@/lib/routes";
import { usePrefs } from "@/lib/store";
import { usePage } from "@/lib/page";
import { blockFor } from "@/components/DetailBlocks";
import { RecordMetrics, RecordNav, RecordSections, RecordSource } from "@/components/Record";
import { EntityCard } from "@/components/EntityCard";
import { Bars, CompareButton, Credit, Crumbs, Empty, FavButton, Notice, Rail, ShareButton, Status } from "@/components/kit";

const SOURCE_TEXT = {
  official: "Text and images on this page come from Rockstar Games' public Grand Theft Auto VI website.",
  community: "Community-sourced data. It reflects what players have documented and can be corrected over time.",
};

const eyebrowFor = (e, c) => {
  if (e.category === "characters") return ["Character", e.facets.region].filter(Boolean).join(" · ");
  if (e.category === "news") return `News · ${fmtDate(e.subtitle)}`;
  if (e.category === "locations") return e.subtitle;
  return [c.one, e.subtitle].filter(Boolean).join(" · ");
};

export default function Detail({ route, category, slug, dynamic }) {
  const c = cat(category);
  const [prefs, setPrefs] = usePrefs();
  const { data, error } = useApi(`/catalog/${category}/${encodeURIComponent(slug)}?spoilers=${prefs.spoilers}`);
  const e = data?.entity?.slug === slug && data.entity.category === category ? data.entity : null;
  usePage(e ? (dynamic ? e.name : route.title) : null, e?.extra?.theme || route.theme);
  const home = dynamic ? route.path : catalogPath(category);

  if (!e && error) {
    return (
      <div className="wrap page-head pb-24" data-testid="detail-not-found">
        <Empty title="Entry not found" action={<Link to={home} className="btn mt-2" data-testid="detail-back-link">Back to {dynamic ? route.title : c.label}</Link>}>
          This entry is not in the database. It may have been renamed or removed by its source.
        </Empty>
      </div>
    );
  }
  if (!e) {
    return (
      <div className="wrap page-head pb-24" data-testid="detail-loading">
        <div className="skeleton h-[calc(var(--u)*30)] max-w-[70%]" />
        <div className="skeleton h-[44vh] mt-8" />
      </div>
    );
  }

  const size = e.name.length <= 14 ? "d1" : e.name.length <= 30 ? "d2" : "d3";
  const lead = e.category === "characters" ? e.subtitle : e.category === "news" ? null : e.summary;
  const block = blockFor(e);
  const rec = data.record;
  const hasStats = c.stats && Object.keys(e.stats || {}).length > 0;
  const facets = Object.entries(e.facets || {}).filter(([k, v]) => v && c.facets.some(([key]) => key === k));
  const related = (data.related || []).filter((r) => !r.masked).slice(0, 8);
  const links = data.links || [];
  const areas = data.areas || [];

  const specs = (hasStats || e.fields?.length > 0) && (
    <>
      {hasStats && (
        <div className="card p-[calc(var(--u)*5)]" data-testid="detail-stats">
          <h2 className="h3 mb-4">In-game stats</h2>
          <Bars stats={e.stats} defs={c.stats} />
          <p className="xs mute mt-4 mb-0">Stat bars use the game's 0 to 10 scale.</p>
        </div>
      )}
      {e.fields?.length > 0 && (
        <dl className={`grid gap-2 m-0 ${block ? "" : "sm:grid-cols-2"}`} data-testid="detail-fields">
          {e.fields.map(([k, v]) => <div key={k} className="field sm"><dt>{k}</dt><dd>{v}</dd></div>)}
        </dl>
      )}
    </>
  );
  const meta = (
    <>
      {facets.length > 0 && (
        <div className="flex flex-wrap gap-2" data-testid="detail-facets">
          {facets.map(([k, v]) => (
            <Link key={k} to={`${catalogPath(category)}?f=${encodeURIComponent(`${k}:${v}`)}`} className="chip" data-testid={`detail-facet-${k}`}>{v}</Link>
          ))}
        </div>
      )}
      {links.length > 0 && (
        <div className="grid gap-2" data-testid="detail-links">
          {links.map((l) => (
            <Link key={`${l.category}-${l.slug}`} to={`${catalogPath(l.category)}/${l.slug}`} className="hit justify-between" data-testid={`detail-link-${l.category}-${l.slug}`}>
              <span className="xs mute">{l.label}</span><span className="font-medium text-white truncate">{l.name}</span>
            </Link>
          ))}
        </div>
      )}
      {areas.length > 0 && (
        <div className="card p-[calc(var(--u)*5)] gap-3" data-testid="detail-areas">
          <h2 className="h3">In this area</h2>
          <div className="flex flex-wrap gap-2">
            {areas.map((a) => (
              <Link key={a.category} to={`${catalogPath(a.category)}?f=${encodeURIComponent(`area:${a.area}`)}`} className="chip" data-testid={`detail-area-${a.category}`}>{cat(a.category).label} <span className="opacity-60 tabular-nums">{a.count}</span></Link>
            ))}
          </div>
        </div>
      )}
      <RecordSource rec={rec} />
      <div className="card p-[calc(var(--u)*5)] gap-3" data-testid="detail-source">
        <Status value={e.status} testid="detail-status" />
        <p className="sm soft m-0">{SOURCE_TEXT[e.status] || SOURCE_TEXT.community}</p>
        <Credit source={e.source} />
        {e.image && e.status !== "official" && <span className="xs mute">Images © Rockstar Games</span>}
      </div>
    </>
  );

  const lane = (block || specs || rec) && <>{block || specs}<RecordSections rec={rec} /></>;

  return (
    <article data-testid="detail-page">
      <header className="wrap page-head head">
        <Crumbs items={dynamic ? [...crumbsFor(route, true), [e.name]] : crumbsFor(route)} />
        <p className="d4 mt-[calc(var(--u)*7)]" data-testid="detail-eyebrow">{eyebrowFor(e, c)}</p>
        <h1 className={`${size} mt-[calc(var(--u)*3)] max-w-[18ch]`} data-testid="detail-title">{e.name}</h1>
        {lead && <p className="lead mt-[calc(var(--u)*6)] max-w-[30ch]" data-testid="detail-lead">{lead}</p>}
        <div className="flex flex-wrap items-center gap-3 mt-[calc(var(--u)*8)]">
          {!e.masked && <FavButton entity={e} size="md" />}
          <ShareButton />
          {hasStats && <CompareButton entity={e} full />}
          {e.map && <Link to={mapPath(e.map)} className="btn btn--ghost btn--sm" data-testid="detail-map-link"><MapPin aria-hidden="true" /> Show on map</Link>}
        </div>
        <RecordMetrics rec={rec} />
        <RecordNav rec={rec} />
        {e.masked && (
          <Notice status="unknown" className="mt-[calc(var(--u)*8)] max-w-[60rem]"
            action={<button type="button" className="btn btn--sm" onClick={() => setPrefs({ spoilers: true })} data-testid="detail-reveal-spoilers"><Eye aria-hidden="true" /> Reveal spoilers</button>}>
            This entry is hidden because its source flags it as a spoiler. Revealing switches spoilers on across the whole companion.
          </Notice>
        )}
      </header>

      {lane ? (
        <div className="wrap grid gap-[var(--space-block)] lg:grid-cols-[minmax(0,7fr)_minmax(0,4fr)] mt-[var(--space-block)]">
          <div className="min-w-0 grid gap-[calc(var(--u)*3)] content-start">{lane}</div>
          <aside className="grid gap-[calc(var(--u)*3)] content-start lg:sticky lg:top-[calc(var(--header-h)+var(--u)*2)] self-start">{block && specs}{meta}</aside>
        </div>
      ) : (
        <div className="wrap mt-[var(--space-block)]"><div className="grid gap-[calc(var(--u)*3)] content-start max-w-[64rem]">{meta}</div></div>
      )}

      {related.length > 0 && (
        <section className="section">
          <Rail title={`More ${c.label.toLowerCase()}`} to={catalogPath(category)} id="detail-related" style={c.layout === "media" ? undefined : { "--col-lg": "31.6%" }}>
            {related.map((r) => <EntityCard key={r.slug} e={r} />)}
          </Rail>
        </section>
      )}
    </article>
  );
}
