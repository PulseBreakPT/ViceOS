import { navigationModel, homeNavigationLinks, recentPages } from "@/lib/navigation2.mjs";
import { useHistory, usePrefs } from "@/lib/store";
import { routeBannerArt, officialSrcSet, homeCardArt, entityCardImage } from "@/lib/officialMedia";
import { ReferenceLink } from "@/components/PublisherSources";
import { useState } from "react";
import { Link } from "react-router-dom";
import { ArrowRight, ChevronDown, BarChart3, Compass, Dices, Heart, ListChecks, Scale, Vault } from "lucide-react";
import { fmtDate, rs, useApi } from "@/lib/api";
import { CATS, SECTION_ICONS } from "@/lib/categories";
import { catalogPath, tid, useManifest } from "@/lib/routes";
import { usePage } from "@/lib/page";
import { StationButton } from "@/lib/audio";
import { EntityCard } from "@/components/EntityCard";
import { CountUp, Img, Rail, Reveal, SectionHead } from "@/components/kit";

const GROUPS = ["Database", "World", "Story", "Guides", "Media"];
const featuredWithArt = (items, limit) => [...items].sort((a, b) => Number(Boolean(entityCardImage(b))) - Number(Boolean(entityCardImage(a)))).slice(0, limit);
const TOOLS = [
  ["/gta6-statistics", BarChart3, "GTA6 statistics", "Explore game-wide counts, catalogue estimates and technical assets."],
  ["/garage/compare", Scale, "Compare", "Put two or three vehicles or weapons side by side, stat by stat."],
  ["/play", Dices, "Daily Games", "Eight quick games drawn from the database. Scores stay on this device."],
  ["/track", ListChecks, "100% Checklist", "Tick off missions, trophies, challenges and collectible pins."],
  ["/robberies/planner", Vault, "Heist Planner", "Pick targets and see the combined take and the security you will face."],
  ["/collectibles/tour", Compass, "Route Planner", "A short route through every collectible pin you have not found yet."],
  ["/favorites", Heart, "Favorites", "Everything you have saved, in one place, without an account."],
];

const Hero = ({ off, meta }) => {
  const homeArt = routeBannerArt({path: "/"});
  const total = Object.values(meta.counts).reduce((a, b) => a + b, 0);
  const out = new Date(`${off.home.release}T00:00:00Z`) <= new Date();
  return (
    <section className="premiere" data-testid="home-hero">
      <div className="premiere__stage">
        {homeArt ? <picture data-testid="home-hero-art">
          <img src={rs(homeArt, 1024)} sizes="100vw" srcSet={officialSrcSet(homeArt) || undefined}
            alt="Grand Theft Auto VI cover art with Jason and Lucia" fetchPriority="high" />
        </picture> : <div className="premiere__brand" data-testid="home-hero-art" aria-hidden="true">VICEOS</div>}
        <div className="premiere__bar" data-testid="home-hero-copy">
          <div>
            <h1>Welcome to Leonida</h1>
            <p>Unofficial GTA VI companion</p>
          </div>
          <Link to="/map" className="btn" data-testid="hero-map-cta">Open Map <ArrowRight className="nudge" /></Link>
          <div className="premiere__platforms" data-testid="home-release-info">
            <strong>{off.home.platforms.join("  /  ")}</strong>
            <p>{out ? "Released" : "Coming"} {fmtDate(off.home.release)}</p>
          </div>
        </div>
        <button type="button" className="premiere__next" aria-label="Explore Leonida"
          onClick={() => document.getElementById("leonida-guide")?.scrollIntoView({ block: "start" })}>
          <ChevronDown aria-hidden="true" />
        </button>
      </div>
      <div className="wrap premiere__guide" id="leonida-guide">
        <h2 className="d2">Explore Vice City</h2>
        <p className="soft" data-testid="home-hero-lead">Find places on the map, compare vehicles and track collectibles.</p>
        <div className="home-actions">
          <button type="button" className="btn" aria-haspopup="dialog" onClick={()=>document.querySelector('[data-testid="header-search-button"]')?.click()}>Search ViceOS</button>
          <Link to="/guides" className="btn btn--ghost">Guides</Link>
          <Link to="/track" className="btn btn--ghost">100% checklist</Link>
          <Link to="/garage/vehicles" className="btn" data-testid="hero-database-cta">Browse vehicles</Link>
          <Link to="/gta6-statistics" className="btn" data-testid="hero-statistics-cta">GTA6 statistics</Link>
        </div>
        <p className="sm mute">{total.toLocaleString()} entries · {meta.pins.toLocaleString()} map pins</p>
        <ReferenceLink href="https://www.rockstargames.com/VI/" data-testid="home-hero-photo-source">{homeArt ? "Cover art © Rockstar Games" : "Official GTA VI artwork · Rockstar Games"}</ReferenceLink>
      </div>
    </section>
  );
};

