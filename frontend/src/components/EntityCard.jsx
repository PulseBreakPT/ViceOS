import { entityCardImage } from "@/lib/officialMedia";
import { TierBadge } from "@/components/TierBadge";
import { cheatUnlock } from "@/lib/cheatUnlocks";
import { Link } from "react-router-dom";
import { ChevronRight, Lock, MapPin } from "lucide-react";
import { cat, entityPath } from "@/lib/categories";
import { fmtDate } from "@/lib/api";
import { usePrefs } from "@/lib/store";
import { CompareButton, FavButton, Img, Tile } from "@/components/kit";
import { CheatCode } from "@/components/CheatCode";
import { Skyline, hasSkyline } from "@/components/Skyline";

const GRADE = { Platinum: "#dfe7f5", Gold: "#f6c453", Silver: "#c3cbd6", Bronze: "#cf8f63" };
const NOUN = { brands: "models", gangs: "operations" };
const CheatFields = ({ e, platform }) => <>
  <dl className="grid gap-3 m-0" data-testid={`cheat-description-${e.slug}`}>
    <div><dt className="d4 cheat-subtitle">What it does</dt><dd className="sm soft m-0 mt-1">{e.summary || "Effect not documented."}</dd></div>
    <div><dt className="d4 cheat-subtitle">How to unlock</dt><dd className="sm soft m-0 mt-1">{cheatUnlock(e.slug) || "Requirement not verified."}</dd></div>
  </dl>
  <CheatCode extra={e.extra} platform={platform} testid={`cheat-code-${e.slug}`} />
</>;
const Masked = () => <span className="chip w-fit"><Lock aria-hidden="true" /> Spoiler hidden</span>;

// Shared anatomy uses the existing vehicle-card design tokens and components.
export function CatalogueCard({ name, image, icon, eyebrow, subtitle, masked = false,
  testId, link, actions, children, badge, visual, className = "" }) {
  const shown = image && !masked;
  return (
    <article className={`card card--hover vehicle-card universal-card ${shown || visual ? "" : "is-bare"} ${masked ? "is-masked" : ""} ${className}`} data-testid={testId}>
      {badge}
      <div className="card__media vehicle-card__media">
        {shown ? <Img key={image} src={image} w={720} sizes="(max-width: 640px) 50vw, (max-width: 1024px) 33vw, 25vw" alt={name} className="absolute inset-0" /> : visual || <Tile icon={masked ? Lock : icon} />}
      </div>
      <div className="vehicle-card__body">
        <h3 className="vehicle-card__title">{name}</h3>
        {masked ? <Masked /> : <>
          {eyebrow && <p className="vehicle-card__class">{eyebrow}</p>}
          {subtitle && <p className="vehicle-card__brand">{subtitle}</p>}
          {children}
        </>}
        {link}
        {!masked && actions && <div className="vehicle-card__actions">{actions}</div>}
      </div>
    </article>
  );
}

