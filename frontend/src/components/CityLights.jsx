import { Link } from "react-router-dom";

const share = (n, total) => (total ? Math.max(0, Math.min(1, n / total)) : 0);

// Completion as a city at dusk. Every category is one building of the same height;
// its windows light from the ground up as entries are ticked, and the sun climbs with
// the overall percentage. All tallies are also written out.
export const CityLights = ({ comp, id, testId, tallyId, note = "Stored on this device only.", left = false, children }) => {
  const pct = comp?.pct || 0;
  return (
    <section className="city" style={{ "--done": pct / 100 }} aria-label="Overall progress" data-testid={testId}>
      <div className="city__sum">
        <p className="city__pct" data-testid="gauge-percent">{pct > 0 && pct < 0.1 ? "<0.1" : pct < 10 && pct > 0 ? (Math.floor(pct * 10) / 10).toFixed(1) : Math.floor(pct)}%</p>
        <p className="city__tally" data-testid={tallyId}>{comp ? `${comp.got.toLocaleString()} of ${comp.total.toLocaleString()}` : "Loading progress…"}</p>
        <p className="city__note">{note}</p>
        {children}
      </div>
      <ul className="city__blocks" role="list">
        {(comp?.rows || []).map((r) => (
          <li key={r.key}>
            <Link to={r.to} className="city__lot" data-testid={`${id}-${r.key}`}>
              <span className="city__tower" data-lit={r.n > 0 || undefined} style={{ "--p": share(r.n, r.total) }} aria-hidden="true"><i /></span>
              <span className="city__name">{r.label}</span>
              <span className="city__count" data-testid={`${id}-${r.key}-tally`}>{left ? `${(r.total - r.n).toLocaleString()} left` : `${r.n.toLocaleString()} / ${r.total.toLocaleString()}`}</span>
            </Link>
          </li>
        ))}
      </ul>
    </section>
  );
};
