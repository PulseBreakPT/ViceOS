import { compactCrumbs } from "@/lib/navigation2.mjs";
import { officialSrcSet } from "@/lib/officialMedia";
import { scoreTone } from "@/lib/rankingPalette.mjs";
import { ReferenceLink } from "@/components/PublisherSources";
import { useEffect, useRef, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { toast } from "sonner";
import { ArrowRight, ChevronLeft, ChevronRight, Heart, Link2, Scale } from "lucide-react";
import { rs } from "@/lib/api";
import { track } from "@/lib/fx";
import { useCompare, useFavorites, usePrefs } from "@/lib/store";

const STATUS = { official: "Confirmed · Official", community: "Community-sourced", speculative: "Speculative", unknown: "Unknown" };

// Loading state belongs to the actual URL: a failed previous image cannot
// poison the next record after filters or navigation. Only media may fade.
export const Img = ({ src, w = 960, alt = "", className = "", eager = false, sizes }) => {
  const url = rs(src, w);
  return <ImageResource key={url || "missing"} url={url} src={src} w={w} alt={alt} className={className} eager={eager} sizes={sizes} />;
};
const ImageResource = ({ url, src, w, alt, className, eager, sizes }) => {
  const [state, setState] = useState("loading");
  if (!url || state === "error") return <div className={`img-fallback ${className}`} aria-hidden="true" />;
  const set = officialSrcSet(src);
  return (
    <img data-official-image={set ? "true" : undefined} src={url} srcSet={set || undefined} sizes={set ? (sizes || `(max-width: 640px) 100vw, ${w}px`) : undefined} alt={alt} loading={eager ? "eager" : "lazy"} decoding="async" className={`img-fade ${className}`} style={{ opacity: state === "ok" ? 1 : 0 }}
      ref={(el) => { if (el?.complete && el.naturalWidth) setState("ok"); }} onLoad={() => setState("ok")} onError={() => setState("error")} />
  );
};

export const Tile = ({ icon: Icon }) => <div className="tile" aria-hidden="true"><Icon /></div>;

export const Status = ({ value = "community", label, testid }) => (
  <span className={`status status--${value}`} data-testid={testid}><i />{label || STATUS[value]}</span>
);

export const creditLabel = (s) => (s.name === "GTA Town" ? "Data: GTA Town" : s.name === "Open GTA 6 Map" ? "Open GTA 6 Map · CC BY 4.0" : s.name);
export const Credit = ({ source, className = "" }) =>
  source ? <ReferenceLink className={`credit ${className}`} href={source.url} target="_blank" rel="noopener noreferrer">{creditLabel(source)}</ReferenceLink> : null;

export const Notice = ({ status = "unknown", children, action, className = "" }) => (
  <div className={`notice ${className}`} role="note" data-testid={`notice-${status}`}>
    <Status value={status} />
    <p className="sm flex-1 min-w-[14rem] m-0">{children}</p>
    {action}
  </div>
);

export const Reveal = ({ children, delay = 0, className = "", as: C = "div", ...rest }) => (
  <C className={className} data-reveal={delay} {...rest}>{children}</C>
);

export const Parallax = ({ amount = 8, children }) => {
  const ref = useRef(null);
  useEffect(() => track(ref.current), []);
  return <div ref={ref} className="plx" data-plx={amount}>{children}</div>;
};

export const CountUp = ({ value }) => {
  const ref = useRef(null);
  useEffect(() => {
    const el = ref.current;
    if (document.documentElement.dataset.motion === "off" || window.matchMedia("(prefers-reduced-motion: reduce)").matches) return undefined;
    let raf = 0;
    const io = new IntersectionObserver(([entry]) => {
      if (!entry.isIntersecting) return;
      io.disconnect();
      const from = performance.now();
      const step = (now) => {
        const p = Math.min(1, (now - from) / 1500);
        el.textContent = Math.round(value * (1 - (1 - p) ** 4)).toLocaleString();
        if (p < 1) raf = requestAnimationFrame(step);
      };
      raf = requestAnimationFrame(step);
    });
    io.observe(el);
    return () => {
      io.disconnect();
      cancelAnimationFrame(raf);
    };
  }, [value]);
  return <span ref={ref} className="tabular-nums">{value.toLocaleString()}</span>;
};

export const SectionHead = ({ title, count, to, id, children }) => (
  <div className="sec-head">
    <h2 className="h2 flex items-center gap-3">{title}{count != null && <span className="count">{count}</span>}</h2>
    <i className="sec-head__rule" aria-hidden="true" />
    <div className="flex items-center gap-2 flex-none">
      {children}
      {to && <Link to={to} className="icon-btn" aria-label={`See all: ${title}`} data-testid={`${id}-see-all`}><ArrowRight /></Link>}
    </div>
  </div>
);

export const Rail = ({ title, count, to, id, children, style }) => {
  const ref = useRef(null);
  const by = (d) => ref.current?.scrollBy({ left: d * ref.current.clientWidth * 0.8, behavior: "smooth" });
  return (
    <div data-testid={id}>
      <div className="wrap">
        <SectionHead title={title} count={count} to={to} id={id}>
          <button type="button" className="icon-btn !hidden md:!inline-grid" onClick={() => by(-1)} aria-label={`Scroll ${title} back`} data-testid={`${id}-prev`}><ChevronLeft /></button>
          <button type="button" className="icon-btn !hidden md:!inline-grid" onClick={() => by(1)} aria-label={`Scroll ${title} forward`} data-testid={`${id}-next`}><ChevronRight /></button>
        </SectionHead>
      </div>
      <div ref={ref} className="rail no-scrollbar" style={style}>{children}</div>
    </div>
  );
};

export const Bars = ({ stats = {}, defs = [], best = {}, compact = false }) => (
  <div className="grid gap-2">
    {defs.filter(([k]) => stats[k] != null).map(([k, label]) => (
      <div key={k} className={`grid grid-cols-[minmax(0,6.6em)_1fr_2.4em] items-center gap-3 xs${compact ? " catalogue-card__stat" : ""}`}>
        <span className="soft truncate">{label}</span>
        <div className="bar" role="meter" aria-label={label} aria-valuemin={0} aria-valuemax={10} aria-valuenow={stats[k]}>
          <span style={{ transform: `scaleX(${Math.min(1, stats[k] / 10)})` }} />
        </div>
        <span className="rank-score text-right font-semibold tabular-nums" data-score-tone={scoreTone(stats[k])} data-best={best[k] || undefined}>{Number(stats[k]).toFixed(1)}</span>
      </div>
    ))}
  </div>
);

export const Empty = ({ title, children, action }) => (
  <div className="card empty p-[calc(var(--u)*8)] items-start gap-3" data-testid="empty-state">
    <h2 className="d3">{title}</h2>
    <p className="body soft max-w-[48ch] m-0">{children}</p>
    {action}
  </div>
);

export const Pager = ({ page, pages, onPage, allowJump = false }) => {
  if (!(pages > 1)) return null;
  const jump = allowJump && Number.isSafeInteger(pages) && pages >= 20 && pages <= 200;
  return (
    <nav className="flex items-center justify-center gap-4 mt-[calc(var(--u)*10)]" aria-label="Pagination">
      <button type="button" className="icon-btn" disabled={page <= 1} onClick={() => onPage(page - 1)} aria-label="Previous page" data-testid="pager-prev"><ChevronLeft /></button>
      <span className={jump ? "sr-only" : "sm soft tabular-nums"} data-testid="pager-status">Page {page} of {pages}</span>
      {jump && <select className="input !w-auto appearance-auto sm tabular-nums" aria-label="Jump to page" value={page}
        onChange={event => {
          const next = Number(event.currentTarget.value);
          if (Number.isSafeInteger(next) && next >= 1 && next <= pages && next !== page) onPage(next);
        }} data-testid="pager-jump">
        {Array.from({ length: pages }, (_, index) => <option key={index + 1} value={index + 1}>Page {index + 1} of {pages}</option>)}
      </select>}
      <button type="button" className="icon-btn" disabled={page >= pages} onClick={() => onPage(page + 1)} aria-label="Next page" data-testid="pager-next"><ChevronRight /></button>
    </nav>
  );
};

export const Crumbs = ({ items = [] }) => {
  const compact=compactCrumbs(items);
  return (
  <nav aria-label="Breadcrumb" className="crumbs xs mute flex flex-wrap items-center gap-x-2 gap-y-1" data-testid="breadcrumbs">
    <Link to="/" className="hover:text-white" data-testid="crumb-home">Home</Link>
    {compact.map(([label, to], i) => (
      <span key={`${i}-${label}`} className="flex items-center gap-2">
        <span aria-hidden="true">/</span>
        {to ? <Link to={to} className="hover:text-white" data-testid={`crumb-${label.toLowerCase().replace(/[^a-z0-9]+/g, "-")}`}>{label}</Link> : <span aria-current={i === compact.length - 1 ? "page" : undefined}>{label}</span>}
      </span>
    ))}
  </nav>
  );
};

export const FavButton = ({ entity, className = "", size = "sm" }) => {
  const { has, toggle } = useFavorites();
  const on = has(entity);
  const onClick = (ev) => {
    ev.preventDefault();
    ev.stopPropagation();
    toggle(entity);
    toast(on ? `Removed ${entity.name} from favorites` : `Saved ${entity.name} to favorites`);
  };
  return (
    <button type="button" className={`icon-btn ${size === "sm" ? "icon-btn--sm" : ""} ${className}`} aria-pressed={on} onClick={onClick}
      aria-label={on ? `Remove ${entity.name} from favorites` : `Save ${entity.name} to favorites`} data-testid={`fav-toggle-${entity.category}-${entity.slug}`}>
      <Heart fill={on ? "currentColor" : "none"} />
    </button>
  );
};

export const CompareButton = ({ entity, full = false }) => {
  const { has, toggle } = useCompare();
  const navigate = useNavigate();
  const on = has(entity);
  const onClick = (ev) => {
    ev.preventDefault();
    ev.stopPropagation();
    toggle(entity);
    if (on) toast(`Removed ${entity.name} from compare`);
    else toast(`Added ${entity.name} to compare`, { action: { label: "Open", onClick: () => navigate(entity.category === "weapons" ? "/garage/compare/weapons" : "/garage/compare") } });
  };
  return (
    <button type="button" className={full ? "btn btn--ghost btn--sm" : "chip relative z-[2]"} aria-pressed={on} onClick={onClick} data-testid={`compare-toggle-${entity.category}-${entity.slug}`}>
      <Scale aria-hidden="true" /> {on ? "In compare" : "Compare"}
    </button>
  );
};

export const ShareButton = () => {
  const copy = async () => {
    try {
      await navigator.clipboard.writeText(window.location.href);
      toast("Link copied");
    } catch {
      toast("Copy the address bar link to share this page");
    }
  };
  return <button type="button" className="btn btn--ghost btn--sm" onClick={copy} data-testid="share-link-button"><Link2 aria-hidden="true" /> Copy link</button>;
};

export const PlatformToggle = () => {
  const [prefs, setPrefs] = usePrefs();
  return (
    <div className="inline-flex gap-1 p-1 rounded-full bg-[var(--t-700)]" role="group" aria-label="Controller glyphs">
      {[["ps5", "PS5"], ["xbox", "Xbox"]].map(([k, label]) => (
        <button key={k} type="button" className="chip" style={{ backgroundColor: prefs.platform === k ? "#fff" : "transparent" }} aria-pressed={prefs.platform === k}
          onClick={() => setPrefs({ platform: k })} data-testid={`platform-${k}`}>{label}</button>
      ))}
    </div>
  );
};
