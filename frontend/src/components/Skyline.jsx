const SHORT = { speed: "Spd", acceleration: "Acc", handling: "Hnd", offroad: "Off", strength: "Str", damage: "Dmg", fire_rate: "Rate", accuracy: "Acc", range: "Rng" };
const known = (stats, defs) => defs.filter(([key]) => typeof stats?.[key] === "number" && Number.isFinite(stats[key]));

export const hasSkyline = (stats, defs = []) => known(stats, defs).length > 0;

// The documented 0–10 stat bars drawn as a Leonida skyline. Every tower starts
// at zero and shares one scale, so two skylines can be compared by eye.
export function Skyline({ stats, defs = [], large = false }) {
  const rows = known(stats, defs);
  if (!rows.length) return null;
  const top = Math.max(...rows.map(([key]) => stats[key]));
  const label = rows.map(([key, name]) => `${name} ${stats[key].toFixed(1)}`).join(", ");
  return (
    <div className={`skyline${large ? " skyline--large" : ""}`} {...(large ? {} : { role: "img", "aria-label": `Stats out of 10: ${label}` })}>
      {rows.map(([key, name]) => {
        const value = Math.max(0, Math.min(10, stats[key]));
        const meter = large ? { role: "meter", "aria-label": name, "aria-valuemin": 0, "aria-valuemax": 10, "aria-valuenow": stats[key] } : {};
        return (
          <div className="skyline__lot" key={key} data-top={stats[key] === top || undefined}>
            <div className="skyline__air" {...meter}>
              <span className="skyline__tower" style={{ "--v": value / 10 }}>{large && <b>{stats[key].toFixed(1)}</b>}</span>
            </div>
            <span className="skyline__name" data-short={SHORT[key] || name} aria-hidden="true"><i>{name}</i></span>
          </div>
        );
      })}
    </div>
  );
}
