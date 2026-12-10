import Lenis from "lenis";
import "lenis/dist/lenis.css";

const REVEAL = "[data-reveal], .grid-auto > *, .rail > *, .card, .notice, .timeline > li, dl > .field, .sec-head";
const SKIP = ".skeleton, .map *";
const STEP = 55;
const BATCH = 48;

let lenis = null;
const plx = new Set();
const calm = () => window.matchMedia("(prefers-reduced-motion: reduce)").matches;

export const scrollTop = () => (lenis ? lenis.scrollTo(0, { immediate: true, force: true }) : window.scrollTo({ top: 0, behavior: "instant" }));
export const scrollToY = (top) => (lenis ? lenis.scrollTo(top, { duration: 1.1 }) : window.scrollTo({ top, behavior: "smooth" }));
export const track = (el) => {
  plx.add(el);
  return () => plx.delete(el);
};

const smooth = () => {
  lenis = new Lenis({ autoRaf: true, lerp: 0.115, allowNestedScroll: true, virtualScroll: () => !document.body.hasAttribute("data-scroll-locked") });
  return () => {
    lenis.destroy();
    lenis = null;
  };
};

// Optional, non-blocking decoration: never pre-hide content or require an observer.
const reveal = (root) => {
  if (!root || typeof IntersectionObserver !== "function" || typeof MutationObserver !== "function") return () => {};
  const seen = new WeakSet();
  const timers = new Map();
  const clear = (el) => {
    el.removeAttribute("data-rv");
    el.style.removeProperty("--rd");
    timers.delete(el);
  };
  const io = new IntersectionObserver((entries) => {
    let i = 0;
    entries.forEach(({ isIntersecting, target: el }) => {
      if (!isIntersecting) return;
      io.unobserve(el);
      if (!el.isConnected) return;
      const wait = Math.min(120, Math.max(0, Number(el.dataset.reveal || 0) * 1000 || 0, i++ * STEP));
      el.style.setProperty("--rd", `${wait}ms`);
      el.dataset.rv = "in";
      timers.set(el, setTimeout(() => clear(el), wait + 650));
    });
  }, { rootMargin: "0px" });
  const scan = (node) => {
    if (node.nodeType !== 1) return;
    const found = [...(node.matches(REVEAL) ? [node] : []), ...node.querySelectorAll(REVEAL)];
    let n = 0;
    found.forEach((el) => {
      if (n >= BATCH || seen.has(el) || el.matches(SKIP) || el.closest(".map")) return;
      seen.add(el);
      n += 1;
      io.observe(el);
    });
  };
  const mo = new MutationObserver((list) => list.forEach((m) => m.addedNodes.forEach(scan)));
  scan(root);
  mo.observe(root, { childList: true, subtree: true });
  return () => {
    mo.disconnect();
    io.disconnect();
    timers.forEach((timer, el) => { clearTimeout(timer); clear(el); });
    root.querySelectorAll("[data-rv]").forEach(clear);
  };
};

const HOT = "a, button, summary, select, input, textarea, label, [role='button'], [role='checkbox']";

