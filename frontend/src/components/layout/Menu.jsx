import { useEffect, useRef, useState } from "react";
import * as Dialog from "@radix-ui/react-dialog";
import { Link, useLocation } from "react-router-dom";
import { ArrowLeft, ChevronRight, Eye, EyeOff, Search, Sparkles, X } from "lucide-react";
import { useApi } from "@/lib/api";
import { usePrefs } from "@/lib/store";
import { resolve, tid, useManifest } from "@/lib/routes";
import { groupCount, menuCount, menuDescription, menuEntries, menuGroupFor, MENU_GROUPS } from "@/lib/menuGroups";
import { Mark } from "@/components/layout/Header";
import { PlatformToggle } from "@/components/kit";

const SINGULAR = { pages: "page", entries: "entry", pins: "pin" };
const Count = ({ value }) => value && (
  <span className="nav-count">
    <strong>{value[0].toLocaleString("en-US")}</strong><small>{value[0] === 1 ? SINGULAR[value[1]] : value[1]}</small>
  </span>
);

const RouteList = ({ routes, pathname, onPick, meta }) => (
  <ul className="nav-route-list">
    {routes.map(r => (
      <li key={r.path}>
        <Link to={r.path} onClick={onPick} aria-current={pathname === r.path ? "page" : undefined}
          className="nav-route" data-testid={`menu-link-${tid(r.path)}`}>
          <span>
            <b>{r.title}</b>{menuDescription(r) && <small>{menuDescription(r)}</small>}
          </span>
          <Count value={menuCount(r, meta)} />
        </Link>
      </li>
    ))}
  </ul>
);

export const Menu = ({ open, onOpenChange, onSearch, initialGroup }) => {
  const manifest = useManifest();
  const { data: meta } = useApi(open ? "/meta" : null);
  const { pathname } = useLocation();
  const [prefs, setPrefs] = usePrefs();
  const [picked, setPicked] = useState(initialGroup);
  const groupButtons = useRef({});
  const back = useRef(null);
  const panelTitle = useRef(null);
  const opener = useRef(null);
  const focusBack = useRef(false);

  useEffect(() => {
    if (open) setPicked(initialGroup);
  }, [open, initialGroup]);
  useEffect(() => {
    if (picked && focusBack.current) {
      const keyboard = focusBack.current === "keyboard";
      focusBack.current = false;
      if (back.current?.offsetWidth) back.current.focus();
      else if (keyboard) panelTitle.current?.focus();
    }
  }, [picked]);

  if (!manifest) return null;
  const close = () => onOpenChange(false);
  const resolved = resolve(pathname);
  const current = menuGroupFor(resolved.route || resolved.parent);
  const group = MENU_GROUPS.find(g => g.id === (picked || (pathname === "/" ? "map" : current))) || MENU_GROUPS[0];
  const entries = menuEntries(group, manifest);
  const pick = (id, keyboard) => { focusBack.current = keyboard ? "keyboard" : "pointer"; setPicked(id); };

  return (
    <Dialog.Root open={open} onOpenChange={onOpenChange}>
      <Dialog.Portal>
        <Dialog.Content className="menu" aria-describedby={undefined} data-testid="site-menu"
          onOpenAutoFocus={() => { opener.current = document.activeElement; }}
          onCloseAutoFocus={e => { if (opener.current instanceof HTMLElement) { e.preventDefault(); opener.current.focus(); } }}>
          <Dialog.Title className="sr-only">Site menu</Dialog.Title>
          <div className="wrap">
            <div className="menu__bar">
              <Mark onClick={close} testid="menu-home-link" />
              <div className="menu__quick">
                <button type="button" className="icon-btn" onClick={() => { close(); onSearch(); }} aria-label="Search the companion" data-testid="menu-search-button"><Search /></button>
                <Dialog.Close className="icon-btn" aria-label="Close menu" data-testid="menu-close-button"><X /></Dialog.Close>
              </div>
            </div>
            <div className={`nav-dashboard${picked ? " nav-dashboard--drilled" : ""}`}>
              <nav className="nav-groups" aria-label="Primary">
                <ul>
                  {MENU_GROUPS.map(g => (
                    <li key={g.id}>
                      <button type="button" className="nav-group" ref={el => { groupButtons.current[g.id] = el; }}
                        onClick={e => pick(g.id, e.detail === 0)} data-active={group.id === g.id ? "true" : undefined}
                        aria-controls="viceos-menu-panel" data-testid={`menu-group-${g.id}`}>
                        <span><b>{g.label}</b><small>{g.description}</small></span>
                        <Count value={groupCount(g, menuEntries(g, manifest), meta)} />
                        <ChevronRight aria-hidden="true" size={16} />
                      </button>
                    </li>
                  ))}
                </ul>
              </nav>
              <nav id="viceos-menu-panel" className="nav-details" aria-label={group.label} data-testid="menu-panel">
                <button type="button" className="chip nav-details__back" ref={back} onClick={() => { setPicked(null); requestAnimationFrame(() => groupButtons.current[group.id]?.focus()); }}>
                  <ArrowLeft aria-hidden="true" /> All sections
                </button>
                <h2 className="nav-details__title" tabIndex={-1} ref={panelTitle}>{group.label}</h2>
                <RouteList routes={entries.featured} pathname={pathname} onPick={close} meta={meta} />
                <div className="nav-branches" key={group.id}>
                  {entries.remaining.map(s => (
                    <details key={s.id}>
                      <summary><b>{s.label}</b><Count value={[s.routes.length, "pages"]} /><ChevronRight aria-hidden="true" size={16} /></summary>
                      <RouteList routes={s.routes} pathname={pathname} onPick={close} meta={meta} />
                    </details>
                  ))}
                </div>
              </nav>
            </div>
            <div className="nav-preferences" data-testid="menu-preferences">
              <button type="button" className="chip" aria-pressed={prefs.spoilers} onClick={() => setPrefs({ spoilers: !prefs.spoilers })} data-testid="pref-spoilers-toggle">
                {prefs.spoilers ? <Eye aria-hidden="true" /> : <EyeOff aria-hidden="true" />} Spoilers {prefs.spoilers ? "shown" : "hidden"}
              </button>
              <button type="button" className="chip" aria-pressed={prefs.motion} onClick={() => setPrefs({ motion: !prefs.motion })} data-testid="pref-motion-toggle">
                <Sparkles aria-hidden="true" /> Motion {prefs.motion ? "on" : "off"}
              </button>
              <PlatformToggle />
              <Link to="/sitemap" onClick={close} className="chip" data-testid="menu-sitemap-link">All pages</Link>
            </div>
          </div>
        </Dialog.Content>
      </Dialog.Portal>
    </Dialog.Root>
  );
};
