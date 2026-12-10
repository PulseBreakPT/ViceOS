import { routeBannerArt } from "@/lib/officialMedia";
import { TierBadge } from "@/components/TierBadge";
import { ReferenceLink } from "@/components/PublisherSources";
import { Fragment } from "react";
import { Link } from "react-router-dom";
import { ArrowUpRight, Check, Lock } from "lucide-react";
import { API, STATIC_MODE, rs, useApi } from "@/lib/api";
import { CATS, SECTION_ICONS, TEMPLATE_ICONS, slugify } from "@/lib/categories";
import { crumbsFor, sectionOf, siblings, tid } from "@/lib/routes";
import { useProgress } from "@/lib/store";
import { Credit, Crumbs, Status } from "@/components/kit";

const R = 54;
const CIRC = 2 * Math.PI * R;

const backdrops = {
  map: "map", progress: "leonida", style: "gtaplus", garage: "screenshots",
  story: "media", news: "media", play: "radio", creators: "music",
};

export const PageHead = ({ route, title, count, lead, tail, children }) => {
  const { data: official } = useApi("/official");
  const garageArt = route.section === "garage" && official?.gallery?.find(
    shot => shot.officialMediaId === "vi_downloads_screenshots_jason_and_lucia_20"
  )?.src;
  const localScene = tail ? null : routeBannerArt(route);
  const backdrop = tail ? null : localScene || garageArt || official?.home?.cards?.[backdrops[route.section] || "leonida"];
  const text = title || route.title;
  const size = text.length <= 14 ? "d1" : text.length <= 30 ? "d2" : "d3";
  const blurb = lead === false ? null : lead || route.blurb;
  return (
    <header className={`head${backdrop ? " official-media-head" : ""}`} style={backdrop ? { "--scene": `url("${rs(backdrop, 1440)}")` } : undefined} data-ghost={(route.section && sectionOf(route)?.label) || "VI"} data-testid="page-head">
      <Crumbs items={[...crumbsFor(route, Boolean(tail)), ...(tail ? [[tail]] : [])]} />
      <h1 className={`${size} head__title split`} data-testid="page-title">
        {text.split(/\s+/).filter(Boolean).map((word, i) => <Fragment key={i}><span className="w"><span style={{ "--w": i }}>{word}</span></span>{" "}</Fragment>)}{count != null && <span className="count count--lg align-top ml-3" data-testid="page-count">{count.toLocaleString()}</span>}
      </h1>
      {blurb && <p className="lead head__lead" data-testid="page-lead">{blurb}</p>}
      {children}
    </header>
  );
};

export const RouteCard = ({ route: r, small = false, feature = false }) => {
  const Icon = CATS[r.entity]?.icon || TEMPLATE_ICONS[r.template] || SECTION_ICONS[r.section];
  return (
    <Link to={r.path} className={`card card--hover route-card ${feature ? "route-card--feature" : small ? "route-card--small" : ""}`} data-testid={`route-card-${tid(r.path)}`}>
      <span className="flex items-start justify-between gap-3">
        <span className="route-card__icon"><Icon aria-hidden="true" /></span>
        {r.count != null ? <span className={feature ? "d2 grad-text tabular-nums" : "count count--lg"}>{r.count.toLocaleString()}</span>
          : r.status === "sheet" ? <Status value="unknown" label="Awaiting sources" /> : <ArrowUpRight className="route-card__go" aria-hidden="true" />}
      </span>
      <span>
        <span className={feature ? "d3 block" : "h3 !text-white block"}>{r.title}</span>
        {r.blurb && <span className={`${feature ? "sm soft mt-2" : "xs mute mt-1"} block line-clamp-2`}>{r.blurb}</span>}
      </span>
    </Link>
  );
};

export const SectionStrip = ({ route }) => {
  const sec = sectionOf(route);
  if (!sec) return null;
  return (
    <nav className="wrap section" aria-label={`More in ${sec.label}`} data-testid="section-strip">
      <p className="d4 mb-[calc(var(--u)*3)]">More in {sec.label}</p>
      <div className="flex flex-wrap gap-2">
        {siblings(route).map((r) => (
          <Link key={r.path} to={r.path} className={`chip ${r.path === route.path ? "chip--on" : ""}`} aria-current={r.path === route.path ? "page" : undefined} data-testid={`strip-${tid(r.path)}`}>
            {r.status === "sheet" && <i className="pip" aria-label="Awaiting sources" />}{r.title}
          </Link>
        ))}
      </div>
    </nav>
  );
};

