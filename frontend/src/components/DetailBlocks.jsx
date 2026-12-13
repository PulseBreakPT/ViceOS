import { mapLayerHref } from "@/lib/mapLayers.mjs";
import { TierSort, useTierSort } from "@/components/TierSort";
import { TierBadge } from "@/components/TierBadge";
import { ReferenceLink } from "@/components/PublisherSources";
import { Link } from "react-router-dom";
import { ArrowRight, ArrowUpRight, MapPin, Play } from "lucide-react";
import { mapPath } from "@/lib/categories";
import { catalogPath } from "@/lib/routes";
import { usePrefs } from "@/lib/store";
import { StationButton, useAudio } from "@/lib/audio";
import { Img, PlatformToggle } from "@/components/kit";
import { Gallery } from "@/components/Lightbox";
import { entityDisplayGallery, displayableEntityImage } from "@/lib/officialMedia";
import { CheatCode } from "@/components/CheatCode";
import { EditorialContents, editorialSectionClass } from "@/components/Record";
import { slugify } from "@/lib/categories";

const clock = (s) => `${Math.floor(s / 60)}:${String(s % 60).padStart(2, "0")}`;
const SETS = ["collectibles", "activities", "robberies"];

const Character = ({ x }) => (
  <div className="grid gap-[calc(var(--u)*12)]">
    <p className="body max-w-[54ch] m-0" data-testid="detail-intro">{x.intro}</p>
    <Gallery images={x.images.slice(0, 1)} id="detail-gallery-lead" cols="grid-cols-2" />
    {x.quotes?.[0] && <blockquote className="quote grad-text" data-testid="detail-quote">“{x.quotes[0]}”</blockquote>}
    <div>
      <h2 className="lead">{x.heading}</h2>
      <p className="body soft mt-[calc(var(--u)*5)] max-w-[54ch] mb-0">{x.body}</p>
    </div>
    {x.images.length > 1 && <Gallery images={x.images.slice(1)} id="detail-gallery" />}
  </div>
);

const Region = ({ e, x }) => (
  <div className="grid gap-[calc(var(--u)*10)]">
    <p className="body max-w-[54ch] m-0" data-testid="detail-intro">{x.body}</p>
    <Gallery images={entityDisplayGallery(e, x.images || [])} id="detail-gallery" />
  </div>
);

const Radio = ({ e, x }) => {
  const { play } = useAudio();
  const art = displayableEntityImage(x.art) ? x.art : e.image;
  const background = displayableEntityImage(x.background) ? x.background : null;
  return (
    <div className="grid gap-[calc(var(--u)*8)]">
      <div className="card justify-end min-h-[22rem]">
        {background && <Img src={background} w={1280} alt="" className="absolute inset-0 w-full h-full object-cover" />}
        <div className="absolute inset-0 media-veil" />
        <div className="relative flex flex-wrap items-end gap-[calc(var(--u)*5)] p-[calc(var(--u)*6)]">
          {art && <Img src={art} w={320} alt={`${x.name} station art`} className="w-[calc(var(--u)*34)] h-[calc(var(--u)*34)] rounded-[var(--radius)] object-contain" />}
          <div className="flex-1 min-w-[12rem]">
            <p className="d4">Hosted by</p>
            <p className="h2 !text-white mt-1">{x.hosts}</p>
            <StationButton station={x} className="btn mt-[calc(var(--u)*5)]" label="Play preview" />
          </div>
        </div>
      </div>
      <div className="flex flex-wrap gap-3" data-testid="station-sources">
        <ReferenceLink className="credit" href={x.source} target="_blank" rel="noopener noreferrer">Station preview on Rockstar</ReferenceLink>
        <ReferenceLink className="credit" href="https://www.rockstargames.com/VI/credits" target="_blank" rel="noopener noreferrer">Full game credits</ReferenceLink>
        {x.announcement && <ReferenceLink className="credit" href={x.announcement} target="_blank" rel="noopener noreferrer">Vice City Dreamin’ announcement</ReferenceLink>}
      </div>
      {x.tracks?.length > 0 && (
        <div>
          <h2 className="h2 mb-[calc(var(--u)*4)]">Heard in the preview</h2>
          <ol className="list-none m-0 p-0 grid gap-2">
            {x.tracks.map((t, i) => (
              <li key={t.title}>
                <button type="button" className="check" onClick={() => play(x, t.at)} aria-label={`Play the preview from ${t.title} by ${t.artist}`} data-testid={`radio-track-${i}`}>
                  <span className="xs mute tabular-nums w-10">{clock(t.at)}</span>
                  <span className="min-w-0 flex-1"><span className="block font-medium truncate">{t.title}</span><span className="xs soft block truncate">{t.artist}</span></span>
                  <Play className="w-4 h-4 flex-none" aria-hidden="true" />
                </button>
              </li>
            ))}
          </ol>
        </div>
      )}
    </div>
  );
};