const Features = () => (
  <nav className="wrap section story-tiles" aria-label="Explore Grand Theft Auto VI">
    {[
      ["/media", "Browse", "Media", "media"],
      ["/more/characters", "Meet", "Characters", "characters"],
      ["/locations/region", "Discover", "Leonida", "leonida"],
    ].map(([path, label, title, art]) => (
      <Link key={path} to={path}>
        <Img src={homeCardArt(art)} w={960} alt="" />
        <span className="story-tiles__go"><ArrowRight aria-hidden="true" /></span>
        <span className="d4">{label}</span>
        <span className="d2">{title}</span>
      </Link>
    ))}
  </nav>
);

const Figures = ({ meta }) => (
  <section className="wrap grid grid-cols-2 lg:grid-cols-4 gap-[calc(var(--u)*4)] pt-[calc(var(--u)*6)]" data-testid="home-figures">
    {[["vehicles", "Vehicles"], ["weapons", "Weapons"], ["missions", "Missions"], [null, "Map pins"]].map(([k, label], i) => (
      <Reveal key={label} delay={i * 0.06} className="card p-[calc(var(--u)*5)]">
        <Link to={k ? catalogPath(k) : "/map"} className="card__link" aria-label={label} data-testid={`home-figure-${k || "pins"}`} />
        <span className="d2 grad-text">{Number.isFinite(k ? meta.counts[k] : meta.pins) ? <CountUp value={k ? meta.counts[k] : meta.pins} /> : <span aria-label="Count unavailable">–</span>}</span>
        <span className="sm soft mt-2">{label}</span>
      </Reveal>
    ))}
  </section>
);

const Synopsis = ({ home }) => (
  <section className="section wrap">
    <Reveal as="article" className="card home-feature" data-testid="home-synopsis">
      <div className="home-feature__art" data-testid="home-synopsis-art">
        <Img src={homeCardArt("synopsis") || home.synopsis_bg} w={1920} alt="Official artwork from the world of Grand Theft Auto VI" />
      </div>
      <div className="home-feature__copy">
        <p className="d4">The story</p>
        <h2 className="d2 home-feature__title">{home.synopsis_title}</h2>
        <p className="home-feature__description" data-testid="home-synopsis-copy">{home.synopsis}</p>
        <div className="home-feature__actions">
          <Link to="/story" className="btn btn--alt" data-testid="home-story-link">Open the story hub <ArrowRight className="nudge" aria-hidden="true" /></Link>
          <ReferenceLink className="credit" href="https://www.rockstargames.com/VI" target="_blank" rel="noopener noreferrer">Official synopsis and artwork © Rockstar Games</ReferenceLink>
        </div>
      </div>
    </Reveal>
  </section>
);

const Resume = ({ manifest }) => {
  const { items } = useHistory();
  const [prefs] = usePrefs();
  const recent = recentPages(manifest, items, "/", prefs.spoilers, 3);
  if (!recent.length) return null;
  return <nav className="wrap resume-links" aria-label="Continue browsing">
    <h2 className="h3">Continue browsing</h2>
    {recent.map(page => <Link className="chip" key={page.path} to={page.path}>{page.title}</Link>)}
    <Link className="credit" to="/account/history">History</Link>
  </nav>;
};

const Sections = ({ m }) => {
  const [prefs]=usePrefs();
  const groups=navigationModel(m,prefs.spoilers).filter(g=>g.id!=="account");
  return (
  <section className="section wrap grid gap-[calc(var(--u)*10)] lg:grid-cols-[minmax(0,4fr)_minmax(0,8fr)]" data-testid="home-sections">
    <div className="home-section-intro lg:sticky lg:top-[calc(var(--header-h)+var(--u)*4)] self-start">
      <h2 className="d2 mt-3">Browse by category</h2>
      <p className="body soft mt-[calc(var(--u)*5)] max-w-[38ch]">
        Choose a category or go straight to the map, walkthroughs, vehicle comparisons and completion tools.
      </p>
      <div className="flex flex-wrap gap-3 mt-[calc(var(--u)*6)]">
        <Link to="/sitemap" className="btn" data-testid="home-sitemap-link">See all pages</Link>
        <Link to="/about" className="btn btn--ghost" data-testid="home-sources-link">How sources work</Link>
      </div>
    </div>
    <div className="grid-auto" style={{ "--min": "17rem" }}>
      {groups.map((s, i) => {
        const Icon = SECTION_ICONS[s.id === "site" ? "tools" : s.id];
        const list = homeNavigationLinks(s,m,prefs.spoilers);
        const count = s.topics.reduce((n,t)=>n+t.routes.length,Number(Boolean(s.overview)));
        return (
          <Reveal key={s.id} delay={(i % 3) * 0.05} className="card p-[calc(var(--u)*5)] gap-[calc(var(--u)*4)]" data-testid={`home-section-${s.id}`}>
            <span className="flex items-center justify-between"><Icon className="w-6 h-6 text-[var(--accent-2)]" aria-hidden="true" /><span className="count count--lg">{count}</span></span>
            <h3 className="d3"><Link to={s.overview?.path || `/sitemap?category=${s.id}`} className="text-inherit no-underline hover:underline" data-testid={`home-section-link-${s.id}`}>{s.label}</Link></h3>
            <ul className="list-none m-0 p-0 grid gap-2">
              {list.map((r) => (
                <li key={r.path}><Link to={r.path} className="tap sm soft hover:text-white transition-colors flex items-center gap-2" data-testid={`home-link-${tid(r.path)}`}>{r.title}{r.status === "sheet" && <i className="pip" aria-label="Open sheet" />}</Link></li>
              ))}
            </ul>
            <Link to={`/sitemap?category=${s.id}`} className="chip w-fit mt-auto" data-testid={`home-section-more-${s.id}`}>All {s.label} pages</Link>
          </Reveal>
        );
      })}
    </div>
  </section>
  );
};

