// The browser owns installation. This store only holds a single, one-use
// native event in memory and observes standalone mode.
export const INSTALL_PREF = "vi.install-promotion.v1";
export const isAppleMobile = (nav = {}) =>
  /iPad|iPhone|iPod/.test(nav.userAgent || "") ||
  (nav.platform === "MacIntel" && (nav.maxTouchPoints || 0) > 1);

export const promotionMode = (value) =>
  ["minimized", "dismissed"].includes(value) ? value : "expanded";

export function createInstallController(win) {
  const display = win?.matchMedia?.("(display-mode: standalone)");
  const embedded = (() => {
    try { return win && win.top !== win; } catch { return true; }
  })();
  const manual = Boolean(win?.isSecureContext && !embedded && isAppleMobile(win.navigator));
  let deferred = null;
  let installed = false;
  let prompting = false;
  let snapshot;
  const listeners = new Set();
  const sync = () => {
    const standalone = installed || Boolean(display?.matches || win?.navigator?.standalone);
    const next = Object.freeze({ standalone, native: !standalone && Boolean(deferred), manual: !standalone && manual, prompting });
    if (snapshot && Object.keys(next).every(key => next[key] === snapshot[key])) return;
    snapshot = next;
    listeners.forEach(fn => fn());
  };
  const capture = (event) => {
    if (embedded || !win?.isSecureContext || typeof event?.prompt !== "function" || installed) return;
    event.preventDefault();
    deferred = event;
    sync();
  };
  const onInstalled = () => { installed = true; deferred = null; sync(); };
  win?.addEventListener?.("beforeinstallprompt", capture);
  win?.addEventListener?.("appinstalled", onInstalled);
  display?.addEventListener?.("change", sync);
  sync();
  return {
    snapshot: () => snapshot,
    subscribe(fn) { listeners.add(fn); return () => listeners.delete(fn); },
    async install() {
      if (!deferred || snapshot.standalone || prompting) return "unavailable";
      const chosen = deferred;
      deferred = null;
      prompting = true;
      sync();
      try {
        const result = await chosen.prompt();
        const choice = result?.outcome ? result : await chosen.userChoice;
        if (choice?.outcome === "accepted") onInstalled();
        return choice?.outcome === "accepted" ? "accepted" : "dismissed";
      } catch {
        return "unavailable";
      } finally {
        prompting = false;
        sync();
      }
    },
  };
}

export const installController = createInstallController(typeof window === "undefined" ? undefined : window);
