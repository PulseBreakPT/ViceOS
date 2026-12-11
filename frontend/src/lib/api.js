import { localMedia } from "./officialMedia";
import axios from "axios";
import useSWR from "swr";
import { collectCatalogue } from "./siteIntelligence.mjs";
import { STATIC_DATA_BASE, staticHttp } from "./staticApi";

export const STATIC_MODE = process.env.REACT_APP_STATIC_MODE === "true";
export const API = STATIC_MODE ? STATIC_DATA_BASE : `${process.env.REACT_APP_BACKEND_URL}/api`;
export const http = STATIC_MODE ? staticHttp : axios.create({ baseURL: API, timeout: 20000 });
export const fetcher = (url) => http.get(url).then((r) => r.data);

export const useApi = (path, opts) =>
  useSWR(path, fetcher, { revalidateOnFocus: false, dedupingInterval: 120000, keepPreviousData: false, errorRetryCount: 2, shouldRetryOnError: error => error?.response?.status !== 404 && error?.response?.status !== 400, ...opts });

const publicBase = (process.env.PUBLIC_URL || "").replace(/\/$/, "");
export const rs = (src, w = 1280) => {
  if (typeof src !== "string" || !src.trim()) return null;
  src = src.trim();
  const local = localMedia(src, w);
  if (local) return local;
  // A credit or a legacy upstream URL does not grant permission to show a file.
  // Pending URLs remain available as editorial references, not media requests.
  if (/^\/?static\/illustrations\/(?:gtadb|gtatown|hq)\/[a-z0-9-]+\.(?:svg|webp)$/.test(src)) {
    return publicBase + "/" + src.replace(/^\//, "");
  }
  return null;
};

export const fmtDate = (iso) =>
  new Date(`${iso}T12:00:00Z`).toLocaleDateString("en-US", { year: "numeric", month: "long", day: "numeric" });

export const useAll = (category, spoilers, extra = "") => {
  const key = category ? ["all-catalogue",category,Boolean(spoilers),extra] : null;
  const { data } = useSWR(key, ([,cat,show,filter]) => collectCatalogue(
    p=>fetcher(`/catalog/${cat}?limit=100&page=${p}&spoilers=${show}${filter}`),cat),
    {revalidateOnFocus:false,dedupingInterval:120000,keepPreviousData:false,errorRetryCount:2});
  return data || null;
};
export const money = (n) => `$${Math.round(n).toLocaleString("en-US")}`;
