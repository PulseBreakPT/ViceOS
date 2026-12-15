import { useId, useState } from "react";
import { Link } from "react-router-dom";
import { ReferenceLink } from "@/components/PublisherSources";
import { changedPinHref, changedPinWasFound, filterMapPinChanges, mapPinHistory } from "@/lib/mapPinChangeHistory.mjs";

export default function MapPinChangeLog({ done }) {
  const filterId = useId();
  const [query, setQuery] = useState("");
  const [foundOnly, setFoundOnly] = useState(false);
  const rows = filterMapPinChanges(query, foundOnly, done);

  return (
    <details className="section" data-testid="map-pin-change-history">
      <summary className="d3 cursor-pointer">Map pin change history</summary>
      <div className="editorial-flow max-w-[64rem] mt-4">
        <h3 className="d4 m-0">{mapPinHistory.title}</h3>
        <p className="sm soft m-0">
          <time dateTime={mapPinHistory.date}>13 December 2026</time>{" · "}
          From {mapPinHistory.before} to {mapPinHistory.after}. {mapPinHistory.change}
          {" "}Old bookmarks and existing marks still work.
        </p>
        <div className="grid gap-3">
          <label htmlFor={filterId} className="label">Filter by pin name or ID</label>
          <input id={filterId} type="search" className="input" value={query} onChange={(e) => setQuery(e.target.value.slice(0, 100))} maxLength={100} data-testid="map-history-search" />
          <label className="sm soft flex items-center gap-2">
            <input type="checkbox" checked={foundOnly} onChange={(e) => setFoundOnly(e.target.checked)} data-testid="map-history-found-only" />
            Show only pins marked as found on this device
          </label>
        </div>
        <p className="xs mute m-0" role="status">{rows.length} matching pins.</p>
        {rows.length ? (
          <ul className="grid gap-2 list-none m-0 p-0" data-testid="map-history-results">
            {rows.map(row => (
              <li key={row.id} className="flex flex-wrap items-baseline gap-x-3">
                <Link to={changedPinHref(row.id)} aria-label={`Open ${row.name} (${row.id}) on the map`} data-testid={`map-history-${row.id}`}>{row.name}</Link>
                <span className="xs mute">{row.id}</span>
                {changedPinWasFound(row.id, done) && <span className="xs soft">Found on this device</span>}
              </li>
            ))}
          </ul>
        ) : <p className="sm soft m-0">{foundOnly ? "No found pins match these filters." : "No recorded pin changes match this search."}</p>}
        <p className="xs mute m-0">
          <ReferenceLink className="credit" href={mapPinHistory.revision}>ViceOS change record</ReferenceLink>{" · "}
          <ReferenceLink className="credit" href={mapPinHistory.source}>Open GTA 6 Map</ReferenceLink>{" · "}
          <ReferenceLink className="credit" href={mapPinHistory.licence}>CC BY 4.0</ReferenceLink>{" · Names adapted by ViceOS."}
        </p>
      </div>
    </details>
  );
}