const News = ({ e, x }) => (
  <div className="grid gap-[calc(var(--u)*6)]">
    {e.image && <div className="card"><div className="card__media aspect-[16/9]"><Img src={e.image} w={1280} alt="" className="absolute inset-0" /></div></div>}
    <p className="body soft max-w-[54ch] m-0">{x.summary || "The release is documented in Rockstar’s original announcement."}</p>
    {x.related && <Link className="textlink self-start" to={x.related.path}>{x.related.label}</Link>}
    <ReferenceLink className="btn w-fit" href={x.href} target="_blank" rel="noopener noreferrer" sourceLabel="Rockstar Newswire" data-testid="news-external-link">Read on Rockstar Newswire <ArrowUpRight aria-hidden="true" /></ReferenceLink>
  </div>
);

const Cheat = ({ x }) => {
  const [prefs] = usePrefs();
  const has = x.inputs?.length > 0;
  return (
    <div className="grid gap-[calc(var(--u)*4)]">
      <div className="card p-[calc(var(--u)*6)] gap-[calc(var(--u)*5)]" data-testid="cheat-code-card">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <h2 className="h2">Button code</h2>
          {has && <PlatformToggle />}
        </div>
        <CheatCode extra={x} platform={prefs.platform} large />
        {!has && <p className="sm soft m-0">No confirmed button code.</p>}
      </div>
      <div className="card p-[calc(var(--u)*6)]">
        <h2 className="h3 mb-3">How to enter it</h2>
        <ol className="sm soft list-decimal pl-5 m-0 grid gap-2">
          <li>Bring out the in-game phone.</li>
          <li>Hold both shoulder buttons shown above.</li>
          <li>Press the D-pad sequence in order.</li>
        </ol>
        <p className="xs mute mt-4 mb-0">Cheats appear under Progress once the story is finished, and each one has its own unlock challenge.</p>
        <Link to="/guides/how-cheats-work" className="btn btn--ghost btn--sm w-fit mt-5" data-testid="cheat-guide-link">How cheats work <ArrowRight className="nudge" aria-hidden="true" /></Link>
      </div>
    </div>
  );
};

const Brand = ({ e, x }) => {
  const kind = e.facets.type === "Weapons" ? "weapons" : "vehicles";
  const tierSort = useTierSort(kind);
  return (
    <div>
      <h2 className="h2 flex items-center gap-3 mb-[calc(var(--u)*4)]">Line-up <span className="count">{e.count}</span></h2>
      <div className="mb-3"><TierSort value={tierSort.sort} onChange={tierSort.setSort} id="brand-tier-sort" /></div>
      <div className="grid-auto" style={{ "--min": "14rem" }}>
        {tierSort.items(x.models.map(m => ({...m, category:m.category || kind}))).map((m) => (
          <Link key={m.slug} to={`${catalogPath(m.category)}/${m.slug}`} className="hit" data-testid={`brand-model-${m.slug}`}><span className="truncate">{m.name}</span><TierBadge entity={m} /></Link>
        ))}
      </div>
      <Link to={`${catalogPath(kind)}?f=${encodeURIComponent(`manufacturer:${e.name}`)}`} className="btn btn--ghost w-fit mt-[calc(var(--u)*6)]" data-testid="brand-catalog-link">
        Browse with stats <ArrowRight className="nudge" aria-hidden="true" />
      </Link>
    </div>
  );
};

