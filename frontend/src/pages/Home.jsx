import { navigationModel } from "@/lib/navigation2.mjs";
import { usePrefs } from "@/lib/store";
import { routeOfficialArt, routeBannerArt, officialSrcSet, officialRef } from "@/lib/officialMedia";
import { ReferenceLink } from "@/components/PublisherSources";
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
const TOOLS = [
  ["/gta6-statistics", BarChart3, "GTA6 statistics", "Explore game-wide counts, catalogue estimates and technical assets."],
  ["/garage/compare", Scale, "Compare", "Put two or three vehicles or weapons side by side, stat by stat."],
  ["/play", Dices, "Daily Games", "Eight quick games drawn from the database. Scores stay on this device."],
  ["/track", ListChecks, "100% Checklist", "Tick off missions, trophies, challenges and collectible pins."],
  ["/robberies/planner", Vault, "Heist Planner", "Pick targets and see the combined take and the security you will face."],
  ["/collectibles/tour", Compass, "Route Planner", "A short route through every collectible pin you have not found yet."],
  ["/favorites", Heart, "Favorites", "Everything you have saved, in one place, without an account."],
];

const posterSet = (path) => [640, 960, 1280, 1600, 1920, 2560]
  .map(width => `${rs(path, width)} ${width}w`).join(", ");

const Hero = ({ off, meta }) => {
  const homeArt = routeBannerArt({path: "/"});
  const total = Object.values(meta.counts).reduce((a, b) => a + b, 0);
  const out = new Date(`${off.home.release}T00:00:00Z`) <= new Date();
  return (
    <section className="premiere" data-testid="home-hero">
      <div className="premiere__stage">
        <picture data-testid="home-hero-art">
          {!homeArt && <source media="(min-aspect-ratio: 2/1)" sizes="86vw"
            srcSet={posterSet("/VI/_next/static/media/poster_full.10y8e6nwjx9t5.jpg")} />}
          {!homeArt && <source media="(min-aspect-ratio: 6/5)" sizes="86vw"
            srcSet={posterSet("/VI/_next/static/media/poster_full.0az_iud2g3y4j.jpg")} />}
          <img src={rs(homeArt || off.home.hero, 1024)} sizes="100vw"
            srcSet={homeArt ? officialSrcSet(homeArt) : posterSet("/VI/_next/static/media/poster_full.02ig6s_80ei58.jpg")}
            onError={event => {
              const img = event.currentTarget;
              if (!img.srcset) return;
              img.parentElement.querySelectorAll("source").forEach(source => source.removeAttribute("srcset"));
              img.removeAttribute("srcset");
            }}
            alt="Grand Theft Auto VI cover art with Jason and Lucia" fetchPriority="high" />
        </picture>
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
          <Link to="/garage/vehicles" className="btn" data-testid="hero-database-cta">Browse the database</Link>
          <Link to="/gta6-statistics" className="btn" data-testid="hero-statistics-cta">GTA6 statistics</Link>
        </div>
        <p className="sm mute">{total.toLocaleString()} entries · {meta.pins.toLocaleString()} map pins</p>
        <ReferenceLink href="https://www.rockstargames.com/VI/" data-testid="home-hero-photo-source">Cover art © Rockstar Games</ReferenceLink>
      </div>
    </section>
  );
};

