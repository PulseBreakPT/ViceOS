import axios from "axios";
import useSWR from "swr";
import { staticHttp } from "./staticApi";

export const STATIC_MODE = process.env.REACT_APP_STATIC_MODE === "true";
export const API = STATIC_MODE ? (process.env.PUBLIC_URL || "") + "/data" : `${process.env.REACT_APP_BACKEND_URL}/api`;
export const http = STATIC_MODE ? staticHttp : axios.create({ baseURL: API });
export const fetcher = (url) => http.get(url).then((r) => r.data);

export const useApi = (path, opts) =>
  useSWR(path, fetcher, { revalidateOnFocus: false, dedupingInterval: 120000, keepPreviousData: true, ...opts });

const RS = "https://www.rockstargames.com";
export const rs = (src, w = 1280) => {
  if (!src) return null;
  if (src.startsWith("http")) return src;
  return /\.(svg|mp3|mp4)$/.test(src) ? `${RS}${src}` : `${RS}${src}?akim=1&imdensity=1&imwidth=${w}`;
};

export const fmtDate = (iso) =>
  new Date(`${iso}T12:00:00Z`).toLocaleDateString("en-US", { year: "numeric", month: "long", day: "numeric" });

export const useAll = (category, spoilers, extra = "") => {
  const url = (p) => (category ? `/catalog/${category}?limit=100&page=${p}&spoilers=${spoilers}${extra}` : null);
  const a = useApi(url(1));
  const pages = a.data?.pages || 1;
  const b = useApi(pages > 1 ? url(2) : null);
  const c = useApi(pages > 2 ? url(3) : null);
  if (!a.data || (pages > 1 && !b.data) || (pages > 2 && !c.data)) return null;
  return [...a.data.items, ...(b.data?.items || []), ...(c.data?.items || [])].filter((e) => e.category === category);
};
export const money = (n) => `$${Math.round(n).toLocaleString("en-US")}`;
