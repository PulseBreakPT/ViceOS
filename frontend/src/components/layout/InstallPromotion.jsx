import { useEffect, useLayoutEffect, useRef, useState, useSyncExternalStore } from "react";
import { AnimatePresence, motion, useReducedMotion } from "framer-motion";
import { Download, Minus, Plus, Share } from "lucide-react";
import { INSTALL_PREF, installController, promotionMode } from "@/lib/installPrompt.mjs";
import { useStored } from "@/lib/store";
import "./InstallPromotion.css";

const appIcon = `${process.env.PUBLIC_URL || ""}/static/pwa/icon-192.png`;
const VISITED_KEY = "vi.install-engaged.v1";
const getEngagement = () => {
  try { return window.localStorage.getItem(VISITED_KEY) === "yes"; }
  catch { return false; }
};

export const useInstallState = () =>
  useSyncExternalStore(installController.subscribe, installController.snapshot);

const AppleInstallSteps = () => (
  <ol className="pwa-install-steps" data-testid="pwa-install-ios-steps">
    <li>Open this page in Safari and tap <strong>Share</strong>.</li>
    <li>Choose <strong>Add to Home Screen</strong>.</li>
    <li>Turn on <strong>Open as Web App</strong>, then tap <strong>Add</strong>.</li>
  </ol>
);

export function InstallMenuAction() {
  const { native, manual, prompting, standalone } = useInstallState();
  const [help, setHelp] = useState(false);
  if (standalone || !(native || manual || prompting)) return null;
  return (
    <div className="pwa-install-menu">
      {native || prompting ? (
        <button type="button" className="chip" onClick={()=>void installController.install()} disabled={prompting} data-testid="pwa-menu-install">
          <Download aria-hidden="true" /> Install ViceOS
        </button>
      ) : (
        <button type="button" className="chip" aria-expanded={help} aria-controls="pwa-menu-steps" onClick={()=>setHelp(v=>!v)} data-testid="pwa-menu-install">
          <Share aria-hidden="true" /> Add ViceOS to Home Screen
        </button>
      )}
      <div id="pwa-menu-steps" hidden={!help || native}>{help && !native && <AppleInstallSteps />}</div>
    </div>
  );
}

export function InstallPromotion({ home, obscured, motionEnabled }) {
  const { native, manual, standalone, prompting } = useInstallState();
  const [pref, setPref] = useStored(INSTALL_PREF, "expanded");
  const mode = promotionMode(pref);
  const [engaged, setEngaged] = useState(getEngagement);
  const [showSteps, setShowSteps] = useState(false);
  const reduced = useReducedMotion() || !motionEnabled;
  const minimize = useRef(null);
  const expand = useRef(null);
  const nextFocus = useRef(null);
  const available = !standalone && (native || manual || prompting);
  const visible = home && !obscured && available && mode !== "dismissed" && (engaged || mode === "minimized");
  const collapsed = mode === "minimized";
  const transition = { duration: reduced ? 0 : .29, ease: [.22, 1, .36, 1] };

  useEffect(() => {
    if (!home || engaged) return;
    const mark = () => {
      setEngaged(true);
      try { window.localStorage.setItem(VISITED_KEY, "yes"); } catch { /* use this visit */ }
    };
    const onScroll = () => { if (window.scrollY >= 220) mark(); };
    const onClick = event => {
      if (event.isTrusted && event.target instanceof Element && event.target.closest("main a, main button")) mark();
    };
    window.addEventListener("scroll", onScroll, { passive: true });
    document.addEventListener("click", onClick);
    onScroll();
    return () => {
      window.removeEventListener("scroll", onScroll);
      document.removeEventListener("click", onClick);
    };
  }, [engaged, home]);
  useLayoutEffect(() => {
    if (!visible || !nextFocus.current) return;
    const dest = nextFocus.current === "expand" ? expand.current : minimize.current;
    if (dest) {
      nextFocus.current = null;
      dest.focus({ preventScroll: true });
    }
  }, [collapsed, visible]);

  const askInstall = async () => {
    if (!native) { if (manual) setShowSteps(value => !value); return; }
    const result = await installController.install();
    // A native decline should not be followed by a second marketing prompt.
    if (result === "dismissed") setPref("dismissed");
  };
  return (
    <AnimatePresence initial={false}>
      {visible && (
        <motion.aside className="pwa-install" aria-label="Install ViceOS" layout={!reduced}
          initial={reduced ? false : { opacity: 0, y: 7 }}
          animate={{ opacity: 1, y: 0 }}
          exit={{ opacity: 0, y: reduced ? 0 : 7 }} transition={transition}
          data-promo-state={mode} data-testid="pwa-install-promotion">
          {collapsed ? (
            <motion.button ref={expand} type="button" className="pwa-install-pill"
              aria-label="Expand ViceOS install banner" aria-expanded={false} data-testid="pwa-install-expand"
              initial={reduced ? false : { opacity: .3 }} animate={{ opacity: 1 }} transition={transition}
              onClick={()=>{ nextFocus.current = "minimize"; setPref("expanded"); }}>
              <img src={appIcon} width="30" height="30" alt="" />
              <span>Install ViceOS</span><Plus size={16} aria-hidden="true" />
            </motion.button>
          ) : (
            <motion.div className="pwa-install-card" initial={reduced ? false : { opacity: .4 }} animate={{ opacity: 1 }} transition={transition}>
              <img className="pwa-install-icon" src={appIcon} width="47" height="47" alt="" />
              <div className="pwa-install-copy">
                <h2>Install ViceOS</h2>
                <p>Open the map and guides from your home screen.</p>
              </div>
              <button ref={minimize} type="button" className="pwa-install-minimize" aria-label="Minimize install banner"
                aria-expanded={true} title="Minimize" data-testid="pwa-install-minimize"
                onClick={()=>{ nextFocus.current = "expand"; setShowSteps(false); setPref("minimized"); }}>
                <Minus size={20} aria-hidden="true" />
              </button>
              {manual && !native && <div id="pwa-home-steps" hidden={!showSteps}>{showSteps && <AppleInstallSteps />}</div>}
              <div className="pwa-install-actions">
                <button className="btn btn--sm pwa-install-primary" type="button" disabled={prompting} onClick={()=>void askInstall()}
                  aria-expanded={manual && !native ? showSteps : undefined} aria-controls={manual && !native ? "pwa-home-steps" : undefined} data-testid="pwa-install-cta">
                  {native || prompting ? <Download size={16} aria-hidden="true" /> : <Share size={16} aria-hidden="true" />}
                  {prompting ? "Opening…" : native ? "Install" : showSteps ? "Hide steps" : "How to install"}
                </button>
                <button type="button" className="pwa-install-dismiss" data-testid="pwa-install-dismiss" onClick={()=>setPref("dismissed")}>Not now</button>
              </div>
            </motion.div>
          )}
        </motion.aside>
      )}
    </AnimatePresence>
  );
}