export const LinkList = ({ links = [], id = "link" }) =>
  links.length ? (
    <div className="flex flex-wrap gap-2">
      {links.map(([label, href]) => {
        const testid = `${id}-${slugify(label)}`;
        if (href.startsWith("/")) return <Link key={href} to={href} className="btn btn--ghost btn--sm" data-testid={testid}>{label}</Link>;
        if (STATIC_MODE && href === "api:/sitemap.xml") return <Link key={href} to="/sitemap" className="btn btn--ghost btn--sm" data-testid={testid}>Sitemap &amp; coverage</Link>;
        const apiPath = href.startsWith("api:") ? href.slice(4) : null;
        const suffix = STATIC_MODE && apiPath?.startsWith("/reports/") && !apiPath.endsWith(".json") ? ".json" : "";
        const url = apiPath ? `${API}${apiPath}${suffix}` : href;
        return <ReferenceLink key={href} href={url} sourceLabel={label} target="_blank" rel="noopener noreferrer" className="btn btn--ghost btn--sm" data-testid={testid}>{label} <ArrowUpRight aria-hidden="true" /></ReferenceLink>;
      })}
    </div>
  ) : null;

export const Gauge = ({ pct, className = "w-32 h-32" }) => (
  <div className={`relative flex-none ${className}`}>
    <svg viewBox="0 0 120 120" className="gauge w-full h-full" aria-hidden="true">
      <circle className="gauge__track" cx="60" cy="60" r={R} />
      <circle className="gauge__value" cx="60" cy="60" r={R} strokeDasharray={CIRC} strokeDashoffset={CIRC * (1 - Math.min(100, pct) / 100)} />
    </svg>
    <span className="absolute inset-0 grid place-items-center d3" data-testid="gauge-percent">{pct.toFixed(pct > 0 && pct < 10 ? 1 : 0)}%</span>
  </div>
);

export const Meter = ({ label, n, total, to, id, colour }) => {
  const body = (
    <>
      <span className="flex items-center justify-between gap-3">
        <span className="flex items-center gap-2 min-w-0">{colour && <i className="dot" style={{ background: colour }} />}<span className="font-medium truncate">{label}</span></span>
        <span className="xs mute tabular-nums flex-none" data-testid={`${id}-tally`}>{n.toLocaleString()} / {total.toLocaleString()}</span>
      </span>
      <span className="bar"><span style={{ transform: `scaleX(${total ? n / total : 0})`, transition: "transform .8s var(--ease)" }} /></span>
    </>
  );
  return to
    ? <Link to={to} className="card card--hover p-[calc(var(--u)*5)] gap-3 no-underline" data-testid={id}>{body}</Link>
    : <div className="card p-[calc(var(--u)*5)] gap-3" data-testid={id}>{body}</div>;
};

export const Stat = ({ label, value, sub, to, id }) => {
  const body = (
    <>
      <span className="xs mute">{label}</span>
      <span className="d2 grad-text mt-2" data-testid={`${id}-value`}>{value}</span>
      {sub && <span className="xs soft mt-2">{sub}</span>}
    </>
  );
  return to
    ? <Link to={to} className="card card--hover p-[calc(var(--u)*5)] no-underline" data-testid={id}>{body}</Link>
    : <div className="card p-[calc(var(--u)*5)]" data-testid={id}>{body}</div>;
};

export const Seg = ({ value, onChange, options, label, id }) => (
  <div className="inline-flex flex-wrap gap-1 p-1 rounded-[calc(var(--u)*5)] bg-[var(--t-700)]" role="group" aria-label={label}>
    {options.map(([k, text]) => (
      <button key={k} type="button" className="chip" style={{ backgroundColor: value === k ? "#fff" : "transparent" }} aria-pressed={value === k} onClick={() => onChange(k)} data-testid={`${id}-${slugify(k)}`}>{text}</button>
    ))}
  </div>
);

export const Tick = ({ id, name, sub, to, source, masked, lead }) => {
  const { done, toggle } = useProgress();
  const on = Boolean(done[id]);
  const key = slugify(id);
  return (
    <div className="tick" data-on={on} data-testid={`tick-${key}`}>
      <button type="button" role="checkbox" aria-checked={on} aria-label={`${on ? "Unmark" : "Mark"} ${name} as done`} className="tick__btn" onClick={() => toggle(id)} data-testid={`tick-toggle-${key}`}>
        <span className="check__box">{on && <Check />}</span>
      </button>
      {lead}
      <span className="min-w-0 flex-1">
        {to && !masked ? <Link to={to} className="tick__name block truncate" data-testid={`tick-link-${key}`}>{name}</Link> : <span className="tick__name block truncate">{name}</span>}
        {sub && <span className="xs mute block truncate">{sub}</span>}
      </span>
      {!masked && <TierBadge path={to} />}{masked && <Lock className="w-4 h-4 flex-none text-[var(--t-400)]" aria-label="Spoiler hidden" />}
      {source && <Credit source={source} className="flex-none hidden sm:inline" />}
    </div>
  );
};

export const Row = ({ lead, name, sub, to, source, children, id }) => (
  <div className="tick" data-testid={id}>
    {lead}
    <span className="min-w-0 flex-1">
      {to ? <Link to={to} className="tick__name block truncate" data-testid={`${id}-link`}>{name}</Link> : <span className="tick__name block truncate">{name}</span>}
      {sub && <span className="xs mute block truncate">{sub}</span>}
    </span>
    {children}
    <TierBadge path={to} />
    {source && <Credit source={source} className="flex-none hidden sm:inline" />}
  </div>
);
