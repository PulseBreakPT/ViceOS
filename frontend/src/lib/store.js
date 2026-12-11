import { migrateAquaticBonesProgress, validScore, toggleComparison } from "./pageIntelligence.mjs";
import { useSyncExternalStore, useCallback, useMemo } from "react";

const listeners = new Set();
const cache = {};

const read = (key, def) => {
  if (!(key in cache)) {
    try {
      cache[key] = JSON.parse(localStorage.getItem(key)) ?? def;
    } catch {
      cache[key] = def;
    }
  }
  return cache[key];
};
const write = (key, value) => {
  cache[key] = value;
  try { localStorage.setItem(key, JSON.stringify(value)); } catch { /* preserve in-memory state when storage is unavailable */ }
  listeners.forEach((l) => l());
};
const subscribe = (l) => {
  listeners.add(l);
  return () => listeners.delete(l);
};

export function useStored(key, def) {
  const value = useSyncExternalStore(subscribe, () => read(key, def));
  const set = useCallback((next) => write(key, typeof next === "function" ? next(read(key, def)) : next), [key, def]);
  return [value, set];
}

const PREFS = { spoilers: false, motion: true, platform: "ps5", density: "adaptive" };
const EMPTY = {};
const NONE = [];

export const usePrefs = () => {
  const [prefs, set] = useStored("vi.prefs", PREFS);
  return [{ ...PREFS, ...prefs }, (patch) => set((p) => ({ ...PREFS, ...p, ...patch }))];
};

export const useFavorites = () => {
  const [favs, set] = useStored("vi.favs", EMPTY);
  const key = (e) => `${e.category}/${e.slug}`;
  const toggle = (e) =>
    set((f) => {
      const next = { ...f };
      if (next[key(e)]) delete next[key(e)];
      else next[key(e)] = { category: e.category, slug: e.slug, name: e.name, subtitle: e.subtitle, image: e.image, at: Date.now() };
      return next;
    });
  return { favs, has: (e) => Boolean(favs[key(e)]), toggle, clear: () => set(EMPTY) };
};

export const useProgress = () => {
  const [raw, set] = useStored("vi.progress", EMPTY);
  const done = useMemo(() => migrateAquaticBonesProgress(raw), [raw]);
  const toggle = (id) =>
    set((d) => {
      const next = { ...migrateAquaticBonesProgress(d) };
      if (next[id]) delete next[id];
      else next[id] = true;
      return next;
    });
  return { done, toggle, reset: () => set(EMPTY) };
};

export const useCompare = () => {
  const [list, set] = useStored("vi.compare", NONE);
  const same = (e) => (x) => x.category === e.category && x.slug === e.slug;
  const toggle = (e) =>
    set(l=>toggleComparison(l,e));
  return { list, has: (e) => list.some(same(e)), toggle, clear: category => set(l=>category?l.filter(e=>e.category!==category):NONE) };
};

const PROFILE = { name: "", lead: "both" };
export const useProfile = () => {
  const [p, set] = useStored("vi.profile", PROFILE);
  return [{ ...PROFILE, ...p }, (patch) => set((x) => ({ ...PROFILE, ...x, ...patch }))];
};

export const best = (list = NONE) => (Array.isArray(list)?list:NONE).reduce((m,h)=>h&&validScore(h.score,h.total)?Math.max(m,h.score/h.total):m,0);
export const useScores = () => {
  const [scores, set] = useStored("vi.scores", EMPTY);
  const add = (game, score, total) => {if(!validScore(score,total))return;set(s=>({...s,[game]:[{score,total,at:Date.now()},...(Array.isArray(s[game])?s[game]:NONE)].slice(0,20)}));};
  const clear = (game) => set((s) => { const n = { ...s }; delete n[game]; return n; });
  return { scores, add, clear };
};

export const useHistory = () => {
  const [items, set] = useStored("vi.history", NONE);
  return { items, clear: () => set(NONE) };
};
export const pushHistory = (entry) => {
  const list = read("vi.history", NONE);
  if (list[0]?.path === entry.path && list[0].title === entry.title) return;
  write("vi.history", [{ ...entry, at: Date.now() }, ...list.filter((x) => x.path !== entry.path)].slice(0, 60));
};

export const useCollections = () => {
  const [lists, set] = useStored("vi.collections", NONE);
  const patch = (id, fn) => set((l) => l.map((c) => (c.id === id ? fn(c) : c)));
  return {
    lists,
    create: (name) => set((l) => [...l, { id: `c${Date.now()}`, name, items: [] }]),
    remove: (id) => set((l) => l.filter((c) => c.id !== id)),
    addItem: (id, item) => patch(id, (c) => ({ ...c, items: [...c.items.filter((x) => x.key !== item.key), item] })),
    removeItem: (id, key) => patch(id, (c) => ({ ...c, items: c.items.filter((x) => x.key !== key) })),
  };
};

const mine = () => Object.keys(localStorage).filter((k) => k.startsWith("vi.") && k !== "vi.manifest");
export const exportData = () => Object.fromEntries(mine().map((k) => [k, JSON.parse(localStorage.getItem(k))]));
export const importData = (obj) => Object.entries(obj).forEach(([k, v]) => { if (k.startsWith("vi.") && k !== "vi.manifest") localStorage.setItem(k, JSON.stringify(v)); });
export const eraseData = () => mine().forEach((k) => localStorage.removeItem(k));
