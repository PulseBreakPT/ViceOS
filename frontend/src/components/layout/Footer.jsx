import { Link } from "react-router-dom";
import "./Footer.css";

const LINKS = [
  ["About", "/about", "footer-unofficial-banner"],
  ["Report an error", "/corrections", "footer-link-corrections"],
  ["All pages", "/sitemap", "footer-sitemap-link"],
  ["Credits", "/credits", "footer-credits-link"],
  ["Privacy", "/privacy", "footer-link-privacy"],
  ["Terms", "/terms", "footer-link-terms"],
];

export const Footer = () => (
  <footer className="utility-footer" data-testid="site-footer">
    <div className="wrap utility-footer__inner">
      <nav aria-label="Site information">
        <ul className="utility-footer__links">
          {LINKS.map(([label, path, testId]) => (
            <li key={path}><Link to={path} data-testid={testId}>{label}</Link></li>
          ))}
        </ul>
      </nav>
      <p className="utility-footer__attribution">
        <a href="https://gtatown.com/creators/data" target="_blank" rel="noopener noreferrer">Data: GTA Town</a>
        <a href="https://github.com/fbritoferreira/gta6" target="_blank" rel="noopener noreferrer">Map: Open GTA 6 Map</a>
        <a href="https://creativecommons.org/licenses/by/4.0/" target="_blank" rel="noopener noreferrer">CC BY 4.0</a>
        <Link to="/licence/data" data-testid="footer-link-licence-data">Data license</Link>
      </p>
      <p className="utility-footer__legal" data-testid="footer-disclaimer">
        An unofficial fan project, not affiliated with Rockstar Games or Take-Two Interactive.
        Grand Theft Auto names, logos and media belong to their respective owners.
      </p>
    </div>
  </footer>
);
