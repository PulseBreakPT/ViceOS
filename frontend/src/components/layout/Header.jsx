import { useEffect, useState } from "react";
import { Link, NavLink, useLocation } from "react-router-dom";
import { Heart, LayoutGrid, Map, Search, TreePalm, User } from "lucide-react";
import { useFavorites } from "@/lib/store";

export const Mark = ({ onClick, testid = "header-home-link" }) => (
  <Link to="/" className="mark" aria-label="ViceOS, unofficial GTA VI companion — home" onClick={onClick} data-testid={testid}>
    <span className="mark__sun" aria-hidden="true"><TreePalm /></span>
    <span className="mark__type">Vice<span>OS</span></span>
  </Link>
);

export const Header = ({ onMenu, onSearch, pinned }) => {
  const [state, setState] = useState({ hidden: false, veil: false });
  const { pathname } = useLocation();
  useEffect(() => {
    let last = window.scrollY;
    const on = () => {
      const y = window.scrollY;
      const hidden = y > last && y > 260;
      const veil = y > 24;
      last = y;
      setState((s) => (s.hidden === hidden && s.veil === veil ? s : { hidden, veil }));
    };
    window.addEventListener("scroll", on, { passive: true });
    return () => window.removeEventListener("scroll", on);
  }, []);
  const count = Object.keys(useFavorites().favs).length;
  return (
    <header className="header wrap" data-testid="site-header"
      data-scroll-hidden={state.hidden && !pinned ? "true" : "false"}
      style={{ transform: state.hidden && !pinned ? "translateY(-165%)" : "none", "--header-veil": state.veil || pinned ? 1 : 0 }}>
      <Mark />
      <nav className="masthead-nav" aria-label="Main pages">
        <NavLink to="/" end>Home</NavLink>
        <NavLink to="/explore">World</NavLink>
        <NavLink to="/garage">Garage</NavLink>
        <NavLink to="/guides">Guides</NavLink>
        <NavLink to="/track">Checklist</NavLink>
        <NavLink to="/news">News</NavLink>
      </nav>
      <div className="masthead-actions">
        <button type="button" className="icon-btn" onClick={onSearch} aria-label="Search the companion" aria-haspopup="dialog" aria-keyshortcuts="/ Control+k Meta+k" data-testid="header-search-button"><Search /></button>
        <Link to="/favorites" className="icon-btn relative !hidden sm:!inline-grid" aria-label={`Favorites, ${count} saved`} data-testid="header-favorites-link">
          <Heart />{count > 0 && <span className="badge-dot" data-testid="header-favorites-count">{count}</span>}
        </Link>
        <Link to="/account" className="icon-btn !hidden sm:!inline-grid" aria-label="Your dashboard on this device" data-testid="header-account-link"><User /></Link>
        {pathname === "/" || pathname === "/map" ? (
          <Link to="/sitemap" className="btn btn--ghost !hidden md:!inline-flex" data-testid="header-index-link"><LayoutGrid aria-hidden="true" /> All pages</Link>
        ) : (
          <Link to="/map" className="btn !hidden md:!inline-flex" data-testid="header-map-cta"><Map aria-hidden="true" /> Open map</Link>
        )}
        <button type="button" className="burger" onClick={onMenu} aria-label="Open menu" aria-haspopup="dialog" data-testid="header-menu-button"><i /><i /></button>
      </div>
    </header>
  );
};
