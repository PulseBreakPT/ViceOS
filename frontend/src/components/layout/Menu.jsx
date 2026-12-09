import { useState } from "react";
import * as Dialog from "@radix-ui/react-dialog";
import { Link, useLocation } from "react-router-dom";
import { ChevronRight, Eye, EyeOff, Search, Sparkles, X } from "lucide-react";
import { usePrefs } from "@/lib/store";
import { resolve, tid, useManifest } from "@/lib/routes";
import { Mark } from "@/components/layout/Header";
import { PlatformToggle } from "@/components/kit";

const SubNav = ({ section, m, pathname, onPick, className = "", prefix }) => (
  <ul className={`menu-list ${className}`} data-testid={`${prefix}-list-${section.id}`}>
    {section.routes.map((p, i) => {
      const r = m.byPath[p];
      const child = r.parent !== section.hub && m.byPath[r.parent]?.section === r.section;
      return (
        <li key={p} className={child ? "is-child" : ""} style={{ "--i": i }}>
          <Link to={p} onClick={onPick} className={pathname === p ? "is-active" : ""} aria-current={pathname === p ? "page" : undefined} data-testid={`${prefix}-link-${tid(p)}`}>
            {r.title}
            {r.count != null && <span className="count">{r.count.toLocaleString()}</span>}
            {r.status === "sheet" && <i className="pip" title="Open sheet" aria-label="Open sheet" />}
          </Link>
        </li>
      );
    })}
  </ul>
);

export const Menu = ({ open, onOpenChange, onSearch }) => {
  const m = useManifest();
  const { pathname } = useLocation();
  const [prefs, setPrefs] = usePrefs();
  const [picked, setPicked] = useState(null);
  const close = () => onOpenChange(false);
  if (!m) return null;
  const here = resolve(pathname);
  const active = picked ?? (here.route || here.parent)?.section ?? "map";
  const group = m.sectionById[active];
  return (
    <Dialog.Root open={open} onOpenChange={(o) => { if (!o) setPicked(null); onOpenChange(o); }}>
      <Dialog.Portal>
        <Dialog.Content className="menu" aria-describedby={undefined} data-testid="site-menu">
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
                  {m.sections.map((s, i) => (
                    <li key={s.id} className="rise" style={{ "--i": i + 1 }}>
                      <button type="button" onClick={() => setPicked(active === s.id && picked ? "" : s.id)} onMouseEnter={() => window.innerWidth >= 1024 && setPicked(s.id)}
                        aria-expanded={active === s.id} className={active === s.id ? "is-active" : ""} data-testid={`menu-group-${s.id}`}>
                        <span>{s.label}</span><ChevronRight aria-hidden="true" style={{ transform: active === s.id ? "rotate(90deg)" : "none", transition: "transform .5s var(--ease)" }} className="lg:!rotate-0" />
                      </button>
                      {active === s.id && <SubNav section={s} m={m} pathname={pathname} onPick={close} prefix="menu-m" className="lg:hidden pl-[calc(var(--u)*4)] pb-[calc(var(--u)*4)]" />}
                    </li>
                  ))}
                </ul>
              </nav>
              <div className="hidden lg:block" aria-live="polite" data-testid="menu-panel">
                {group && (
                  <>
                    <p className="d4 mb-[calc(var(--u)*5)]">{group.label}</p>
                    <SubNav key={group.id} section={group} m={m} pathname={pathname} onPick={close} prefix="menu" className="columns-2 xl:columns-3 gap-x-[calc(var(--u)*10)]" />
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
            </div>
            <p className="xs mute max-w-[70ch] pb-[calc(var(--u)*10)] m-0">
              Unofficial fan project. Not affiliated with or endorsed by Rockstar Games or Take-Two Interactive. Preferences, favorites and progress stay on this device.
              Pages marked with a dot are open sheets: their structure is ready and their facts are still being sourced.
            </p>
          </div>
        </Dialog.Content>
      </Dialog.Portal>
    </Dialog.Root>
  );
};
