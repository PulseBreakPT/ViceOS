import { ContextualVisual } from "@/components/ContextualVisual";
import { IFruitAvatar, IFruitCredit, hasIFruitAvatar } from "@/components/IFruitAvatar";
import { safeSummary, titleSize, uniqueEntries } from "@/lib/sssIntelligence.mjs";
import { entityOfficialGallery, entityOfficialImage, entityDisplayGallery, displayableEntityImage, routeBannerArt } from "@/lib/officialMedia";
import { DataUnavailable } from "@/components/RouteRecovery";
import { TierSort, useTierSort, isEquipment } from "@/components/TierSort";
import { TierBadge } from "@/components/TierBadge";
import { VehiclePhoto } from "@/components/VehiclePhoto";
import { ReferenceLink } from "@/components/PublisherSources";
import { Link } from "react-router-dom";
import { Eye, MapPin } from "lucide-react";
import { fmtDate, rs, useApi } from "@/lib/api";
import { cat, mapPath } from "@/lib/categories";
import { catalogPath, crumbsFor } from "@/lib/routes";
import { usePrefs } from "@/lib/store";
import { usePage } from "@/lib/page";
import { orderCategoryRecord, isTechnicalSection } from "@/lib/categoryDetail.mjs";
import { recordForSpoilerPreference } from "@/lib/recordVisibility.mjs";
import { blockFor } from "@/components/DetailBlocks";
import { Gallery } from "@/components/Lightbox";
import { ClaimSource, RecordMetrics, RecordNav, RecordSections, RecordSource } from "@/components/Record";
import { EntityCard } from "@/components/EntityCard";
import { Bars, CompareButton, Credit, Crumbs, Empty, FavButton, Img, Notice, Rail, ShareButton, Status } from "@/components/kit";

const SOURCE_TEXT = {
  official: "This entry is based on an official source. See the references and media credits for additional sources.",
  community: "Community-sourced data. It reflects what players have documented and can be corrected over time.",
};

const eyebrowFor = (e, c) => {
  if (e.category === "characters") return ["Character", e.facets.region].filter(Boolean).join(" · ");
  if (e.category === "news") return `News · ${fmtDate(e.subtitle)}`;
  if (e.category === "locations") return e.subtitle;
  return [c.one, e.subtitle].filter(Boolean).join(" · ");
};

const VEHICLE_REFERENCE = /^(specifications?|stats|where it ranks|parts and prices|head to head)$/i;

// Keep catalogue facts available without leading a vehicle profile with a spec sheet.
const VEHICLE_ORDER = [
  /^(overview|introduction|description|vehicle profile|about|progress entry)\b/i,
  /\b(performance|speed|acceleration|braking|handling|in-game stats)\b/i,
  /\b(obtain|acquisition|unlock|purchase|registration|ownership|how to get|how to find)\b/i,
  /\b(location|locations|spawn|where to look|where to find|start the search|appearance area)\b/i,
  /\b(design|inspiration|real.life|real.world)\b/i,
  /\b(customization|customisation|modifications|parts and prices|upgrades|tuning)\b/i,
  /\b(features|functionalities|capabilities|special|mechanics)\b/i,
  /\b(variant|variants|standout|editions)\b/i,
  /\b(comparison|head to head|where it ranks|ranking)\b/i,
  /\b(history|appearances|background)\b/i,
  /\b(trivia|curiosities|interesting facts)\b/i,
];
const vehicleRank = (title) => {
  const index = VEHICLE_ORDER.findIndex((pattern) => pattern.test(title));
  return index < 0 ? VEHICLE_ORDER.length : index;
};
const QUICK_FIELD = /^(?:price|purchase price|registration fee|reported registration fee|registration price|seats|seating|capacity|passenger capacity|drivetrain|drive type|drive|availability)$/i;

