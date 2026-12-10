import { useState } from "react";
import * as Dialog from "@radix-ui/react-dialog";
import { Link, useLocation } from "react-router-dom";
import { ChevronRight, Eye, EyeOff, Search, Sparkles, X } from "lucide-react";
import { useApi } from "@/lib/api";
import { MENU_GROUPS, groupCount, menuCount, menuDescription, menuEntries, menuGroupFor } from "@/lib/menuGroups";
import { usePrefs } from "@/lib/store";
import { resolve, tid, useManifest } from "@/lib/routes";
import { Mark } from "@/components/layout/Header";
import { PlatformToggle } from "@/components/kit";
import { InstallMenuAction } from "@/components/layout/InstallPromotion";

const SubNav = ({ entries, meta, pathname, onPick, className = "", prefix, id }) => (
  <ul id={id} className={`menu-list ${className}`} data-testid={`${prefix}-list`}>
    {entries.map((r, i) => {
      const count = menuCount(r, meta);
      return (
        <li key={r.path} style={{ "--i": i }}>
          <Link to={r.path} onClick={onPick} className={pathname === r.path ? "is-active" : ""}
            aria-current={pathname === r.path ? "page" : undefined} data-testid={`${prefix}-link-${tid(r.path)}`}>
            <span className="min-w-0">
              {r.title}
              {i < 5 && menuDescription(r) && <small className="menu-note">{menuDescription(r)}</small>}
            </span>
            {count && <span className="count menu-count" aria-label={`${count[0]} ${count[1]}`}>{count[0].toLocaleString("en-US")}</span>}
            {r.status === "sheet" && <i className="pip" title="Open sheet" aria-label="Open sheet" />}
          </Link>
        </li>
      );
    })}
  </ul>
);

export const Menu = ({ open, onOpenChange, onSearch, onCloseAutoFocus }) => {
  const m = useManifest();
  const { data: meta } = useApi("/meta");
  const { pathname } = useLocation();
  const [prefs, setPrefs] = usePrefs();
  const [picked, setPicked] = useState(null);
  const close = () => { setPicked(null); onOpenChange(false); };
  if (!m) return null;
  const here = resolve(pathname);
  const preferred = menuGroupFor(here.route || here.parent) || "map";
  const active = picked ?? (pathname === "/" ? "" : preferred);
  const groups = MENU_GROUPS.map((group) => {
    const entries = menuEntries(group, m);
    return { ...group, entries, paths: [...entries.featured, ...entries.remaining.flatMap((s) => s.routes)] };
  });
  const group = groups.find((g) => g.id === active) || groups.find((g) => g.id === preferred);
  return (
    <Dialog.Root open={open} onOpenChange={(o) => { if (!o) setPicked(null); onOpenChange(o); }}>
      <Dialog.Portal>
        <Dialog.Content className="menu" onCloseAutoFocus={onCloseAutoFocus} aria-describedby={undefined} data-testid="site-menu">
          <Dialog.Title className="sr-only">Site menu</Dialog.Title>
          <div className="wrap">
            <div className="menu__bar">
              <Mark onClick={close} testid="menu-home-link" />
              <div className="flex items-center gap-3">
                <button type="button" className="icon-btn" onClick={() => { close(); onSearch(); }} aria-label="Search the companion" data-testid="menu-search-button"><Search /></button>
                <Dialog.Close className="icon-btn" aria-label="Close menu" data-testid="menu-close-button"><X /></Dialog.Close>
              </div>
            </div>
            <div className="grid lg:grid-cols-[minmax(0,4fr)_minmax(0,8fr)] gap-x-[calc(var(--u)*16)] pt-[calc(var(--u)*4)] pb-[calc(var(--u)*12)]">
              <nav aria-label="Primary" className="menu-nav menu-nav--compact">
                <ul className="list-none m-0 p-0">
                  <li className="rise"><Link to="/" onClick={close} className={pathname === "/" ? "is-active" : ""} data-testid="menu-link-home">Home</Link></li>
                  <li className="rise"><Link to="/gta6-statistics" onClick={close} className={pathname === "/gta6-statistics" ? "is-active" : ""} aria-current={pathname === "/gta6-statistics" ? "page" : undefined} data-testid="menu-link-statistics">GTA6 statistics</Link></li>
                  {groups.map((s, i) => {
                    const [count, unit] = groupCount(s, s.entries, meta);
                    return (
                    <li key={s.id} className="rise" style={{ "--i": i + 1 }}>
                      <button type="button" onClick={() => setPicked(active === s.id && !window.matchMedia("(min-width: 1024px)").matches ? "" : s.id)} onPointerEnter={(event) => { if (event.pointerType === "mouse" && window.innerWidth >= 1024) setPicked(s.id); }}
                        aria-expanded={active === s.id} className={active === s.id ? "is-active" : ""} data-testid={`menu-group-${s.id}`}>
                        <span>{s.label}<small className="menu-note">{s.description}</small></span>
                        <span className="menu-summary"><span className="menu-count">{count.toLocaleString("en-US")} <small>{unit}</small></span><ChevronRight aria-hidden="true" style={{ transform: active === s.id ? "rotate(90deg)" : "none", transition: "transform .5s var(--ease)" }} className="lg:!rotate-0" /></span>
                      </button>
                      {active === s.id && <SubNav entries={s.paths} meta={meta} pathname={pathname} onPick={close} prefix="menu-m" id={`menu-links-${s.id}`} className="lg:hidden pl-[calc(var(--u)*4)] pb-[calc(var(--u)*4)]" />}
                    </li>
                  ); })}
                </ul>
              </nav>
              <div className="hidden lg:block" aria-live="polite" data-testid="menu-panel">
                {group && (
                  <>
                    <p className="d4 mb-[calc(var(--u)*5)]">{group.label}</p>
                    <SubNav key={group.id} entries={group.paths} meta={meta} pathname={pathname} onPick={close} prefix="menu" className="columns-2 xl:columns-3 gap-x-[calc(var(--u)*10)]" />
                  </>
                )}
              </div>
            </div>
            <div className="flex flex-wrap items-center gap-3 pb-[calc(var(--u)*6)]" data-testid="menu-preferences">
              <button type="button" className="chip" aria-pressed={prefs.spoilers} onClick={() => setPrefs({ spoilers: !prefs.spoilers })} data-testid="pref-spoilers-toggle">
                {prefs.spoilers ? <Eye aria-hidden="true" /> : <EyeOff aria-hidden="true" />} Spoilers {prefs.spoilers ? "shown" : "hidden"}
              </button>
              <button type="button" className="chip" aria-pressed={prefs.motion} onClick={() => setPrefs({ motion: !prefs.motion })} data-testid="pref-motion-toggle">
                <Sparkles aria-hidden="true" /> Motion {prefs.motion ? "on" : "off"}
              </button>
              <PlatformToggle />
              <Link to="/sitemap" onClick={close} className="chip" data-testid="menu-sitemap-link">All pages</Link>
              <InstallMenuAction />
            </div>
            <p className="xs mute max-w-[70ch] pb-[calc(var(--u)*10)] m-0">
              Unofficial fan project. Not affiliated with or endorsed by Rockstar Games or Take-Two Interactive. Preferences, favorites and progress stay on this device.
              A dot marks a page still awaiting sources.
            </p>
          </div>
        </Dialog.Content>
      </Dialog.Portal>
    </Dialog.Root>
  );
};
