import { densityPolicy } from "@/lib/adaptiveDensity.mjs";
import { pagePolicy } from "@/lib/sssIntelligence.mjs";
import { useDialogReturnFocus } from "@/hooks/useDialogReturnFocus";
import { Suspense, useEffect, useLayoutEffect, useRef, useState } from "react";
import { useLocation } from "react-router-dom";
import { AnimatePresence, MotionConfig, motion } from "framer-motion";
import { Toaster } from "sonner";
import { ArrowUp } from "lucide-react";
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

const Fallback = () => (
  <div className="wrap page-head pb-[calc(var(--u)*30)]" data-testid="page-loading">
    <div className="skeleton h-[calc(var(--u)*30)] max-w-[60%]" />
    <div className="skeleton h-[40vh] mt-8" />
  </div>
);

export const Layout = ({ children }) => {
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
  const { pathname } = location;
  const [prefs] = usePrefs();
  const bare = pathname === "/map" || pathname === "/3d";
  const {manifest,error,mutate}=useManifestState();
  const ready=Boolean(manifest);
  const resolved=ready?resolve(pathname):{};
  const activeRoute=resolved.route||resolved.parent;
  const policy=pagePolicy(activeRoute,resolved.slug);
  const density=densityPolicy(activeRoute,resolved.slug,prefs.density);
  useLayoutEffect(()=>{document.documentElement.dataset.uiDensity=density.mode;},[density.mode]);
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
        <main id="main" tabIndex={-1} ref={main} className="relative z-[1]" data-page-intent={policy.intent} data-content-density={policy.density} data-page-template={density.template} data-page-category={density.category}>
          <AnimatePresence mode="wait" initial={false} onExitComplete={scrollTop}>
            <motion.div key={pathname} data-resolved-path={pathname} initial={false} animate={{ opacity: 1 }} exit={{ opacity: 1 }}>
              <RouteRecovery key={pathname}><Suspense fallback={<Fallback />}>{ready ? children(location) : error ? <div className="wrap page-head"><DataUnavailable retry={()=>mutate()} title="Navigation unavailable" /></div> : <Fallback />}</Suspense></RouteRecovery>
            </motion.div>
          </AnimatePresence>
        </main>
        {moved.current && <i key={pathname} className="wipe" aria-hidden="true" />}
        {!bare && <Footer />}
        <button type="button" ref={top} className="icon-btn to-top" onClick={() => scrollToY(0)} aria-label="Back to top" data-testid="back-to-top">
          <svg viewBox="0 0 44 44" className="to-top__ring" aria-hidden="true"><circle cx="22" cy="22" r="20.5" pathLength="1" /></svg><ArrowUp />
        </button>
        <Rail onGroup={openMenu} />
        <Menu requestedGroup={menuGroup} open={menu} onOpenChange={setMenu} onSearch={searchFromMenu} onCloseAutoFocus={menuFocus.restore} />
        <SearchOverlay open={search} onOpenChange={setSearch} onCloseAutoFocus={searchFocus.restore} />
        <AudioBar />
        <InstallPromotion home={ready && pathname === "/"} obscured={menu || search} motionEnabled={prefs.motion} />
        <Toaster position="bottom-center" theme="dark" toastOptions={{ className: "toast-pill", duration: 2600 }} />
      </div>
    </MotionConfig>
  );
};