const Gang = ({ x }) => (
  <div>
    <h2 className="h2 flex items-center gap-3 mb-[calc(var(--u)*4)]">Known operations <span className="count">{x.operations.length}</span></h2>
    <div className="grid gap-[calc(var(--u)*3)]">
      {x.operations.map((o) => (
        <article key={o.pin} className="card p-[calc(var(--u)*5)] gap-3">
          <h3 className="d3">{o.name}</h3>
          <p className="sm soft m-0">{o.text}</p>
          <div className="flex flex-wrap items-center gap-2">
            {o.security && <span className="chip">Security: {o.security}</span>}
            {o.take && <span className="chip">Take: {o.take}</span>}
            <Link to={mapPath({ pin: o.pin })} className="chip chip--on" data-testid={`gang-operation-map-${o.pin}`}><MapPin aria-hidden="true" /> Show on map</Link>
          </div>
        </article>
      ))}
    </div>
  </div>
);

const Guide = ({ x }) => (
  <div className="grid gap-[calc(var(--u)*6)]" data-testid="guide-body">
    <EditorialContents sections={x.sections.map((s, i) => ({ title: s.h, id: `guide-${i}-${slugify(s.h)}` }))} />
    <div className="editorial-flow">
    {x.sections.map((s, i) => (
      <section key={s.h} id={`guide-${i}-${slugify(s.h)}`} className={editorialSectionClass(s.h)}>
        <h2 className="lead">{s.h}</h2>
        <div className="grid gap-4">
          {s.p.map((p) => <p key={p.slice(0, 40)} className="body soft max-w-[58ch] m-0">{p}</p>)}
        </div>
      </section>
    ))}
    </div>
    <div className="flex flex-wrap gap-3">
      {x.links.map((l) => <Link key={l.to} to={l.to} className="btn" data-testid={`guide-link-${l.to.slice(1).replace(/\//g, "-")}`}>{l.label} <ArrowRight className="nudge" aria-hidden="true" /></Link>)}
    </div>
  </div>
);

const MapSet = ({ e, x }) => (
  <div className="card items-start p-[calc(var(--u)*7)] gap-[calc(var(--u)*4)]" data-testid="set-summary">
    <span className="d1" style={{ color: e.colour }}>{e.count}</span>
    <p className="h2 !text-white m-0">map markers in this layer</p>
    <p className="body soft max-w-[46ch] m-0">The map opens the full layer, which may include multiple sets or alternate locations. Markers are not a count of unique in-game objectives or a 100% requirement.</p>
    <div className="flex flex-wrap gap-3">
      <Link to={mapLayerHref(x.kind)} className="btn" data-testid="set-map-link"><MapPin aria-hidden="true" /> View on the map</Link>
      <Link to="/track" className="btn btn--ghost" data-testid="set-tracker-link">Open the checklist</Link>
    </div>
  </div>
);

export const blockFor = (e) => {
  const x = e.extra || {};
  if (e.masked) return null;
  if (e.category === "characters") return <Character x={x} />;
  if (e.category === "locations" && x.images) return <Region e={e} x={x} />;
  if (e.category === "radio" && !x.creditsOnly) return <Radio e={e} x={x} />;
  if (e.category === "news") return <News e={e} x={x} />;
  if (e.category === "outfits" && x.images?.length) return <Gallery images={x.images.map((src) => ({ src, alt: e.name }))} id="detail-gallery" />;
  if (e.category === "cheats") return <Cheat x={x} />;
  if (e.category === "brands" && x.models?.length) return <Brand e={e} x={x} />;
  if (e.category === "gangs" && x.operations?.length) return <Gang x={x} />;
  if (e.category === "guides" && x.sections) return <Guide x={x} />;
  if (SETS.includes(e.category) && x.kind) return <MapSet e={e} x={x} />;
  return null;
};
