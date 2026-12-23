const share = (n, total) => (total ? Math.max(0, Math.min(1, n / total)) : 0);
const pct = (v) => (v == null ? "—" : `${v.toFixed(1)}%`);

// Two players, one street: each category holds a building for each of them, same height, same scale.
export const CityDuel = ({ rows, friend, you, own, theirs }) => (
  <section className="city city--duel" style={{ "--done": .3 }} aria-label={`${you} and ${friend.n}, category by category`}>
    <div className="duel__score">
      <div data-testid="compare-you"><p className="duel__who">{you}</p><p className="city__pct">{pct(own)}</p></div>
      <div data-testid="compare-them"><p className="duel__who duel__who--them">{friend.n}</p><p className="city__pct">{pct(theirs)}</p></div>
    </div>
    <ul className="city__blocks" role="list">
      {rows.map((r) => {
        const f = friend.r.find((x) => x[0] === r.key);
        const fair = f && f[2] === r.total;
        return (
          <li key={r.key} className="city__lot" data-testid={fair ? `compare-row-${r.key}` : undefined}>
            <div className="duel__pair" aria-hidden="true">
              <span className="city__tower" data-lit={(fair && r.n > 0) || undefined} style={{ "--p": fair ? share(r.n, r.total) : 0 }}><i /></span>
              <span className="city__tower city__tower--them" data-lit={(fair && f[1] > 0) || undefined} style={{ "--p": fair ? share(f[1], f[2]) : 0 }}><i /></span>
            </div>
            <span className="city__name">{r.label}</span>
            {fair ? (
              <span className="duel__result">
                <span>{r.n === f[1] ? "Level" : r.n > f[1] ? `${you} ahead` : `${friend.n} ahead`}</span>
                <span className="duel__count"><span className="sr-only">{you}: </span>{r.n.toLocaleString()} / {r.total.toLocaleString()}</span>
                <span className="duel__count duel__count--them"><span className="sr-only">{friend.n}: </span>{f[1].toLocaleString()} / {f[2].toLocaleString()}</span>
              </span>
            ) : <span className="duel__result">Different catalogue totals or missing category; excluded from comparison.</span>}
          </li>
        );
      })}
    </ul>
  </section>
);
