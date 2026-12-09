import { useApi } from "@/lib/api";
import { withStatisticsRoute } from "./statisticsRoute.mjs";

const KEY = "vi.manifest";
const cached = () => {
  try {
    return JSON.parse(localStorage.getItem(KEY)) || undefined;
  } catch {
    return undefined;
  }
};
const FALLBACK = cached();
let last = null;
let INDEX = null;

const index = (m) => {
  if (m === last) return INDEX;
  const manifest = withStatisticsRoute(m);
  const byPath = {};
  const parents = {};
  const sectionById = {};
  manifest.routes.forEach((r) => {
    byPath[r.path] = r;
    if (r.detail) (parents[r.entity] = parents[r.entity] || []).push(r);
  });
  manifest.sections.forEach((s) => { sectionById[s.id] = s; });
  last = m;
  INDEX = { routes: manifest.routes, sections: manifest.sections, byPath, parents, sectionById };
  return INDEX;
};

export const useManifest = () => {
  const { data } = useApi("/routes", { fallbackData: FALLBACK, revalidateOnMount: true, onSuccess: (d) => localStorage.setItem(KEY, JSON.stringify(d)) });
  return data ? index(data) : null;
};

export const tid = (path) => path.slice(1).replace(/[^a-z0-9]+/gi, "-").toLowerCase() || "home";
export const routeAt = (path) => INDEX?.byPath[path];
export const resolve = (pathname) => {
  const path = pathname.length > 1 ? pathname.replace(/\/+$/, "") : pathname;
  const route = INDEX?.byPath[path];
  if (route) return { path, route };
  const cut = path.lastIndexOf("/");
  const parent = INDEX?.byPath[path.slice(0, cut)];
  let slug = path.slice(cut + 1);
  try { slug = decodeURIComponent(slug); } catch { /* keep raw */ }
  return parent && (parent.detail || parent.template === "collections") ? { path, parent, slug } : { path };
};
export const catalogPath = (category) => {
  const list = INDEX?.parents[category] || [];
  return (list.find((r) => !r.match) || list[0])?.path || `/db/${category}`;
};
export const entityPath = (e) => {
  const list = INDEX?.parents[e.category] || [];
  const hit = list.find((r) => r.match && Object.entries(r.match).every(([k, v]) => e.facets?.[k] === v)) || list.find((r) => !r.match);
  return hit ? `${hit.path}/${e.slug}` : `/db/${e.category}/${e.slug}`;
};
export const crumbsFor = (route, linkLast = false) => {
  const out = [];
  for (let r = route, n = 0; r && r.path !== "/" && n < 8; r = INDEX?.byPath[r.parent], n += 1) out.unshift([r.title, r.path]);
  if (!linkLast && out.length) out[out.length - 1] = [out[out.length - 1][0]];
  return out;
};
export const sectionOf = (route) => INDEX?.sectionById[route.section];
export const siblings = (route) => (sectionOf(route)?.routes || []).map((p) => INDEX.byPath[p]);
