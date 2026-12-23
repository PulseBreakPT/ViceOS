import { useTelevisionNavigation } from "@/hooks/useTelevisionNavigation";
import { adaptiveContentPolicy } from "@/lib/adaptiveContent.mjs";
import { useDialogReturnFocus } from "@/hooks/useDialogReturnFocus";
import { Suspense, useEffect, useLayoutEffect, useRef, useState } from "react";
import { Link, useLocation, useNavigationType } from "react-router-dom";
import { AnimatePresence, MotionConfig, motion } from "framer-motion";
import { Toaster } from "sonner";
import { ArrowUp, House, Search, TreePalm, Heart, Menu as MenuIcon } from "lucide-react";
import { usePrefs } from "@/lib/store";
import { AudioBar } from "@/lib/audio";
import { scrollToY, scrollTop, startFx } from "@/lib/fx";
import { Header } from "@/components/layout/Header";
import { Menu } from "@/components/layout/Menu";
import { SearchOverlay } from "@/components/layout/SearchOverlay";
import { Footer } from "@/components/layout/Footer";
import { Rail } from "@/components/layout/Rail";
import { InstallPromotion } from "@/components/layout/InstallPromotion";
import { resolve, useManifestState } from "@/lib/routes";
import { RouteRecovery, DataUnavailable } from "@/components/RouteRecovery";

const positions = new Map();

function RestorePosition({ entry, returning }) {
  useLayoutEffect(() => { scrollTop(); }, []);
  useLayoutEffect(() => {
    const target = returning && positions.get(entry);
    let frame;
    const stop = () => cancelAnimationFrame(frame);
    if (target) {
      const deadline = performance.now() + 4000;
      const restore = () => {
        if (document.documentElement.scrollHeight >= target + window.innerHeight || performance.now() >= deadline) {
          window.scrollTo({ top: target, behavior: "instant" });
        } else frame = requestAnimationFrame(restore);
      };
      frame = requestAnimationFrame(restore);
      for (const event of ["wheel","touchstart","keydown","pointerdown"]) window.addEventListener(event,stop,{once:true});
    }
    return () => {
      stop();
      for (const event of ["wheel","touchstart","keydown","pointerdown"]) window.removeEventListener(event,stop);
      positions.delete(entry);
      positions.set(entry, window.scrollY);
      if (positions.size > 60) positions.delete(positions.keys().next().value);
    };
  },[entry,returning]);
  return null;
}

const Fallback = () => (
  <div className="wrap page-head pb-[calc(var(--u)*30)]" data-testid="page-loading">
    <div className="skeleton h-[calc(var(--u)*30)] max-w-[60%]" />
    <div className="skeleton h-[40vh] mt-8" />
  </div>
);