const Database = ({ meta }) => (
  <section className="section wrap" data-testid="home-index">
    <p className="d4">The database</p>
    <h2 className="d2 mt-3 mb-[calc(var(--u)*8)]">{Object.keys(CATS).length} categories, counted</h2>
    <div className="grid gap-[calc(var(--u)*9)]">
      {GROUPS.map((g) => (
        <details key={g}>
          <summary className="chip cursor-pointer mb-[calc(var(--u)*3)]">Browse {g.toLowerCase()} entries</summary>
          <div className="grid-auto" style={{ "--min": "13.5rem" }}>
            {Object.entries(CATS).filter(([, c]) => c.group === g).map(([key, c]) => {
              const Icon = c.icon;
              return (
                <Link key={key} to={catalogPath(key)} className="card card--hover p-[calc(var(--u)*5)] gap-[calc(var(--u)*7)] no-underline" data-testid={`home-category-${key}`}>
                  <span className="flex items-center justify-between">
                    <Icon className="w-6 h-6 text-[var(--accent-2)]" aria-hidden="true" />
                    <span className="count count--lg">{(meta.counts[key] || 0).toLocaleString()}</span>
                  </span>
                  <span>
                    <span className="h3 !text-white block">{c.label}</span>
                    <span className="xs mute block mt-1 line-clamp-2">{c.blurb}</span>
                  </span>
                </Link>
              );
            })}
          </div>
        </details>
      ))}
    </div>
  </section>
);

const MapPromo = ({ home, meta }) => (
  <section className="section wrap">
    <Reveal as="article" className="card home-feature home-feature--map" data-testid="home-map-promo">
      <div className="home-feature__art" data-testid="home-map-art">
        <Img src={homeCardArt("map") || home.cards.map} w={1920} alt="Interactive map of Leonida" />
      </div>
      <div className="home-feature__copy">
        <p className="d4">Interactive map</p>
        <h2 className="d2 home-feature__title">{meta.pins.toLocaleString()} pins across {meta.kinds.length} layers</h2>
        <p className="home-feature__description">Collectibles, activities, robberies, shops and landmarks on a pannable map of Leonida, in 2D or tilted in 3D. Mark what you have found and it stays on this device.</p>
        <div className="home-feature__actions">
          <Link to="/map" className="btn btn--alt" data-testid="home-map-link">Open the map <ArrowRight className="nudge" aria-hidden="true" /></Link>
        </div>
      </div>
    </Reveal>
  </section>
);

const Radio = ({ stations }) => (
  <section className="section wrap" data-testid="home-radio">
    <SectionHead title="Radio previews" count={stations.length} to="/music" id="home-radio" />
    <div className="grid-auto" style={{ "--min": "19rem" }}>
      {stations.map((s, i) => (
        <Reveal key={s.slug} delay={i * 0.04} className="card card--hover !flex-row items-center gap-[calc(var(--u)*4)] p-[calc(var(--u)*3)]">
          <Img src={s.art} w={240} alt="" className="w-[calc(var(--u)*20)] h-[calc(var(--u)*20)] rounded-[calc(var(--radius)*.7)] object-cover flex-none" />
          <div className="min-w-0 flex-1">
            <p className="h3 !text-white truncate m-0">{s.name}</p>
            <p className="xs mute truncate m-0 mt-1">{s.genre}</p>
          </div>
          <Link to={`/more/radio/${s.slug}`} className="card__link" aria-label={s.name} data-testid={`home-radio-link-${s.slug}`} />
          <StationButton station={s} className="icon-btn relative z-[2]" />
        </Reveal>
      ))}
    </div>
  </section>
);

