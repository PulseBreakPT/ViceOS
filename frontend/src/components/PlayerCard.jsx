import { usePrefs, useFavorites, useProfile } from "@/lib/store";

const LEAD = { jason: "Jason", lucia: "Lucia", both: "Jason & Lucia" };

// The visitor's own card, filled only from what this browser stores.
export const PlayerCard = ({ comp, brief = false, children }) => {
  const [profile] = useProfile();
  const [prefs] = usePrefs();
  const { favs } = useFavorites();
  const facts = [
    ["Protagonist", LEAD[profile.lead] || LEAD.both],
    ["Controller", prefs.platform === "xbox" ? "Xbox" : "PS5"],
    ...(brief ? [] : [["Favorites", Object.keys(favs).length.toLocaleString()],
      ["Completion", comp ? `${comp.pct.toFixed(1)}%` : "—"]]),
  ];
  return (
    <section className="pass" aria-label="Your player card" data-testid="player-card">
      <p className="pass__kind">Leonida player card</p>
      <p className="pass__name">{profile.name || "Player"}</p>
      <dl className="pass__facts" data-brief={brief || undefined}>{facts.map(([k, v]) => <div key={k}><dt>{k}</dt><dd>{v}</dd></div>)}</dl>
      {children}
    </section>
  );
};
