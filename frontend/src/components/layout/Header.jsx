import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { Heart, Search, User } from "lucide-react";
import { useFavorites } from "@/lib/store";

export const Mark = ({ onClick, testid = "header-home-link" }) => (
  <Link to="/" className="mark" aria-label="GTA VI Companion, unofficial — home" onClick={onClick} data-testid={testid}>
    VI<small>ViceOS</small>
  </Link>
);

export const Header = ({ onMenu, onSearch, pinned }) => {
  const [state, setState] = useState({ hidden: false, veil: false });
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
      <div className="flex items-center gap-2 sm:gap-3">
        <button type="button" className="icon-btn" onClick={onSearch} aria-label="Search the companion" data-testid="header-search-button"><Search /></button>
        <Link to="/favorites" className="icon-btn relative !hidden sm:!inline-grid" aria-label={`Favorites, ${count} saved`} data-testid="header-favorites-link">
          <Heart />{count > 0 && <span className="badge-dot" data-testid="header-favorites-count">{count}</span>}
        </Link>
        <Link to="/account" className="icon-btn !hidden sm:!inline-grid" aria-label="Your dashboard on this device" data-testid="header-account-link"><User /></Link>
        <Link to="/map" className="btn !hidden md:!inline-flex" data-testid="header-map-cta">Open Map</Link>
        <button type="button" className="burger" onClick={onMenu} aria-label="Open menu" aria-haspopup="dialog" data-testid="header-menu-button"><i /><i /></button>
      </div>
    </header>
  );
};