const Tools = () => (
  <section className="section wrap" data-testid="home-tools">
    <SectionHead title="Tools" count={TOOLS.length} to="/tools" id="home-tools" />
    <div className="grid-auto" style={{ "--min": "15rem" }}>
      {TOOLS.map(([to, Icon, label, text], i) => (
        <Reveal key={to} delay={i * 0.05}>
          <Link to={to} className="card card--hover h-full p-[calc(var(--u)*6)] gap-[calc(var(--u)*10)] no-underline" data-testid={`home-tool-${tid(to)}`}>
            <Icon className="w-7 h-7 text-[var(--accent-1)]" aria-hidden="true" />
            <span><span className="d3 block">{label}</span><span className="sm soft block mt-2">{text}</span></span>
          </Link>
        </Reveal>
      ))}
    </div>
  </section>
);

const Latest = ({ off }) => {
  const [timeline,setTimeline] = useState(false);
  const [expanded,setExpanded] = useState(false);
  return (
  <section className="section wrap grid gap-[calc(var(--u)*12)] lg:grid-cols-[minmax(0,7fr)_minmax(0,5fr)]" data-testid="home-latest">
    <div>
      <SectionHead title="Official news" count={off.news.length} to="/news" id="home-news" />
      <div className="grid gap-[calc(var(--u)*4)] sm:grid-cols-2">
        {off.news.slice(0,expanded ? undefined : 3).map((n, i) => (
          <Reveal key={n.slug} delay={i * 0.05} className={`card card--hover ${i === 0 ? "sm:col-span-2" : ""}`}>
            {n.image && <div className={`card__media ${i === 0 ? "aspect-[21/9]" : "aspect-[16/9]"}`}><Img src={n.image} w={i === 0 ? 1280 : 720} alt="" className="absolute inset-0" /></div>}
            <div className="card__body"><p className="xs mute m-0">{fmtDate(n.date)} · {n.source}</p><h3 className="h3 !text-white">{n.title}</h3>{!n.image && n.summary && <p className="sm soft m-0">{n.summary}</p>}</div>
            <Link to={`/news/${n.slug}`} className="card__link" aria-label={n.title} data-testid={`home-news-${n.slug}`} />
          </Reveal>
        ))}
      </div>
      {off.news.length > 3 && <button className="chip mt-5" aria-expanded={expanded} onClick={()=>setExpanded(!expanded)}>{expanded ? "Show fewer stories" : "Show all news"}</button>}
    </div>
    <div>
      <SectionHead title="Timeline" count={off.timeline.length} />
      <ol className="timeline" data-testid="home-timeline">
        {off.timeline.slice(timeline ? 0 : -3).map((t) => (
          <li key={t.date}>
            <p className="xs mute m-0">{fmtDate(t.date)}</p>
            <p className="h3 !text-white mt-1">{t.title}</p>
            <p className="sm soft m-0 mt-1">{t.text}</p>
          </li>
        ))}
      </ol>
      {off.timeline.length > 3 && <button className="chip mt-5" aria-expanded={timeline} onClick={()=>setTimeline(!timeline)}>{timeline ? "Show fewer events" : "Show full timeline"}</button>}
    </div>
  </section>
);

};

export default function Home() {
  usePage(null, "indigo");
  const m = useManifest();
  const { data: off } = useApi("/official");
  const { data: meta } = useApi("/meta");
  const { data: chars } = useApi("/catalog/characters?limit=100");
  const { data: regions } = useApi("/catalog/locations?f=type:Region&limit=6");
  if (!off || !meta || !m) return <div className="wrap page-head pb-24" data-testid="home-loading"><div className="skeleton h-[70vh]" /></div>;
  return (
    <div data-testid="home-page">
      <Hero off={off} meta={meta} />
      <Resume manifest={m} />
      <Sections m={m} />
      <Latest off={off} />
      <Features />
      <Tools />
      <Synopsis home={off.home} />
      {chars && (
        <section className="section">
          <Rail title="Characters" count={chars.total} to="/more/characters" id="home-characters">
            {featuredWithArt(chars.items, 8).map((e) => <EntityCard key={e.slug} e={e} />)}
          </Rail>
        </section>
      )}
      {regions && (
        <section className="section">
          <Rail title="Only in Leonida" count={regions.total} to="/locations/region" id="home-places" style={{ "--col-lg": "31.6%" }}>
            {regions.items.map((e) => <EntityCard key={e.slug} e={e} />)}
          </Rail>
        </section>
      )}
      <MapPromo home={off.home} meta={meta} />
      <Figures meta={meta} />
      <details className="wrap home-directory">
        <summary className="btn btn--ghost">Browse all database counts</summary>
        <Database meta={meta} />
      </details>
      <Radio stations={off.radio} />

    </div>
  );
}
