import { navigationCrumbs } from "./navigation2.mjs";
import { useApi } from "@/lib/api";
import { withStatisticsRoute } from "./statisticsRoute.mjs";
import { validManifest, createRouteIndex, resolveRoute, chooseParent, routeCrumbs } from "./siteIntelligence.mjs";

const KEY = "vi.manifest";
const cached = () => {
  try {
    const m=JSON.parse(localStorage.getItem(KEY));
    return validManifest(m)?m:undefined;
  } catch { return undefined; }
};
const FALLBACK = cached();
let last = null, INDEX = null;
const index = (m) => {
  if (m === last) return INDEX;
  if(!validManifest(m))return INDEX;
  const next = createRouteIndex(withStatisticsRoute(m));
  if(!next)return null;
  last = m; INDEX = next;
  return INDEX;
};

export const useManifestState = () => {
  const { data,error,isValidating,mutate } = useApi("/routes", {
    fallbackData:FALLBACK,revalidateOnMount:true,
    onSuccess:d=>{if(validManifest(d))try{localStorage.setItem(KEY,JSON.stringify(d));}catch{/* storage unavailable */}}
  });
  const manifest = data ? index(data) : INDEX;
  return {manifest,error:error|| (data&&!validManifest(data)?new Error("Invalid route manifest"):null),isValidating,mutate};
};
export const useManifest = () => useManifestState().manifest;
export const tid = (path) => path.slice(1).replace(/[^a-z0-9]+/gi, "-").toLowerCase() || "home";
export const routeAt = (path) => INDEX?.byPath[path];
export const resolve = (pathname) => resolveRoute(INDEX,pathname);
export const catalogPath = (category) => {
  const list = INDEX?.parents[category] || [];
  return (chooseParent(list) || list[0])?.path || `/db/${category}`;
};
export const entityPath = (e) => {
  const list = INDEX?.parents[e.category] || [];
  const hit = chooseParent(list,e.facets);
  return hit ? `${hit.path}/${encodeURIComponent(e.slug)}` : `/db/${e.category}/${encodeURIComponent(e.slug)}`;
};
export const crumbsFor = (route, linkLast = false) => {
  const out = navigationCrumbs(INDEX,route,routeCrumbs(INDEX,route));
  if (!linkLast && out.length) out[out.length - 1] = [out[out.length - 1][0]];
  return out;
};
export const sectionOf = (route) => INDEX?.sectionById[route.section];
export const siblings = (route) => (sectionOf(route)?.routes || []).map((p) => INDEX.byPath[p]).filter(Boolean);
