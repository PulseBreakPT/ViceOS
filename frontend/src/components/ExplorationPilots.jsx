import { useState } from "react";
import { ReferenceLink } from "@/components/PublisherSources";
import { fieldFinder, filterSightings, findTrip, sightings, tripPlanner, tripStops } from "@/lib/explorationPilots.mjs";

const hours = Array.from({ length: 24 }, (_, i) => String(i).padStart(2, "0"));
const SourceLink = ({ href, children }) => (
  <ReferenceLink href={href} target="_blank" rel="noreferrer" className="btn btn--ghost btn--sm w-fit">{children}</ReferenceLink>
);

function WildlifeClock() {
  const [species, setSpecies] = useState("");
  const [hour, setHour] = useState("");
  const [includeUnknown, setIncludeUnknown] = useState(true);
  const rows = filterSightings({ species, hour, includeUnknown });
  return (
    <section className="editorial-section" aria-labelledby="field-clock-title" data-testid="wildlife-clock">
      <h2 className="d3" id="field-clock-title">Wildlife clock: documented sightings</h2>
      <p className="sm soft m-0">Four observations to get started. An hour match is not a spawn window or a guarantee. A sighting with no exact time is shown separately.</p>
      <div className="grid gap-3 sm:grid-cols-2">
        <label><span className="label">Animal</span><select className="input w-full" value={species} onChange={(e) => setSpecies(e.target.value)}>
          <option value="">All documented animals</option>{sightings.map((row) => <option value={row.id} key={row.id}>{row.name}</option>)}
        </select></label>
        <label><span className="label">In-game clock hour</span><select className="input w-full" value={hour} onChange={(e) => setHour(e.target.value)}>
          <option value="">Any documented hour</option>{hours.map((value) => <option key={value} value={value}>{value}:00–{value}:59</option>)}
        </select></label>
      </div>
      <label className="sm soft flex flex-wrap items-center gap-2"><input type="checkbox" checked={includeUnknown} onChange={(e) => setIncludeUnknown(e.target.checked)} /> Include sightings with no exact time</label>
      <div className="grid gap-2" aria-live="polite">
        {rows.length ? rows.map((row) => (
          <div className="field sm" key={row.id}><strong>{row.name}</strong><p className="m-0">{row.when} · {row.deck}</p><SourceLink href={row.source}>PowerPyx field guide</SourceLink></div>
        )) : <p className="sm soft m-0">No matching observation in this sample. That does not mean the animal cannot appear.</p>}
      </div>
      <SourceLink href={fieldFinder}>Open the fuller community wildlife finder</SourceLink>
    </section>
  );
}

function TransitDirections() {
  const [from, setFrom] = useState("");
  const [to, setTo] = useState("");
  const trip = findTrip(from, to);
  return (
    <section className="editorial-section" aria-labelledby="transit-directions-title" data-testid="transit-directions">
      <h2 className="d3" id="transit-directions-title">Check a documented trip</h2>
      <p className="sm soft m-0">Try one of the recorded directions below. This sample is not a complete network or a live timetable.</p>
      <div className="grid gap-3 sm:grid-cols-2">
        <label><span className="label">From stop</span><select className="input w-full" value={from} onChange={(e) => setFrom(e.target.value)}>
          <option value="">Choose an origin</option>{tripStops.map((x) => <option key={x}>{x}</option>)}
        </select></label>
        <label><span className="label">To stop</span><select className="input w-full" value={to} onChange={(e) => setTo(e.target.value)}>
          <option value="">Choose a destination</option>{tripStops.map((x) => <option key={x}>{x}</option>)}
        </select></label>
      </div>
      <div className="grid gap-2" aria-live="polite">
        {trip ? <><strong>{trip.service}</strong><p className="sm soft m-0">{trip.note}</p><SourceLink href={trip.source}>See the community route evidence</SourceLink></>
          : from && to ? <p className="sm soft m-0">{from === to ? "Choose two different stops." : "This direction is not covered in the ViceOS sample. Check the network planner below instead."}</p>
          : <p className="sm soft m-0">Example: try Draper Island to Port Gellhorn, or Waxman Island to Dalton Island.</p>}
      </div>
      <SourceLink href={tripPlanner}>Plan another trip on GTA6transit</SourceLink>
    </section>
  );
}

export function ExplorationPilot({ path }) {
  if (path === "/guides/wildlife-fieldwork") return <WildlifeClock />;
  if (path === "/guides/fast-travel") return <TransitDirections />;
  return null;
}