const pointer = () => {
  if (!window.matchMedia("(hover: hover) and (pointer: fine)").matches) return () => {};
  const aura = Object.assign(document.createElement("i"), { className: "aura" });
  const ring = Object.assign(document.createElement("i"), { className: "cursor" });
  ring.setAttribute("aria-hidden", "true");
  document.querySelector(".ambient")?.append(aura);
  document.body.append(ring);
  const at = { x: 0, y: 0, ax: 0, ay: 0, cx: 0, cy: 0, on: false };
  let raf = 0;
  let ev = null;
  let held = null;
  let tilted = null;
  const release = () => {
    if (!held) return;
    held.style.removeProperty("--bx");
    held.style.removeProperty("--by");
    held = null;
  };
  const level = () => {
    if (!tilted) return;
    tilted.style.removeProperty("--rx");
    tilted.style.removeProperty("--ry");
    tilted = null;
  };
  const hover = () => {
    const t = ev.target instanceof Element ? ev.target : null;
    const card = t?.closest(".card--hover") || null;
    if (card !== tilted) level();
    if (card) {
      const r = card.getBoundingClientRect();
      const lean = Math.min(1, 320 / r.width) * 9;
      tilted = card;
      card.style.setProperty("--mx", `${ev.clientX - r.left}px`);
      card.style.setProperty("--my", `${ev.clientY - r.top}px`);
      card.style.setProperty("--rx", `${(((ev.clientY - r.top) / r.height - 0.5) * -lean).toFixed(2)}deg`);
      card.style.setProperty("--ry", `${(((ev.clientX - r.left) / r.width - 0.5) * lean).toFixed(2)}deg`);
    }
    const btn = t?.closest(".btn:not(.btn--sm):not(.btn--block)") || null;
    if (btn !== held) release();
    if (btn) {
      const r = btn.getBoundingClientRect();
      held = btn;
      btn.style.setProperty("--bx", `${(((ev.clientX - r.left) / r.width - 0.5) * 10).toFixed(1)}px`);
      btn.style.setProperty("--by", `${(((ev.clientY - r.top) / r.height - 0.5) * 8).toFixed(1)}px`);
    }
    ring.toggleAttribute("data-hot", Boolean(t?.closest(HOT)));
    ev = null;
  };
  const run = () => {
    raf = 0;
    if (ev) hover();
    at.ax += (at.x - at.ax) * 0.075;
    at.ay += (at.y - at.ay) * 0.075;
    at.cx += (at.x - at.cx) * 0.24;
    at.cy += (at.y - at.cy) * 0.24;
    aura.style.transform = `translate3d(${at.ax.toFixed(1)}px, ${at.ay.toFixed(1)}px, 0)`;
    ring.style.transform = `translate3d(${at.cx.toFixed(1)}px, ${at.cy.toFixed(1)}px, 0)`;
    if (Math.abs(at.x - at.ax) + Math.abs(at.y - at.ay) > 0.4) raf = requestAnimationFrame(run);
  };
  const move = (e) => {
    ev = e;
    at.x = e.clientX;
    at.y = e.clientY;
    if (!at.on) {
      Object.assign(at, { on: true, ax: at.x, ay: at.y, cx: at.x, cy: at.y });
      aura.setAttribute("data-on", "");
      ring.setAttribute("data-on", "");
    }
    if (!raf) raf = requestAnimationFrame(run);
  };
  const down = () => ring.setAttribute("data-down", "");
  const up = () => ring.removeAttribute("data-down");
  const leave = () => {
    release();
    level();
    at.on = false;
    aura.removeAttribute("data-on");
    ring.removeAttribute("data-on");
  };
  document.addEventListener("pointermove", move, { passive: true });
  document.addEventListener("pointerdown", down, { passive: true });
  document.addEventListener("pointerup", up, { passive: true });
  document.documentElement.addEventListener("pointerleave", leave);
  return () => {
    cancelAnimationFrame(raf);
    release();
    level();
    aura.remove();
    ring.remove();
    document.removeEventListener("pointermove", move);
    document.removeEventListener("pointerdown", down);
    document.removeEventListener("pointerup", up);
    document.documentElement.removeEventListener("pointerleave", leave);
  };
};

const scrolling = (bar, top, drift) => {
  let raf = 0;
  let shown = false;
  const run = () => {
    raf = 0;
    const vh = window.innerHeight;
    const max = document.documentElement.scrollHeight - vh;
    const p = max > 0 ? Math.min(1, window.scrollY / max) : 0;
    const boxes = drift ? [...plx].map((el) => [el, el.parentElement.getBoundingClientRect()]) : [];
    bar.style.transform = `scaleX(${p})`;
    if (top) {
      const on = window.scrollY > vh * 0.9;
      if (on !== shown) top.toggleAttribute("data-on", on);
      if (on) top.style.setProperty("--p", (1 - p).toFixed(3));
      shown = on;
    }
    boxes.forEach(([el, r]) => {
      if (r.bottom < -vh * 0.2 || r.top > vh * 1.2) return;
      const mid = (r.top + r.height / 2 - vh / 2) / vh;
      el.style.transform = `translate3d(0, ${(mid * -Number(el.dataset.plx || 8)).toFixed(2)}%, 0) scale(1.16)`;
    });
  };
  const on = () => {
    if (!raf) raf = requestAnimationFrame(run);
  };
  on();
  window.addEventListener("scroll", on, { passive: true });
  window.addEventListener("resize", on, { passive: true });
  return () => {
    cancelAnimationFrame(raf);
    window.removeEventListener("scroll", on);
    window.removeEventListener("resize", on);
    plx.forEach((el) => el.style.removeProperty("transform"));
  };
};

export const startFx = ({ main, bar, top, motion, glide }) => {
  const live = motion && !calm();
  const stops = [scrolling(bar, top, live), live && glide && smooth(), live && reveal(main), live && pointer()].filter(Boolean);
  return () => stops.forEach((stop) => stop());
};
