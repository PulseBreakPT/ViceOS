import { visibleRecordSections } from "@/lib/recordVisibility.mjs";
import { TierBadge } from "@/components/TierBadge";
import { ReferenceLink, publisherSource } from "@/components/PublisherSources";
import { Link } from "react-router-dom";
import { Check, ChevronDown } from "lucide-react";
import { entityPath } from "@/lib/routes";
import { usePrefs, useStored } from "@/lib/store";
import { mapPath, slugify } from "@/lib/categories";
import { scrollToY } from "@/lib/fx";
import { Credit, Status } from "@/components/kit";

const TIER = /^[SABCDF]$/;
const MAP_PIN = /^[a-z0-9][a-z0-9-]{0,80}$/;
const sid = (s) => `rec-${slugify(s.title)}`;
const jump = (id) => (ev) => {
  ev.preventDefault();
  const el = document.getElementById(id);
  if (el) scrollToY(el.getBoundingClientRect().top + window.scrollY - 130);
};

export const editorialSectionClass = (title) =>
  /^(?:warnings?|caution|important|tips?|pro tips?|quick tips?|comparison)(?:$|\s*[:–-])/i.test(title)
    ? "card editorial-section editorial-section--callout"
    : "editorial-section";

export const EditorialContents = ({ sections, record = false }) => sections.length > 1 ? (
  <details className="editorial-contents" data-testid={record ? "record-nav" : "editorial-contents"}>
    <summary><span>On this page</span><span className="count">{sections.length}</span><ChevronDown aria-hidden="true" /></summary>
    <nav aria-label="On this page">
      {sections.map((s) => <a key={s.id} href={`#${s.id}`} onClick={jump(s.id)} className="rec-link" data-testid={record ? `record-nav-${slugify(s.title)}` : undefined}>{s.title}</a>)}
    </nav>
  </details>
) : null;

const NONE = {};
const TICK = ["collectibles", "activities", "guides", "robberies"];
const useChecks = () => {
  const [checks, set] = useStored("vi.checks", NONE);
  const toggle = (id) => set((c) => { const n = { ...c }; if (n[id]) delete n[id]; else n[id] = true; return n; });
  return { checks, toggle };
};

export const ClaimSource = ({ value }) => {
  if (!value?.name || !value.locus) return null;
  let url;
  try { url = new URL(value.url); } catch { return null; }
  if (url.protocol !== "https:" || url.port || url.username || url.password) return null;
  const official = value.status === "official" && (publisherSource(url.href) ||
    (url.hostname === "store.playstation.com" && url.pathname === "/en-us/product/EP1004-PPSA01547_00-CONTENTPACK00001/"));
  const reported = value.status === "reported" && (
    (url.hostname === "www.powerpyx.com" && /^\/gta-6-[a-z0-9-]+\/$/.test(url.pathname)) ||
    (url.origin === "https://openleonida.com" && url.pathname === "/guides/gta-vi-fishing-guide/" && !url.search && !url.hash) ||
    (url.hostname === "www.gtabase.com" && /^\/(?:gta-6\/vehicles|vehicles\/gta-6)\/[a-z0-9-]+\/?$/.test(url.pathname)) ||
    (url.hostname === "leonidabay.com" && /^\/en\/vehicles\/[a-z0-9-]+$/.test(url.pathname))
  );
  const town = value.status === "reported" && value.name === "GTA Town" && url.origin === "https://gtatown.com" && !url.search && !url.hash &&
    /^\/(?:track\/(?:missions|trophies)|challenges|garage\/(?:vehicles|weapons))\/[a-z0-9][a-z0-9-]{0,179}$/.test(url.pathname);
  if (!official && !reported && !town) return null;
  return (
    <ReferenceLink className="credit xs inline-block mt-2" href={url.href} target="_blank" rel="noopener noreferrer"
      sourceLabel={value.name} title={value.locus} data-testid="claim-source">
      {town ? "Data: GTA Town" : value.name}{reported && " · Community source"}<span className="sr-only">: {value.locus}</span>
    </ReferenceLink>
  );
};

