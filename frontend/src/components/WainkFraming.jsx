import { useId, useState } from "react";
import { Link } from "react-router-dom";
import { ReferenceLink } from "@/components/PublisherSources";
import { findWainkFrame, wainkFrames } from "@/lib/wainkFrames.mjs";

function Viewfinder({ frame }) {
  const titleId = useId();
  const x = frame.key === "vice-city-sign" ? 183 : 160;
  const y = frame.key === "vice-city-sign" ? 104 : 91;
  return (
    <svg viewBox="0 0 320 144" role="img" aria-labelledby={titleId} className="w-full max-w-[24rem]" style={{ display: "block", maxWidth: "100%" }}>
      <title id={titleId}>{frame.alt}</title>
      <rect x="1" y="1" width="318" height="142" rx="14" fill="#141223" stroke="#9692ae" />
      {frame.key === "old-goliath" ? (
        <g fill="#4a4177" stroke="#c1b6ff" strokeWidth="2">
          <path d="M142 116L153 74 167 74 178 116Z" />
          <path d="M90 73Q102 46 125 52Q138 23 159 39Q179 23 195 50Q224 47 230 73Q218 79 90 73Z" />
        </g>
      ) : frame.key === "vice-city-sign" ? (
        <g fill="#c1b6ff" strokeWidth="0">
          <text x="160" y="96" textAnchor="middle" fontFamily="sans-serif" fontSize="30" fontWeight="700" letterSpacing="2">VICE CITY</text>
          <path d="M81 105h158v3H81z" />
        </g>
      ) : (
        <g fill="#4a4177" stroke="#c1b6ff" strokeWidth="2">
          <ellipse cx="160" cy="114" rx="48" ry="12" />
          <ellipse cx="160" cy="94" rx="53" ry="12" />
          <ellipse cx="160" cy="74" rx="43" ry="11" />
          <ellipse cx="160" cy="54" rx="35" ry="10" />
        </g>
      )}
      <path d="M44 48V26h24m184 0h24v22m0 48v22h-24m-184 0H44V96" fill="none" stroke="#f0ebff" strokeWidth="2" />
      <circle cx={x} cy={y} r="8" fill="#141223" stroke="#fff4b6" strokeWidth="2" />
      <path d={`M${x - 3} ${y}h6m-3 -3v6`} stroke="#fff4b6" strokeWidth="1.5" />
    </svg>
  );
}

export function WainkFraming() {
  const selectId = useId();
  const headingId = useId();
  const [picked, setPicked] = useState(wainkFrames[0].key);
  const frame = findWainkFrame(picked) || wainkFrames[0];
  return (
    <section className="editorial-section" aria-labelledby={headingId} data-testid="waink-framing">
      <h2 className="d3" id={headingId}>Frame the right WAiNK target</h2>
      <p className="sm soft m-0">Three documented scans. The diagrams are original aiming cues, not screenshots or maps to scale.</p>
      <label htmlFor={selectId} className="label">Choose a scan</label>
      <select id={selectId} className="input w-full max-w-[24rem]" value={picked} onChange={(event) => setPicked(event.target.value)}>
        {wainkFrames.map((item) => <option key={item.key} value={item.key}>{item.name}</option>)}
      </select>
      <div className="grid gap-3" aria-live="polite">
        <h3 className="d4 m-0">{frame.name} · {frame.place}</h3>
        <Viewfinder frame={frame} />
        <p className="sm soft m-0"><strong>Stand:</strong> {frame.approach}</p>
        <p className="sm soft m-0"><strong>Aim:</strong> {frame.aim} Bring the scan marker into the brackets and use the scan prompt.</p>
        <p className="sm soft m-0"><strong>Check:</strong> Look for the named result, then open Progress → Collections → WAiNK Locations → {frame.list} and match the exact entry.</p>
        <div className="flex flex-wrap gap-2">
          <Link className="btn btn--ghost btn--sm" to={`/map?pin=${frame.pin}`}>Open map pin</Link>
          <ReferenceLink className="btn btn--ghost btn--sm" href={frame.source} target="_blank" rel="noreferrer">{frame.sourceLabel}</ReferenceLink>
          {frame.footage && <ReferenceLink className="btn btn--ghost btn--sm" href={frame.footage} target="_blank" rel="noreferrer">Open gameplay timestamp</ReferenceLink>}
        </div>
      </div>
    </section>
  );
}
