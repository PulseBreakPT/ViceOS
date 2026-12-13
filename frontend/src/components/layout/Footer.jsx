import { Link } from "react-router-dom";
import { useApi } from "@/lib/api";
import { useManifest } from "@/lib/routes";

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
      <div className="wrap py-[calc(var(--u)*7)] bg-[var(--t-950)]">
        <nav className="nav3-footer-primary" aria-label="Explore ViceOS"><Link to="/map">Map</Link><Link to="/guides">Guides</Link><Link to="/garage">Database</Link><Link to="/progress">Progress</Link></nav>
        <nav aria-label="Footer" className="flex flex-wrap items-center justify-center gap-2">
          <Link to="/sitemap" className="btn btn--ghost btn--sm" data-testid="footer-sitemap-link">All {m ? m.routes.length : ""} pages</Link>
          <Link to="/corrections" className="btn btn--ghost btn--sm">Report a correction</Link>
          <Link to="/corrections" className="btn btn--ghost btn--sm">Request media removal</Link>
          <Link to="/credits" className="btn btn--ghost btn--sm" data-testid="footer-credits-link">Credits</Link>
          <Link to="/privacy" className="btn btn--ghost btn--sm">Privacy</Link>
        </nav>
        <div className="mx-auto mt-5 grid gap-2 xs mute max-w-[85ch] text-center">
          <p className="m-0" data-testid="footer-disclaimer">
            Grand Theft Auto, Grand Theft Auto VI and all related names, logos and imagery are trademarks and copyrights of their respective owners.
            Media with a documented publication basis is credited where used. Official sources remain linked.
          </p>
          <p className="m-0 flex flex-wrap justify-center gap-x-4 gap-y-1">
            <a className="credit" href="https://gtatown.com/creators/data" target="_blank" rel="noopener noreferrer">Data: GTA Town</a>
            <a className="credit" href="https://github.com/fbritoferreira/gta6" target="_blank" rel="noopener noreferrer">Map data: Open GTA 6 Map · CC BY 4.0</a>
          </p>
          {synced && <p className="m-0" data-testid="footer-synced">Database last synced {new Date(synced).toLocaleDateString("en-US", { year: "numeric", month: "long", day: "numeric" })}.</p>}
        </div>
      </div>
    </footer>
  );
};