const Rows = ({ items, ordered, id }) => {
  const { checks, toggle } = useChecks();
  const done = id ? items.filter((_, n) => checks[`${id}:${n}`]).length : 0;
  return (
    <>
      {id && (
        <div className="rec-check" data-testid={`${slugify(id)}-progress`}>
          <span className="rec-check__bar"><i style={{ transform: `scaleX(${done / items.length})` }} /></span>
          <span className="xs font-semibold tabular-nums">{done}/{items.length} done</span>
        </div>
      )}
      <ol className={`rec-rows ${ordered ? "rec-rows--steps" : ""}`}>
        {items.map((i, n) => {
          const on = Boolean(id && checks[`${id}:${n}`]);
          const mapPin = typeof i.map_pin === "string" && MAP_PIN.test(i.map_pin) ? i.map_pin : null;
          const to = i.ref ? entityPath({ category: i.ref[0], slug: i.ref[1] }) : mapPin ? mapPath({ pin: mapPin }) : null;
          const testid = i.ref ? `record-link-${i.ref[0]}-${i.ref[1]}-${n}` : mapPin ? `record-map-pin-${mapPin}` : null;
          return (
            <li key={`${i.title}-${n}`} className="rec-row" data-done={on || undefined}>
              {id ? (
                <button type="button" role="checkbox" aria-checked={on} aria-label={`Mark done: ${i.title}`} className="rec-tick" onClick={() => toggle(`${id}:${n}`)} data-testid={`${slugify(id)}-tick-${n}`}>
                  {on ? <Check aria-hidden="true" /> : ordered ? n + 1 : null}
                </button>
              ) : ordered && <span className="rec-row__n">{n + 1}</span>}
              <span className="min-w-0 flex-1">
                {to ? <Link to={to} className="rec-link block font-medium" data-testid={testid}>{i.title}</Link> : <span className="block font-medium text-white">{i.title}</span>}
                {i.text && <span className="sm soft block mt-1">{i.text}</span>}
                <ClaimSource value={i.claim_source} />
              </span>
              {i.meta && <span className="rec-row__meta">{i.meta}</span>}{i.ref && <TierBadge entity={{category:i.ref[0],slug:i.ref[1]}} />}
            </li>
          );
        })}
      </ol>
    </>
  );
};

const Ref = ({ r, children }) =>
  r ? <Link to={entityPath({ category: r[0], slug: r[1] })} className="rec-link" data-testid={`record-link-${r[0]}-${r[1]}`}>{children} <TierBadge entity={{category:r[0],slug:r[1]}} /></Link> : children;

const More = ({ n }) => (n ? <p className="xs mute m-0">+ {n} more at the source</p> : null);

const tick_id = (tick, id, b) => `${b.key}`;

const Block = ({ b, id, tick }) => {
  if (b.t === "p") {
    const paragraph = <p className="body soft max-w-[62ch] m-0">{b.text}</p>;
    return b.claim_source ? <div>{paragraph}<ClaimSource value={b.claim_source} /></div> : paragraph;
  }
  if (b.t === "licensed-illustration") {
    const plate = b.kind === "map-plate";
    const path = plate ? /^gtatown\/[a-z0-9][a-z0-9-]+\.webp$/ : /^(?:gtadb|hq)\/[a-z0-9][a-z0-9-]+\.svg$/;
    const asset = path.test(b.asset) ? b.asset : null;
    if (!asset || !b.source || !b.alt) return null;
    return (
      <figure className="grid gap-3 m-0" data-testid="record-licensed-illustration">
        <img src={`${process.env.PUBLIC_URL || ""}/static/illustrations/${asset}`} alt={b.alt}
          loading="lazy" decoding="async" width={b.kind === "icon" ? 64 : plate ? 1400 : 720} height={b.kind === "icon" ? 72 : plate ? 375 : 360}
          className={b.kind === "icon" ? "w-16 h-auto max-w-full" : plate ? "block w-full max-w-[48rem] h-auto rounded-xl" : "block max-w-full h-auto rounded-xl"} />
        <figcaption className="grid gap-1">
          <span className="sm soft">{b.caption}</span>
          <div className="flex flex-wrap gap-2 items-baseline">
            <Credit source={b.source} />
            {plate && b.map_source && <Credit source={b.map_source} />}
            <ReferenceLink className="credit" href={b.source.licence_url} target="_blank" rel="noopener noreferrer">{b.source.licence}</ReferenceLink>
          </div>
        </figcaption>
      </figure>
    );
  }
  if (b.t === "sub") return <h3 className="d4 mt-2">{b.text}</h3>;
  if (b.t === "facts") return <dl className="grid gap-2 m-0 sm:grid-cols-2">{b.items.map(([k, v]) => <div key={k} className="field sm"><dt>{k}</dt><dd>{v}</dd></div>)}</dl>;
  if (b.t === "list" || b.t === "steps") return <><Rows items={b.items} ordered={b.t === "steps"} id={b.track !== false && tick && (b.t === "steps" || tick === "all") ? tick_id(tick, id, b) : null} /><More n={b.more} /></>;
  if (b.t === "table") {
    return (
      <>
        <div className="rec-table" tabIndex={0} role="region" aria-label={`Table: ${b.head.join(", ")}`}>
          <table>
            <thead><tr>{b.head.map((h) => <th key={h}>{h}</th>)}</tr></thead>
            <tbody>{b.rows.map((r, i) => <tr key={i}>{r.map((c, j) => <td key={j}>{TIER.test(c) ? <span className={`rec-tier rec-tier--${c}`}>{c}</span> : <Ref r={b.refs?.[c]}>{c}</Ref>}</td>)}</tr>)}</tbody>
          </table>
        </div>
        <More n={b.more} />
      </>
    );
  }
  if (b.t === "groups") {
    return (
      <div className="grid gap-2">
        {b.items.map((g, i) => (
          <details key={g.name} className="rec-fold" open={i === 0}>
            <summary data-testid={`${id}-group-${slugify(g.name)}`}><span className="font-medium">{g.name}</span><span className="count">{g.count}</span><ChevronDown aria-hidden="true" /></summary>
            <ul className="rec-prices">{g.rows.map(([k, v, r]) => <li key={k}><span><Ref r={r}>{k}</Ref></span><b>{v}</b></li>)}</ul>
          </details>
        ))}
      </div>
    );
  }
  if (b.t === "qa") {
    return (
      <div className="grid gap-2">
        {b.items.map((q, i) => (
          <details key={q.q} className="rec-fold">
            <summary data-testid={`${id}-question-${i}`}><span className="font-medium flex-1">{q.q}</span><ChevronDown aria-hidden="true" /></summary>
            <p className="sm soft m-0 px-[calc(var(--u)*5)] pb-[calc(var(--u)*5)] max-w-[70ch]">{q.a}</p>
          </details>
        ))}
      </div>
    );
  }
  return null;
};