export const Layout = ({ children }) => {
  useTelevisionNavigation();
  const [menu, setMenu] = useState(false);
  const [menuGroup, setMenuGroup] = useState(null);
  const [search, setSearch] = useState(false);
  const menuFocus = useDialogReturnFocus();
  const searchFocus = useDialogReturnFocus();
  const openMenu = (event, group = null) => { menuFocus.remember(event.currentTarget); setMenuGroup(group); setMenu(true); };
  const openSearch = (event) => {
    searchFocus.remember(event.currentTarget);
    setSearch(true);
  };
  const searchFromMenu = () => {
    searchFocus.remember(menuFocus.opener.current);
    setMenu(false);
    setSearch(true);
  };
  const location = useLocation();
  // An address opened directly also arrives as POP, but its history entry is still
  // unmarked. Only an entry the reader has already seen may restore its position.
  const popped = useNavigationType() === "POP";
  const arrival = useRef(null);
  if (arrival.current?.location !== location) arrival.current = { location, fresh: window.history.state == null };
  const returning = popped && !arrival.current.fresh;
  useEffect(() => {
    if (window.history.state == null) window.history.replaceState({ seen: true }, "");
  }, [location]);
  useEffect(() => {
    const previous = window.history.scrollRestoration;
    window.history.scrollRestoration = "manual";
    return () => { window.history.scrollRestoration = previous; };
  }, []);
  const { pathname } = location;
  const [prefs] = usePrefs();
  const bare = pathname === "/map" || pathname === "/3d";
  const {manifest,error,mutate}=useManifestState();
  const ready=Boolean(manifest);
  const resolved=ready?resolve(pathname):{};
  const policy=adaptiveContentPolicy(resolved.route||resolved.parent,resolved.slug);
  const main = useRef(null);
  const bar = useRef(null);
  const top = useRef(null);
  const origin = useRef(pathname);
  const moved = useRef(false);
  if (pathname !== origin.current) moved.current = true;

  useEffect(() => {
    document.documentElement.dataset.motion = prefs.motion ? "on" : "off";
  }, [prefs.motion]);
  useLayoutEffect(() => startFx({ main: main.current, bar: bar.current, top: top.current, motion: prefs.motion, glide: !bare }), [prefs.motion, bare]);
  useEffect(() => {
    const onKey = (e) => {
      const typing = /^(INPUT|TEXTAREA|SELECT)$/.test(e.target.tagName) || e.target.isContentEditable;
      if ((e.key === "k" && (e.metaKey || e.ctrlKey)) || (e.key === "/" && !typing)) {
        e.preventDefault();
        if (document.querySelector('[data-testid="search-overlay"][data-state="open"]')) return;
        const opener = document.querySelector('[data-testid="site-menu"][data-state="open"]') ? menuFocus.opener.current : document.activeElement;
        searchFocus.remember(opener === document.body ? document.querySelector('[data-testid="header-search-button"]') : opener);
        setMenu(false);
        setSearch(true);
      }
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [menuFocus.opener, searchFocus]);

  return (
    <MotionConfig reducedMotion={prefs.motion ? "user" : "always"}>
      <div className="page">
        <div className="ambient" aria-hidden="true"><i /><i /><i /><b /><em /><em /></div>
        <div className="progress" aria-hidden="true"><i ref={bar} data-testid="scroll-progress" /></div>
        <a href="#main" onClick={e=>{e.preventDefault();main.current?.focus();}} className="btn btn--sm skip" data-testid="skip-to-content">Skip to content</a>
        <Header onMenu={openMenu} onSearch={openSearch} pinned={bare} />
        <main id="main" tabIndex={-1} ref={main} className="relative z-[1]" data-page-intent={policy.intent} data-content-density={policy.density} data-content-format={policy.format} data-adaptive-version={policy.version}>
          <AnimatePresence mode="wait" initial={false}>
            <motion.div key={pathname} data-resolved-path={pathname} initial={false} animate={{ opacity: 1 }} exit={{ opacity: 1 }}>
              <RestorePosition entry={`${location.key}:${location.pathname}${location.search}`} returning={returning} />
              <RouteRecovery key={pathname}><Suspense fallback={<Fallback />}>{ready || (pathname === "/" && !error) ? children(location, openSearch) : error ? <div className="wrap page-head"><DataUnavailable retry={()=>mutate()} title="Navigation unavailable" /></div> : <Fallback />}</Suspense></RouteRecovery>
            </motion.div>
          </AnimatePresence>
        </main>
        {moved.current && <i key={pathname} className="wipe" aria-hidden="true" />}
        {!bare && <Footer />}
        <button type="button" ref={top} className="icon-btn to-top" onClick={() => scrollToY(0)} aria-label="Back to top" data-testid="back-to-top">
          <svg viewBox="0 0 44 44" className="to-top__ring" aria-hidden="true"><circle cx="22" cy="22" r="20.5" pathLength="1" /></svg><ArrowUp />
        </button>
        <Rail onGroup={openMenu} />
        {!bare && <nav className="mobile-tabs glass" aria-label="Quick navigation">
          <Link to="/" aria-current={pathname === "/" ? "page" : undefined}><House />Home</Link>
          <button type="button" onClick={openSearch} aria-haspopup="dialog"><Search />Search</button>
          <Link to="/map" className="mobile-map"><TreePalm />Map</Link>
          <Link to="/favorites" aria-current={pathname === "/favorites" ? "page" : undefined}><Heart />Saved</Link>
          <button type="button" onClick={e=>openMenu(e)} aria-haspopup="dialog"><MenuIcon />Menu</button>
        </nav>}
        <Menu requestedGroup={menuGroup} open={menu} onOpenChange={setMenu} onSearch={searchFromMenu} onCloseAutoFocus={menuFocus.restore} />
        <SearchOverlay open={search} onOpenChange={setSearch} onCloseAutoFocus={searchFocus.restore} />
        <AudioBar />
        <InstallPromotion home={ready && pathname === "/"} obscured={menu || search} motionEnabled={prefs.motion} />
        <Toaster position="bottom-center" theme="dark" toastOptions={{ className: "toast-pill", duration: 2600 }} />
      </div>
    </MotionConfig>
  );
};
