import { Link } from "react-router-dom";
import { useApi } from "@/lib/api";
import { tid, useManifest } from "@/lib/routes";

const PLACES = ["Vice City", "Leonida Keys", "Grassrivers", "Port Gellhorn", "Ambrosia", "Mount Kalaga"];

export const Footer = () => {
  const { data: meta } = useApi("/meta");
  const m = useManifest();
  const synced = meta?.synced_at || meta?.seeded_at;
  return (
    <footer className="relative z-[3] mt-[calc(var(--u)*30)]" data-testid="site-footer">
      <div className="ticker" aria-hidden="true" data-testid="footer-ticker">
        <div className="ticker__run">{[0, 1].map((k) => <span key={k}>{PLACES.map((p) => <b key={p}>{p}</b>)}</span>)}</div>
      </div>
      <Link to="/about" className="banner" data-testid="footer-unofficial-banner">
        Unofficial fan project · Not affiliated with Rockstar Games
      </Link>
      <div className="wrap py-[calc(var(--u)*16)] bg-[var(--t-950)]">
        <div className="grid gap-[calc(var(--u)*10)] lg:grid-cols-[minmax(0,3fr)_minmax(0,9fr)]">
          <div>
            <p className="mark">VI<small>Companion</small></p>
            <p className="sm soft max-w-[40ch] mt-5">
              A fan-made encyclopedia for Grand Theft Auto VI. Favorites, game scores and progress are stored on this device only — there are no accounts.
            </p>
            <Link to="/sitemap" className="btn btn--ghost btn--sm mt-5" data-testid="footer-sitemap-link">All {m ? m.routes.length : ""} pages</Link>
          </div>
          <nav aria-label="Footer" className="grid grid-cols-2 sm:grid-cols-3 xl:grid-cols-4 gap-x-6 gap-y-10">
            {(m?.sections || []).map((s) => (
              <div key={s.id}>
                <p className="d4 mb-3"><Link to={s.hub} className="text-inherit no-underline hover:text-white" data-testid={`footer-section-${s.id}`}>{s.label}</Link></p>
                <ul className="list-none m-0 p-0 grid gap-2">
                  {s.routes.filter((p) => p !== s.hub).slice(0, s.id === "site" ? 11 : 6).map((p) => (
                    <li key={p}><Link to={p} className="tap sm soft hover:text-white transition-colors" data-testid={`footer-link-${tid(p)}`}>{m.byPath[p].title}</Link></li>
                  ))}
                </ul>
              </div>
            ))}
          </nav>
        </div>
        <div className="mt-[calc(var(--u)*14)] grid gap-3 xs mute max-w-[110ch]">
          <p className="m-0" data-testid="footer-disclaimer">
            GTA VI Companion is an unofficial fan project. It is not affiliated with, endorsed by or sponsored by Rockstar Games or Take-Two Interactive.
            Grand Theft Auto, Grand Theft Auto VI and all related names, logos and imagery are trademarks and copyrights of their respective owners.
            Official images and audio previews are loaded directly from rockstargames.com.
          </p>
          <p className="m-0 flex flex-wrap gap-x-4 gap-y-1">
            <a className="credit" href="https://www.rockstargames.com/VI" target="_blank" rel="noopener noreferrer">Official site: Rockstar Games</a>
            <a className="credit" href="https://gtatown.com/creators/data" target="_blank" rel="noopener noreferrer">Data: GTA Town</a>
            <a className="credit" href="https://github.com/fbritoferreira/gta6" target="_blank" rel="noopener noreferrer">Map data: Open GTA 6 Map · CC BY 4.0</a>
            <Link className="credit" to="/credits" data-testid="footer-credits-link">Credits</Link>
          </p>
          {synced && <p className="m-0" data-testid="footer-synced">Database last synced {new Date(synced).toLocaleDateString("en-US", { year: "numeric", month: "long", day: "numeric" })}.</p>}
        </div>
      </div>
    </footer>
  );
};
