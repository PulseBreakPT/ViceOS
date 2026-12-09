import { CHEAT_UNLOCK_SOURCE, cheatUnlock } from "@/lib/cheatUnlocks";
import { Link } from "react-router-dom";
import { Lock, MapPin } from "lucide-react";
import { cat, entityPath } from "@/lib/categories";
import { fmtDate } from "@/lib/api";
import { usePrefs } from "@/lib/store";
import { Bars, CompareButton, Credit, FavButton, Img, Tile } from "@/components/kit";
import { CheatCode } from "@/components/CheatCode";

const MEDIA = { characters: ["aspect-[4/3]", false], locations: ["aspect-[4/5]", true], outfits: ["aspect-[4/5]", true], radio: ["aspect-square", false], news: ["aspect-[16/9]", false] };
const GRADE = { Platinum: "#dfe7f5", Gold: "#f6c453", Silver: "#c3cbd6", Bronze: "#cf8f63" };
const NOUN = { brands: "models", gangs: "operations" };

const Masked = () => <span className="chip w-fit"><Lock aria-hidden="true" /> Spoiler hidden</span>;

export const EntityCard = ({ e, layout, compact = false }) => {
  const c = cat(e.category);
  const L = layout || c.layout;
  const [prefs] = usePrefs();
  const cardClass = `card card--hover${compact ? " catalogue-card--paired" : ""}`;
  const id = `${e.category}-${e.slug}`;
  const link = L === "cheats" ? null : <Link to={entityPath(e)} className="card__link" aria-label={e.masked ? `${e.name} — spoiler hidden` : e.name} data-testid={`card-link-${id}`} />;
  const fav = e.masked ? null : <span className="flex items-center gap-2 flex-none catalogue-card__actions">{e.record && <span className="chip chip--on" data-testid={`card-record-${id}`}>Full record</span>}<FavButton entity={e} className="relative z-[2]" /></span>;

  if (L === "media") {
    const [ratio, over] = MEDIA[e.category] || ["aspect-[4/5]", true];
    return (
      <article className={cardClass} data-testid={`card-${id}`}>
        <div className={`card__media ${ratio}`}>
          {e.image && !e.masked ? <Img src={e.image} w={720} alt={e.category === "characters" ? e.name : ""} className="absolute inset-0" /> : <Tile icon={c.icon} />}
          {e.category === "characters" && !e.masked && !e.image && <span className="absolute bottom-2 left-2 chip">Portrait pending</span>}
          {over && <div className="absolute inset-0 media-veil" />}
          {over && (
            <div className="absolute inset-x-0 bottom-0 p-[calc(var(--u)*5)]">
              <p className="d4">{e.category === "characters" ? e.facets.region : e.subtitle}</p>
              <h3 className="d3 mt-2">{e.name}</h3>
            </div>
          )}
        </div>
        {!over && (
          <div className="card__body flex-1">
            <p className="xs mute m-0">{e.category === "news" ? fmtDate(e.subtitle) : e.category === "characters" ? (e.masked ? "Spoiler hidden" : [e.facets.role, e.facets.region].filter(Boolean).join(" · ")) : e.subtitle}</p>
            <h3 className="h3 !text-white">{e.name}</h3>
            {e.masked ? <Masked /> : e.summary && <p className="sm soft line-clamp-2 m-0">{e.summary}</p>}
          </div>
        )}
        {link}
        <div className="absolute top-3 right-3 z-[2]">{fav}</div>
      </article>
    );
  }

  // Vehicles use a photo-first catalogue; detailed evidence lives on the record page.
  if (e.category === "vehicles" && L === "spec") {
    return (
      <article className={`card card--hover vehicle-card`} data-testid={`card-${id}`}>
        <figure className="card__media vehicle-card__media m-0">
          {e.image && !e.masked ? (
            <>
              <Img key={e.image} src={e.image} w={720} alt={e.name} className="absolute inset-0" />
              {e.image_caption && <figcaption className="vehicle-card__credit">{e.image_caption}</figcaption>}
            </>
          ) : (
            <>
              <Tile icon={c.icon} />
              {!e.masked && <span className="vehicle-card__credit">Photo pending</span>}
            </>
          )}
        </figure>
        <div className="vehicle-card__body">
          <h3 className="vehicle-card__title">{e.name}</h3>
          {e.masked ? <Masked /> : (
            <>
              <p className="vehicle-card__class">{e.facets.class || e.facets.type}</p>
              <p className="vehicle-card__brand">{e.subtitle}</p>
            </>
          )}
          {link}
          {!e.masked && (
            <div className="vehicle-card__actions">
              <CompareButton entity={e} />
              <FavButton entity={e} className="relative z-[2]" />
            </div>
          )}
        </div>
      </article>
    );
  }

  if (L === "spec" || L === "cheats") {
    return (
      <article className={cardClass} data-testid={`card-${id}`}>
        <div className="card__body flex-1 !gap-4">
          <div className="flex items-start justify-between gap-3 catalogue-card__spec-head">
            <div className="min-w-0">
              <p className="d4">{L === "cheats" ? e.subtitle : e.facets.class || e.facets.type}</p>
              <h3 className="d3 mt-2 break-words">{e.name}</h3>
              {L === "spec" && e.subtitle && <p className="sm soft mt-1 mb-0">{e.subtitle}</p>}
            </div>
            {fav}
          </div>
          {!e.masked && L === "cheats" && (
            <dl className="grid gap-3 m-0" data-testid={`cheat-description-${e.slug}`}>
              <div><dt className="d4 cheat-subtitle">What it does</dt><dd className="sm soft m-0 mt-1">{e.summary || "Effect not documented."}</dd></div>
              <div><dt className="d4 cheat-subtitle">How to unlock</dt><dd className="sm soft m-0 mt-1">{cheatUnlock(e.slug) || "Requirement not verified."}</dd></div>
              {cheatUnlock(e.slug) && <div><dt className="sr-only">Source</dt><dd className="m-0"><a className="credit relative z-[2]" href={CHEAT_UNLOCK_SOURCE} target="_blank" rel="noopener noreferrer">Unlock guide: PowerPyx</a></dd></div>}
            </dl>
          )}
          {e.masked ? <Masked /> : L === "cheats" ? <CheatCode extra={e.extra} platform={prefs.platform} testid={`cheat-code-${e.slug}`} /> : e.category !== "vehicles" && <Bars stats={e.stats} defs={c.stats} compact={compact} />}
          <div className="mt-auto pt-1 flex flex-wrap items-center justify-between gap-3">
            {L === "spec" && !e.masked ? <CompareButton entity={e} /> : <span />}
            <Credit source={e.source} />
          </div>
        </div>
        {link}
      </article>
    );
  }

  if (L === "sets") {
    return (
      <article className={cardClass} data-testid={`card-${id}`}>
        <div className="card__body flex-1">
          <div className="set-card__head">
            <span className="d2 set-card__count tabular-nums" style={{ color: e.colour }}>{e.count}</span>
            {fav}
          </div>
          <h3 className="h3 !text-white">{e.name}</h3>
          <p className="sm soft m-0">{e.summary}</p>
          <div className="mt-auto pt-2"><Credit source={e.source} /></div>
        </div>
        {link}
      </article>
    );
  }

  const eyebrow = e.category === "missions" ? [e.facets.type, e.subtitle].filter(Boolean).join(" · ") : e.subtitle;
  return (
    <article className={cardClass} data-testid={`card-${id}`}>
      <div className="card__body flex-1">
        <div className="flex items-start justify-between gap-3">
          <div className="min-w-0">
            <p className="xs mute uppercase tracking-[.08em] font-semibold m-0 flex items-center gap-2">
              {GRADE[e.facets.grade] && <i className="dot" style={{ background: GRADE[e.facets.grade] }} />}{eyebrow}
            </p>
            <h3 className="h3 !text-white mt-1">{e.name}</h3>
          </div>
          {fav}
        </div>
        {e.masked ? <Masked /> : e.summary && <p className="sm soft line-clamp-3 m-0">{e.summary}</p>}
        {!e.masked && e.image && ["shops", "clothing", "properties", "businesses", "animals", "landmarks", "activities"].includes(e.category) && e.image_caption === "Image © Rockstar Games" && (
          <figure className="m-0">
            <div className="card__media aspect-[16/9]">
              <Img src={e.image} w={720} alt="" className="absolute inset-0" />
            </div>
            <figcaption className="xs mute mt-2">{e.image_caption}</figcaption>
          </figure>
        )}
        <div className="mt-auto pt-2 flex flex-wrap items-center justify-between gap-2">
          <span className="flex flex-wrap gap-2">
            {e.count != null && <span className="chip">{e.count} {NOUN[e.category] || "entries"}</span>}
            {e.map && <span className="chip"><MapPin aria-hidden="true" /> On the map</span>}
            {e.category === "missions" && e.facets.protagonist && e.facets.protagonist !== "Unknown" && <span className="chip">{e.facets.protagonist}</span>}
          </span>
          <Credit source={e.source} />
        </div>
      </div>
      {link}
    </article>
  );
};