const splitVehicleRecord = (record, vehicle = false) => {
  if (!record) return [null, null];
  const editorial = [], technical = [];
  for (const section of record.sections || []) {
    const isTechnical = vehicle ? /^(specifications?|technical (reference|specifications|data)|hashes|internal identifiers|stats)$/i.test(section.title) : VEHICLE_REFERENCE.test(section.title);
    const target = isTechnical ? technical : editorial;
    const previous = target.find((s) => s.title === section.title);
    if (previous) previous.blocks.push(...section.blocks);
    else target.push({ ...section, blocks: [...section.blocks] });
  }
  if (vehicle) editorial.sort((a, b) => vehicleRank(a.title) - vehicleRank(b.title));
  return [
    editorial.length ? { ...record, sections: editorial } : null,
    technical.length ? { ...record, sections: technical } : null,
  ];
};

export default function Detail({ route, category, slug, dynamic }) {
  const c = cat(category);
  const tierSort = useTierSort(category);
  const [prefs, setPrefs] = usePrefs();
  const { data, error, mutate } = useApi(
    `/catalog/${category}/${encodeURIComponent(slug)}?spoilers=${prefs.spoilers}`,
    { keepPreviousData: false },
  );
  const rawEntity = data?.entity?.slug === slug && data.entity.category === category ? data.entity : null;
  const e = rawEntity ? {...rawEntity, image: entityOfficialImage(rawEntity)} : null;
  usePage(e ? (dynamic ? e.name : route.title) : null, e?.extra?.theme || route.theme);
  const home = dynamic ? route.path : catalogPath(category);

  if (!e && error && error.response?.status !== 404) return <div className="wrap page-head pb-24"><DataUnavailable retry={()=>mutate()} /></div>;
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

  if (category === "characters" && !e.masked) {
    const record = orderCategoryRecord(data.record, category);
    const images = entityDisplayGallery(e, [...(e.extra?.images || []), ...(record?.gallery || [])]).map(im => typeof im === "string" ? {src: im, alt: e.name} : im);
    const sections = (record?.sections || []).filter(s => prefs.spoilers || !s.spoiler).map(s => ({ ...s, blocks: s.blocks.filter(b => b.t === "p") })).filter(s => s.blocks.length);
    const relations = new Map();
    if (prefs.spoilers) {
      for (const relation of e.extra?.relations || []) relations.set(relation.slug, relation);
      for (const section of record?.sections || []) {
        if (section.title !== "Documented character connections") continue;
        for (const block of section.blocks) {
          if (block.t !== "list") continue;
          for (const item of block.items || []) {
            const [kind, targetSlug] = item.ref || [];
            if (kind === "characters" && targetSlug && targetSlug !== e.slug) {
              relations.set(targetSlug, { slug: targetSlug, name: item.title, source: item.claim_source });
            }
          }
        }
      }
    }
    const portrait = e.extra?.portrait_source;
    return (
      <article className="character-editorial wrap page-head" data-testid="detail-page">
        <Crumbs items={dynamic ? [...crumbsFor(route, true), [e.name]] : crumbsFor(route)} />
        <header className="character-editorial__header">
          <p className="d4">{e.facets.role || "Character"}{e.facets.region ? " · " + e.facets.region : ""}</p>
          {hasIFruitAvatar(e) ? <div className="flex items-center gap-3"><IFruitAvatar entity={e} size={48} /><h1 className="d1" data-testid="detail-title">{e.name}</h1></div> : <h1 className="d1" data-testid="detail-title">{e.name}</h1>}
          {e.status === "official" && e.subtitle && <p className="lead">{e.subtitle}</p>}
          <div className="flex flex-wrap gap-3"><FavButton entity={e} size="md" /><ShareButton /></div>
        </header>
        {images.length > 0 ? <Gallery images={images.slice(0, 1)} id="character-editorial-cover" cols="grid-cols-1" feature={false} /> : <div className="card p-6 text-center" data-testid="character-portrait-missing"><p className="d4">No verified portrait</p></div>}
        <div className="character-editorial__body">
          <ContextualVisual entity={e} />
          {sections.map(s => <section key={s.title}><h2 className="h2">{s.title}</h2>{s.blocks.map((b,i) => <div key={i}><p>{b.text}</p><ClaimSource value={b.claim_source} /></div>)}</section>)}
          {!sections.length && <section><h2 className="h2">Biography</h2><p>{e.summary || "No verified biography."}</p></section>}
          {relations.size > 0 && <section><h2 className="h2">Related characters</h2><div className="flex flex-wrap gap-2">{Array.from(relations.values(), r => <div key={r.slug}><Link to={`${catalogPath("characters")}/${r.slug}`} className="chip"><IFruitAvatar entity={{ category: "characters", slug: r.slug }} size={24} />{r.name}</Link>{r.source && <div><ClaimSource value={r.source} /></div>}</div>)}</div></section>}
          {e.extra?.quotes?.[0] && <blockquote className="quote grad-text">“{e.extra.quotes[0]}”</blockquote>}
          {images.length > 1 && <section><h2 className="h2">Gallery</h2><Gallery images={images.slice(1)} id="character-editorial-gallery" /></section>}
          <footer className="character-editorial__sources"><p className="xs mute">Sources</p>{(hasIFruitAvatar(e) || Array.from(relations.values()).some(r => hasIFruitAvatar({ category: "characters", slug: r.slug }))) && <IFruitCredit />}{(record?.sources || [e.source]).filter(Boolean).map(s => <ReferenceLink key={s.url} className="credit" href={s.url} target="_blank" rel="noreferrer">{s.name}</ReferenceLink>)}{images.length > 0 && <p className="xs mute">Artwork © Rockstar Games{portrait && <> · <ReferenceLink className="credit" href={portrait.url} target="_blank" rel="noreferrer">{portrait.name}</ReferenceLink></>}</p>}</footer>
        </div>
      </article>
    );
  }

  const pageBanner = !dynamic ? routeBannerArt(route) : null;
  const size = titleSize(e.name);
  const rec = e.masked ? null : orderCategoryRecord(recordForSpoilerPreference(data.record, prefs.spoilers), category);
  const lead = e.masked || e.category === "news" ? null : safeSummary(rec?.summary || e.summary);
  const vehicle = e.category === "vehicles" && !e.masked;
  const weapon = e.category === "weapons" && !e.masked;
  const editorialEquipment = vehicle || weapon;
  const [story, reference] = vehicle ? splitVehicleRecord(rec, true) : weapon && rec
    ? [ {...rec, sections: (rec.sections || []).filter(s => !isTechnicalSection(s))},
        {...rec, sections: (rec.sections || []).filter(isTechnicalSection)} ]
    : [rec, null];
  const fields = (e.fields || []).filter(([label]) => !(rec?.liveEditorialFields || []).includes(label));
  const quickFields = vehicle ? fields.filter(([label, value]) => QUICK_FIELD.test(label) && value != null && value !== "") : [];
  const technicalFields = vehicle ? fields.filter((field) => !quickFields.includes(field)) : fields;
  const recordGallery = (rec?.gallery || []).filter(im => displayableEntityImage(typeof im === "string" ? im : im?.src)).map(im => typeof im === "string" ? {src: im, alt: e.name} : im);
  const gallery = vehicle ? entityDisplayGallery(e, recordGallery).map(im => typeof im === "string" ? {src: im, alt: e.name} : im) : [];
  const overviewSections = vehicle ? (story?.sections || []).filter(s => vehicleRank(s.title) === 0) : [];
  const mainSections = vehicle ? (story?.sections || []).filter(s => vehicleRank(s.title) > 0 && vehicleRank(s.title) < 9) : [];
  const finalSections = vehicle ? (story?.sections || []).filter(s => vehicleRank(s.title) >= 9) : [];
  const storyPart = (sections) => sections.length ? { ...story, sections } : null;
  const showVehicleLead = lead && !overviewSections.some(s => s.blocks.some(b => b.t === "p" && b.text?.trim() === lead.trim()));
  const block = blockFor(e);
  const hasStats = c.stats && Object.keys(e.stats || {}).length > 0;
  const facets = Object.entries(e.facets || {}).filter(([k, v]) => v && c.facets.some(([key]) => key === k));
  const related = uniqueEntries(data.related).filter(r=>!r.masked&&(prefs.spoilers||!r.spoiler)&&!(r.category===e.category&&r.slug===e.slug)).slice(0,8);
  const links = data.links || [];
  const areas = data.areas || [];

  const specs = ((!editorialEquipment && hasStats) || technicalFields.length > 0) && (
    <>
      {!editorialEquipment && hasStats && (
        <div className="card p-[calc(var(--u)*5)]" data-testid="detail-stats">
          <h2 className="h3 mb-4">In-game stats</h2>
          <Bars stats={e.stats} defs={c.stats} />
          <p className="xs mute mt-4 mb-0">Stat bars use the game's 0 to 10 scale.</p>
        </div>
      )}
      {technicalFields.length > 0 && (
        <dl className={`grid gap-2 m-0 ${block ? "" : "sm:grid-cols-2"}`} data-testid="detail-fields">
          {technicalFields.map(([k, v]) => <div key={k} className="field sm"><dt>{k}</dt><dd>{v}</dd></div>)}
        </dl>
      )}
    </>
  );
  const sourceAttribution = e.map?.attribution || e.source;
  const sourceCards = (
    <>
      <RecordSource rec={rec} />
      <div className="card p-[calc(var(--u)*5)] gap-3" data-testid="detail-source">
        <Status value={e.status} testid="detail-status" />
        <p className="sm soft m-0">{e.verification_note || SOURCE_TEXT[e.status] || SOURCE_TEXT.community}</p>
        <Credit source={e.source} />
        {sourceAttribution?.licence_url && <ReferenceLink className="credit" href={sourceAttribution.licence_url} target="_blank" rel="noopener noreferrer">License</ReferenceLink>}
        {sourceAttribution?.adaptation && <p className="xs mute m-0">{sourceAttribution.adaptation}</p>}
        {e.map?.real_world && <ReferenceLink className="credit" href={e.map.real_world.url} target="_blank" rel="noopener noreferrer" data-testid="detail-real-world-link">{e.map.real_world.name} · Google Maps (community match)</ReferenceLink>}
        {e.image && e.status !== "official" && <span className="xs mute">Images © Rockstar Games</span>}
      </div>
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
              <span className="xs mute">{l.label}</span><span className="font-medium text-white truncate">{l.name}</span><TierBadge entity={l} />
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
      {e.masked && sourceCards}
    </>
  );

  const vehicleReference = editorialEquipment && (specs || reference?.sections?.length > 0 || rec?.metrics?.length > 0) ? (
    <details className="card p-[calc(var(--u)*5)] gap-3" data-testid={vehicle ? "vehicle-technical" : "weapon-technical"}>
      <summary className="cursor-pointer sm font-semibold">Technical reference</summary>
      <div className="grid gap-3 pt-4">
        <RecordMetrics rec={rec} />
        {specs}
        <RecordSections rec={reference} />
      </div>
    </details>
  ) : null;
  const leadBlock = ["cheats", "radio", "news", "guides", "locations", "outfits"].includes(category);
  const locationGallery = ["locations", "shops", "clothing", "weapons"].includes(category) && !e.masked ? entityOfficialGallery(e).filter(im => !rec?.gallery?.some(g => rs(typeof g === "string" ? g : g.src, 960) === rs(im.src, 960)) && (category === "weapons" || rs(e.image, 960) !== rs(im.src, 960))) : [];
  const cover = !e.masked && !["locations", "radio", "news", "outfits"].some(kind => kind === category && block) && !recordGallery.length && !locationGallery.length && e.image;
  const hasSidebar = Boolean(vehicle || (block && specs) || facets.length || links.length || areas.length || e.masked);
  const lane = vehicle ? (
    <div className="grid gap-[calc(var(--u)*5)]" data-testid="vehicle-editorial">
      {gallery.length > 0 ? (
        <section className="grid gap-3" aria-label="Vehicle cover">
          <Gallery images={gallery.slice(0, 1)} id={gallery.length === 1 ? "vehicle-gallery" : "vehicle-cover"} cols="grid-cols-1" feature={false} />
          <p className="xs mute m-0">{gallery[0].credit || "Rockstar Games edition imagery. The gallery shows the pictured edition configuration."}</p>
        </section>
      ) : <VehiclePhoto key={e.slug} entity={e} record={rec} />}
      {showVehicleLead && <section className="grid gap-3">{!overviewSections.length && <h2 className="h2">Overview</h2>}<p className="body soft max-w-[62ch] m-0" data-testid="detail-lead">{lead}</p></section>}
      <RecordSections rec={storyPart(overviewSections)} />
      <RecordSections rec={storyPart(mainSections)} startIndex={overviewSections.length} />
      {gallery.length > 1 && (
        <section className="grid gap-3" aria-label="Vehicle gallery">
          <h2 className="h3">Gallery</h2>
          <Gallery images={gallery.slice(1)} id="vehicle-gallery" cols={gallery.length === 2 ? "grid-cols-1" : undefined} feature={gallery.length > 2} />
          <p className="xs mute m-0">{gallery[0].credit || "Rockstar Games edition imagery. The gallery shows the pictured edition configuration."}</p>
        </section>
      )}
      {gallery.length > 0 && <VehiclePhoto key={e.slug} entity={e} record={rec} />}
      {rec?.configuration_gallery?.length > 0 && (
        <section className="grid gap-3" aria-label="Pictured configuration">
          <h2 className="h3">Pictured configuration</h2>
          <Gallery images={rec.configuration_gallery} id="vehicle-configuration-gallery" cols="grid-cols-1" feature={false} />
          <p className="xs mute m-0">{rec.configuration_gallery[0].caption} · Image © Rockstar Games</p>
        </section>
      )}
      <RecordSections rec={storyPart(finalSections)} startIndex={overviewSections.length + mainSections.length} />
      {vehicleReference}
    </div>
  ) : (block || specs || rec || cover || (weapon && hasStats)) && <>
    {!e.masked && recordGallery.length > 0 && (
      <section className="grid gap-3" aria-label="Dossier images" data-testid="detail-official-gallery">
        <Gallery images={recordGallery} id="detail-official-gallery" cols={recordGallery.length === 1 ? "grid-cols-1" : undefined} feature={false} />
        {recordGallery[0].credit && <p className="xs mute m-0">{recordGallery[0].credit}</p>}
      </section>
    )}
    {locationGallery.length > 0 && <section className="grid gap-3" aria-label="Official subject gallery"><h2 className="h3">Official screenshots</h2><Gallery images={locationGallery} id="location-local-gallery" /><p className="xs mute">{category === "weapons" ? "Official edition imagery depicts the personalized variants; some screenshots show both variants. " : ""}Images © Rockstar Games</p></section>}
    {cover && <div className="card"><div className="card__media aspect-[16/10]"><Img src={e.image} w={1280} alt={e.name} className="absolute inset-0 w-full h-full object-contain" /></div></div>}
    {leadBlock && block}
    {weapon && hasStats && (
      <div className="card p-[calc(var(--u)*5)]" data-testid="detail-stats">
        <h2 className="h3 mb-4">Performance</h2>
        <Bars stats={e.stats} defs={c.stats} />
        <p className="xs mute mt-4 mb-0">Stat bars use the game's 0 to 10 scale.</p>
      </div>
    )}
    <RecordSections rec={story} />
    {!leadBlock && block}
    {weapon ? vehicleReference : !block && specs}
  </>;

  return (
    <article data-testid="detail-page">
      <header className={`wrap page-head head${pageBanner ? " official-media-head" : ""}`}
        data-banner={pageBanner || undefined}
        style={pageBanner ? { "--scene": `url("${rs(pageBanner, 1600)}")`, "--scene-small": `url("${rs(pageBanner, 960)}")` } : undefined}>
        <Crumbs items={dynamic ? [
          ...crumbsFor(route, true),
          ...(vehicle && e.facets?.type ? [[e.facets.type, catalogPath(category)+"?f="+encodeURIComponent("type:"+e.facets.type)]] : []),
          [e.name]
        ] : crumbsFor(route)} />
        <p className="d4 mt-[calc(var(--u)*7)]" data-testid="detail-eyebrow">{eyebrowFor(e, c)}</p>
        <div className="flex items-start justify-between gap-3 mt-[calc(var(--u)*3)]"><h1 className={`${size} max-w-[18ch] min-w-0`} data-testid="detail-title">{e.name}</h1><TierBadge entity={e} large /></div>
        {!vehicle && lead && <p className="lead mt-[calc(var(--u)*6)] max-w-[30ch]" data-testid="detail-lead">{lead}</p>}
        <div className="flex flex-wrap items-center gap-3 mt-[calc(var(--u)*8)]">
          {!e.masked && <FavButton entity={e} size="md" />}
          <ShareButton />
          {hasStats && <CompareButton entity={e} full />}
          {e.map && <Link to={mapPath(e.map)} className="btn btn--ghost btn--sm" data-testid="detail-map-link"><MapPin aria-hidden="true" /> Show on map</Link>}
        </div>
        {!editorialEquipment && <RecordMetrics rec={rec} />}
        {!e.masked && e.extra?.trophyAccess && (
          <section aria-label="ViceOS trophy access review" className="card grid gap-2 p-4 mt-6 max-w-[44rem]" data-testid="trophy-access-review">
            <h2 className="h3">{e.extra.trophyAccess.title}</h2>
            <p className="sm soft m-0">{e.extra.trophyAccess.note}</p>
            <ClaimSource value={e.extra.trophyAccess.source} />
          </section>
        )}
        <RecordNav rec={story} />
        {e.masked && (
          <Notice status="unknown" className="mt-[calc(var(--u)*8)] max-w-[60rem]"
            action={<button type="button" className="btn btn--sm" onClick={() => setPrefs({ spoilers: true })} data-testid="detail-reveal-spoilers"><Eye aria-hidden="true" /> Reveal spoilers</button>}>
            This entry is hidden because its source flags it as a spoiler. Revealing switches spoilers on across the whole companion.
          </Notice>
        )}
      </header>
      {vehicle && (quickFields.length > 0 || hasStats) && (
        <div className="wrap vehicle-summary">
      {quickFields.length > 0 && (
        <section className="grid gap-3" aria-label="Quick information" data-testid="vehicle-quick-info">
          <h2 className="h3">Quick information</h2>
          <dl className="grid gap-2 m-0 sm:grid-cols-2">
            {quickFields.map(([label, value]) => <div key={label} className="field sm"><dt>{label}</dt><dd>{value}</dd></div>)}
          </dl>
        </section>
      )}
      {hasStats && (
        <div className="card p-[calc(var(--u)*5)]" data-testid="detail-stats">
          <h2 className="h3 mb-4">Performance</h2>
          <Bars stats={e.stats} defs={c.stats} />
          <p className="xs mute mt-4 mb-0">Stat bars use the game's 0 to 10 scale.</p>
        </div>
      )}
        </div>
      )}
      <ContextualVisual entity={e} wrap />

      {lane ? (
        <div className={`wrap grid gap-[var(--space-block)] ${hasSidebar ? "lg:grid-cols-[minmax(0,7fr)_minmax(0,4fr)]" : ""} mt-[var(--space-block)]`}>
          <div className="min-w-0 grid gap-[calc(var(--u)*3)] content-start">{lane}</div>
          {hasSidebar && <aside className="grid gap-[calc(var(--u)*3)] content-start lg:sticky lg:top-[calc(var(--header-h)+var(--u)*2)] self-start">{block && specs}{meta}</aside>}
        </div>
      ) : (
        hasSidebar && <div className="wrap mt-[var(--space-block)]"><div className="grid gap-[calc(var(--u)*3)] content-start max-w-[64rem]">{meta}</div></div>
      )}

      {related.length > 0 && (
        <section className="section">
          {isEquipment(category) && <div className="wrap mb-3"><TierSort value={tierSort.sort} onChange={tierSort.setSort} id="related-tier-sort" /></div>}
          <Rail title={vehicle ? "Related vehicles" : `More ${c.label.toLowerCase()}`} to={catalogPath(category)} id="detail-related" style={c.layout === "media" ? undefined : { "--col-lg": "31.6%" }}>
            {tierSort.items(related).map((r) => <EntityCard key={r.slug} e={r} />)}
          </Rail>
        </section>
      )}
      {!e.masked && (
        <footer className="wrap section" data-testid={vehicle ? "vehicle-sources" : "category-sources"}>
          <h2 className="h2 mb-4">Sources &amp; references</h2>
          <div className="grid gap-[calc(var(--u)*3)] sm:grid-cols-2">{sourceCards}</div>
        </footer>
      )}
    </article>
  );
}