export const RecordMetrics = ({ rec }) =>
  rec?.metrics?.length ? (
    <div className="rec-metrics" data-testid="record-metrics">
      {rec.metrics.map(([v, l]) => <div key={l} className="rec-metric"><span className="d3 grad-text">{v}</span><span className="xs mute uppercase tracking-[.08em] font-semibold">{l}</span></div>)}
    </div>
  ) : null;

export const RecordNav = ({ rec }) => {
  const [prefs] = usePrefs();
  const sections = visibleRecordSections(rec, prefs.spoilers);
  return <EditorialContents record sections={sections.map(s => ({ title: s.title, id: sid(s) }))} />;
};

export const RecordSections = ({ rec, startIndex = 0 }) => {
  const [prefs] = usePrefs();
  const sections = visibleRecordSections(rec, prefs.spoilers);
  return sections.length ? (
    <div className="editorial-flow" data-testid="record-sections">
      {sections.map((s, n) => (
        <section key={s.title} id={sid(s)} className={editorialSectionClass(s.title)} data-testid={`record-section-${slugify(s.title)}`}>
          <header className="flex items-baseline gap-3"><span className="rec-sec__n">{String(startIndex + n + 1).padStart(2, "0")}</span><h2 className="h2">{s.title}</h2></header>
          {s.blocks.map((b, i) => <Block key={i} b={{ ...b, key: `${rec.key}/${rec.slug}/${slugify(s.title)}/${i}` }} id={sid(s)} tick={TICK.includes(rec.key) ? "all" : "steps"} />)}
        </section>
      ))}
    </div>
  ) : null;
};

export const RecordSource = ({ rec }) =>
  rec ? (
    <div className="card p-[calc(var(--u)*5)] gap-3" data-testid="record-source">
      <Status value={rec.status} testid="record-source-status" />
      <p className="sm soft m-0">{rec.verification_note || (rec.status === "official" ? "Confirmed by an official source." : rec.status === "speculative" ? "Reported, not confirmed. Treat everything on this record as a claim." : "Community-sourced record. It can be corrected over time.")}</p>
      <Credit source={rec.source} />
      {rec.field_provenance && (
        <details className="rec-fold rec-fold--flat">
          <summary data-testid="record-field-provenance"><span className="xs font-semibold flex-1">Evidence by field</span><ChevronDown aria-hidden="true" /></summary>
          <ul className="grid gap-2 list-none m-0 p-0 pt-2">
            {Object.entries(rec.field_provenance).map(([field, source]) => (
              <li key={field} className="xs soft"><span className="capitalize">{field}</span>{source.value && <span>{": "}{source.value}</span>}{" · "}<ClaimSource value={source} /></li>
            ))}
          </ul>
        </details>
      )}
      {(rec.credits || []).map((c) => <ReferenceLink key={c.url} className="credit" href={c.url} target="_blank" rel="noopener noreferrer">{c.name} · {c.licence}</ReferenceLink>)}
      {rec.checked && <span className="xs mute">Checked {rec.checked}</span>}
      {rec.sources?.length > 0 && (
        <details className="rec-fold rec-fold--flat">
          <summary data-testid="record-sources-toggle"><span className="xs font-semibold flex-1">Cited by the source ({rec.sources.length})</span><ChevronDown aria-hidden="true" /></summary>
          <ul className="grid gap-2 list-none m-0 p-0 pt-2">{rec.sources.map((s) => <li key={s.url}><ReferenceLink className="credit" href={s.url} target="_blank" rel="noopener noreferrer">{s.name}</ReferenceLink></li>)}</ul>
        </details>
      )}
    </div>
  ) : null;
