import { Suspense, useEffect, useState } from "react";
import { Outlet, useLocation } from "react-router-dom";
import { MotionConfig } from "framer-motion";
import { Toaster } from "sonner";
import { usePrefs } from "@/lib/store";
import { AudioBar } from "@/lib/audio";
import { Header } from "@/components/layout/Header";
import { Menu } from "@/components/layout/Menu";
import { SearchOverlay } from "@/components/layout/SearchOverlay";
import { Footer } from "@/components/layout/Footer";
import { Rail } from "@/components/layout/Rail";
import { useManifest } from "@/lib/routes";

const Fallback = () => (
  <div className="wrap page-head pb-[calc(var(--u)*30)]" data-testid="page-loading">
    <div className="skeleton h-[calc(var(--u)*30)] max-w-[60%]" />
    <div className="skeleton h-[40vh] mt-8" />
  </div>
);

export const Layout = () => {
  const [menu, setMenu] = useState(false);
  const [search, setSearch] = useState(false);
  const { pathname } = useLocation();
  const [prefs] = usePrefs();
  const bare = pathname === "/map" || pathname === "/3d";
  const ready = Boolean(useManifest());

  useEffect(() => {
    document.documentElement.dataset.motion = prefs.motion ? "on" : "off";
  }, [prefs.motion]);
  useEffect(() => {
    window.scrollTo({ top: 0, behavior: "instant" });
  }, [pathname]);
  useEffect(() => {
    const onKey = (e) => {
      const typing = /^(INPUT|TEXTAREA|SELECT)$/.test(e.target.tagName) || e.target.isContentEditable;
      if ((e.key === "k" && (e.metaKey || e.ctrlKey)) || (e.key === "/" && !typing)) {
        e.preventDefault();
        setSearch(true);
      }
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, []);

  return (
    <MotionConfig reducedMotion={prefs.motion ? "user" : "always"}>
      <div className="page">
        <a href="#main" className="btn btn--sm skip" data-testid="skip-to-content">Skip to content</a>
        <Header onMenu={() => setMenu(true)} onSearch={() => setSearch(true)} pinned={bare} />
        <main id="main" className="relative z-[1]">
          <Suspense fallback={<Fallback />}>{ready ? <Outlet /> : <Fallback />}</Suspense>
        </main>
        {!bare && <Footer />}
        <Rail />
        <Menu open={menu} onOpenChange={setMenu} onSearch={() => setSearch(true)} />
        <SearchOverlay open={search} onOpenChange={setSearch} />
        <AudioBar />
        <Toaster position="bottom-center" theme="dark" toastOptions={{ className: "toast-pill", duration: 2600 }} />
      </div>
    </MotionConfig>
  );
};