export const EntityCard = ({ e, layout }) => {
  const c = cat(e.category);
  const image = entityCardImage(e);
  const L = layout || c.layout;
  const [prefs] = usePrefs();
  const id = `${e.category}-${e.slug}`;
  const facets = e.facets || {};
  const isCheat = L === "cheats" || (L === "text-list" && e.category === "cheats");
  const link = isCheat ? null : <Link to={entityPath(e)} className="card__link" aria-label={e.masked ? `${e.name} — spoiler hidden` : e.name} data-testid={`card-link-${id}`} />;
  const fav = <FavButton entity={e} className="relative z-[2]" />;
  // Without approved artwork the card shows the entry's own stats, never a stand-in picture.
  const skyline = !e.masked && c.stats && hasSkyline(e.stats, c.stats) ? <Skyline stats={e.stats} defs={c.stats} /> : null;

  // Compact lookup pages mount no artwork or placeholder media. The
  // original image stays available for any dossier or infographic using it.
  if (L === "text-list") {
    const labels = [...new Set([facets.category, facets.difficulty, facets.grade, facets.type].filter(Boolean))];
    return (
      <article className="card card--hover text-catalogue-row" data-testid={`card-${id}`}>
        <div className="text-catalogue-row__text">
          <h3 className="vehicle-card__title">{e.name}</h3>
          {e.masked ? <Masked /> : <>
            {labels.length > 0 && <p className="vehicle-card__class">{labels.join(" · ")}</p>}
            {!isCheat && e.summary && <p className="sm soft m-0">{e.summary}</p>}
            {(e.count != null || e.map || facets.missable === "Yes") && (
              <div className="universal-card__facts">
                {e.count != null && <span className="chip">{e.count} locations</span>}
                {e.map && <span className="chip"><MapPin aria-hidden="true" /> On the map</span>}
                {facets.missable === "Yes" && <span className="chip">Missable</span>}
              </div>
            )}
          </>}
        </div>
        <div className="text-catalogue-row__actions">
          {!e.masked && fav}
          {link && <ChevronRight className="text-catalogue-row__chevron" aria-hidden="true" />}
        </div>
        {link}
        {isCheat && !e.masked && <div className="text-catalogue-row__cheat"><CheatFields e={e} platform={prefs.platform} /></div>}
      </article>
    );
  }

  // Preserve the approved automotive card exactly, except inline credits.
  if (e.category === "vehicles" && L === "spec") {
    return (
      <article className={`card card--hover vehicle-card ${e.masked ? "is-masked" : ""}`} data-testid={`card-${id}`}>
        <TierBadge entity={e} className="entity-tier-badge--corner" />
        <div className="card__media vehicle-card__media">
          {image && !e.masked
            ? <Img key={image} src={image} w={720} sizes="(max-width: 640px) 50vw, (max-width: 1024px) 33vw, 25vw" alt={e.name} className="absolute inset-0" />
            : skyline || <Tile icon={e.masked ? Lock : c.icon} />}
        </div>
        <div className="vehicle-card__body">
          <h3 className="vehicle-card__title">{e.name}</h3>
          {e.masked ? <Masked /> : (
            <>
              <p className="vehicle-card__class">{facets.class || facets.type}</p>
              <p className="vehicle-card__brand">{e.subtitle}</p>
              {e.image && e.image_caption && !/^(?:image|photo|artwork)\s*(?:©|credit)|^©|^data:/i.test(e.image_caption) && <div className="vehicle-card__attribution"><span>{e.image_caption}</span></div>}
            </>
          )}
          {link}
          {!e.masked && (
            <div className="vehicle-card__actions">
              <CompareButton entity={e} />
              {fav}
            </div>
          )}
        </div>
      </article>
    );
  }

  const compare = L === "spec" && ["weapons", "vehicles"].includes(e.category);
  const eyebrow = e.category === "news" ? fmtDate(e.subtitle)
    : e.category === "characters" ? [facets.role, facets.region].filter(Boolean).join(" · ")
    : e.category === "missions" ? [facets.type, e.subtitle].filter(Boolean).join(" · ")
    : facets.class || facets.type || facets.grade || (L === "cheats" ? e.subtitle : c.one);
  const subtitle = e.category === "characters" || e.category === "news" || e.category === "missions" || e.subtitle === eyebrow ? null : e.subtitle;
  const actions = <>{compare ? <CompareButton entity={e} /> : <span aria-hidden="true" />}{fav}</>;

  return (
    <CatalogueCard name={e.name} image={image} visual={skyline} icon={c.icon} eyebrow={eyebrow} subtitle={subtitle}
      masked={e.masked} testId={`card-${id}`} link={link} actions={actions} badge={<TierBadge entity={e} className="entity-tier-badge--corner" />}
      className={`catalogue-card--paired ${L === "cheats" ? "universal-card--cheat" : ""}`}>
      {L === "cheats" ? <CheatFields e={e} platform={prefs.platform} /> : <>
        {e.category === "weapons" && image?.startsWith("viceos-official:") && <p className="xs mute m-0">Official edition imagery</p>}
        {e.summary && !compare && <p className="sm soft line-clamp-2 m-0 universal-card__summary">{e.summary}</p>}
        {(e.count != null || e.map || e.record || GRADE[facets.grade] || (e.category === "missions" && facets.protagonist && facets.protagonist !== "Unknown")) && (
          <div className="universal-card__facts">
            {GRADE[facets.grade] && <span className="chip"><i className="dot" style={{ background: GRADE[facets.grade] }} />{facets.grade}</span>}
            {e.count != null && <span className="chip">{e.count} {NOUN[e.category] || (L === "sets" ? "locations" : "entries")}</span>}
            {e.map && <span className="chip"><MapPin aria-hidden="true" /> On the map</span>}
            {e.record && <span className="chip chip--on" data-testid={`card-record-${id}`}>Full record</span>}
            {e.category === "missions" && facets.protagonist && facets.protagonist !== "Unknown" && <span className="chip">{facets.protagonist}</span>}
          </div>
        )}
      </>}
    </CatalogueCard>
  );
};
