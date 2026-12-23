import { Link } from "react-router-dom";
import { MapPin } from "lucide-react";
import { money } from "@/lib/api";
import { validTake } from "@/lib/pageIntelligence.mjs";

export const takeText = (t) => (t.min === t.max ? money(t.min) : `${money(t.min)} – ${money(t.max)}`);
const short = (n) => (n >= 1000 ? `$${Math.round(n / 1000)}K` : `$${n}`);
// The axis ends on a round number, so every gridline is a readable amount.
export const takeScale = (items) => {
  const most = Math.max(0, ...items.filter(validTake).map((t) => t.max));
  const step = [5000, 10000, 25000, 50000, 100000, 250000, 500000].find((n) => most / n <= 5) || Math.max(1, most / 5);
  const ticks = Math.max(1, Math.ceil(most / step));
  return { max: step * ticks, ticks: Array.from({ length: ticks + 1 }, (_, i) => step * i) };
};

// Documented take ranges on one shared scale starting at $0: the band runs from
// the lowest to the highest reported take. The amounts are always written out too.
export const TakeLedger = ({ scale, actions = "5.2rem", children, ...rest }) => (
  <div className="ledger" style={{ "--ticks": scale.ticks.length - 1, "--actions": actions }} {...rest}>
    <div className="ledger__axis" aria-hidden="true">
      <div>{scale.ticks.map((n) => <span key={n} style={{ "--at": n / scale.max }}>{short(n)}</span>)}</div>
    </div>
    {children}
  </div>
);

export const TakeRow = ({ t, id, scale, place, figure, note = true, linkId, children }) => {
  const map = `/map?pin=${encodeURIComponent(t.id)}`;
  return (
    <article className="take" data-testid={`${id}-${t.id}`}>
      <div className="take__who">
        {place != null && <span className="take__place" aria-hidden="true">{place}</span>}
        <div className="min-w-0">
          <h3 className="take__name">{linkId ? <Link to={map} data-testid={linkId}>{t.name}</Link> : t.name}</h3>
          <p className="take__facts">{[t.kind, t.area, t.security && `${t.security} security`, t.gang].filter(Boolean).join(" · ")}</p>
        </div>
      </div>
      <div className="take__plot" aria-hidden="true">
        {validTake(t) && <span className="take__band" style={{ "--from": t.min / scale.max, "--to": t.max / scale.max }} />}
      </div>
      <div className="take__sum">{figure || takeText(t)}{figure && <small>{takeText(t)}</small>}</div>
      {note && t.text && <p className="take__note">{t.text}</p>}
      {!linkId && <div className="take__actions">
        <Link to={map} className="chip" aria-label={`Show ${t.name} on the map`} data-testid={`${id}-map-${t.id}`}><MapPin aria-hidden="true" /> Map</Link>
        {children}
      </div>}
    </article>
  );
};