const Features = ({ off }) => (
  <nav className="wrap section story-tiles" aria-label="Explore Grand Theft Auto VI">
    {[
      ["/media", "Browse", "Media", off.home.cards?.media],
      ["/more/characters", "Meet", "Characters", off.videos?.find(v => v.slug === "launch-trailer")?.thumb],
      ["/locations/region", "Discover", "Leonida", off.home.cards?.leonida],
    ].map(([path, label, title, art]) => (
      <Link key={path} to={path}>
        <Img src={routeOfficialArt({path, section: path === "/media" ? "creators" : path === "/more/characters" ? "story" : "map", entity: path === "/more/characters" ? "characters" : undefined}) || art || off.home.hero} w={960} alt="" />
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
        <Img src={officialRef("jason_and_lucia_01_landscape") || home.synopsis_bg} w={1920} alt="Official artwork from the world of Grand Theft Auto VI" />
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

const Sections = ({ m }) => {
  const [prefs]=usePrefs();
  const groups=navigationModel(m,prefs.spoilers);
  return (
  <section className="section wrap grid gap-[calc(var(--u)*10)] lg:grid-cols-[minmax(0,4fr)_minmax(0,8fr)]" data-testid="home-sections">
    <div className="home-section-intro lg:sticky lg:top-[calc(var(--header-h)+var(--u)*4)] self-start">
      <h2 className="d2 mt-3">Browse by category</h2>
      <p className="body soft mt-[calc(var(--u)*5)] max-w-[38ch]">
        Explore {m.routes.length} pages through six clear categories.
      </p>
      <div className="flex flex-wrap gap-3 mt-[calc(var(--u)*6)]">
        <Link to="/sitemap" className="btn" data-testid="home-sitemap-link">See all pages</Link>
        <Link to="/about" className="btn btn--ghost" data-testid="home-sources-link">How sources work</Link>
      </div>
    </div>
    <div className="grid-auto" style={{ "--min": "17rem" }}>
      {groups.map((s, i) => {
        const Icon = SECTION_ICONS[s.id];
        const list = s.topics.map(t=>t.routes[0]).filter(Boolean);
        const count = s.topics.reduce((n,t)=>n+t.routes.length,Number(Boolean(s.overview)));
        return (
          <Reveal key={s.id} delay={(i % 3) * 0.05} className="card p-[calc(var(--u)*5)] gap-[calc(var(--u)*4)]" data-testid={`home-section-${s.id}`}>
            <span className="flex items-center justify-between"><Icon className="w-6 h-6 text-[var(--accent-2)]" aria-hidden="true" /><span className="count count--lg">{count}</span></span>
            <h3 className="d3"><Link to={`/sitemap?category=${s.id}`} className="text-inherit no-underline hover:underline" data-testid={`home-section-link-${s.id}`}>{s.label}</Link></h3>
            <ul className="list-none m-0 p-0 grid gap-2">
              {list.slice(0, 5).map((r) => (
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
        <Reveal key={g}>
          <p className="d4 mb-[calc(var(--u)*3)]">{g}</p>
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
        </Reveal>
      ))}
    </div>
  </section>
);

const MapPromo = ({ home, meta }) => (
  <section className="section wrap">
    <Reveal as="article" className="card home-feature home-feature--map" data-testid="home-map-promo">
      <div className="home-feature__art" data-testid="home-map-art">
        <Img src={home.cards.map} w={1920} alt="Interactive map of Leonida" />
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

const Latest = ({ off }) => (
  <section className="section wrap grid gap-[calc(var(--u)*12)] lg:grid-cols-[minmax(0,7fr)_minmax(0,5fr)]" data-testid="home-latest">
    <div>
      <SectionHead title="Official news" count={off.news.length} to="/news" id="home-news" />
      <div className="grid gap-[calc(var(--u)*4)] sm:grid-cols-2">
        {off.news.map((n, i) => (
          <Reveal key={n.slug} delay={i * 0.05} className={`card card--hover ${i === 0 ? "sm:col-span-2" : ""}`}>
            {n.image && <div className={`card__media ${i === 0 ? "aspect-[21/9]" : "aspect-[16/9]"}`}><Img src={n.image} w={i === 0 ? 1280 : 720} alt="" className="absolute inset-0" /></div>}
            <div className="card__body"><p className="xs mute m-0">{fmtDate(n.date)} · {n.source}</p><h3 className="h3 !text-white">{n.title}</h3>{!n.image && n.summary && <p className="sm soft m-0">{n.summary}</p>}</div>
            <Link to={`/news/${n.slug}`} className="card__link" aria-label={n.title} data-testid={`home-news-${n.slug}`} />
          </Reveal>
        ))}
      </div>
    </div>
    <div>
      <SectionHead title="Timeline" count={off.timeline.length} />
      <ol className="timeline" data-testid="home-timeline">
        {off.timeline.map((t) => (
          <li key={t.date}>
            <p className="xs mute m-0">{fmtDate(t.date)}</p>
            <p className="h3 !text-white mt-1">{t.title}</p>
            <p className="sm soft m-0 mt-1">{t.text}</p>
          </li>
        ))}
      </ol>
    </div>
  </section>
);

export default function Home() {
  usePage(null, "indigo");
  const m = useManifest();
  const { data: off } = useApi("/official");
  const { data: meta } = useApi("/meta");
  const { data: chars } = useApi("/catalog/characters?limit=8");
  const { data: regions } = useApi("/catalog/locations?f=type:Region&limit=6");
  if (!off || !meta || !m) return <div className="wrap page-head pb-24" data-testid="home-loading"><div className="skeleton h-[70vh]" /></div>;
  return (
    <div data-testid="home-page">
      <Hero off={off} meta={meta} />
      <Sections m={m} />
      <Features off={off} />
      <Synopsis home={off.home} />
      {chars && (
        <section className="section">
          <Rail title="Characters" count={chars.total} to="/more/characters" id="home-characters">
            {chars.items.map((e) => <EntityCard key={e.slug} e={e} />)}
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
      <Database meta={meta} />
      <Radio stations={off.radio} />
      <Tools />
      <Latest off={off} />
    </div>
  );
}
