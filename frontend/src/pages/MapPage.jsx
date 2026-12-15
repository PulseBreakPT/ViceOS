import { routeBannerArt, localMedia } from "@/lib/officialMedia";
import { AQUATIC_PIN, aliasLayerIndex, displayedPinKind, readMapFocus, readMapLayers, selectMapPinUrl, visiblePinGroups, writeMapLayers } from "@/lib/mapLayers.mjs";
import { mapCreditMetadata } from "@/lib/mapCredits.mjs";
import { mapAddressCredit, mapPinAddress, searchMapPins } from "@/lib/mapAddressSearch.mjs";
import { ReferenceLink } from "@/components/PublisherSources";
import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { Link, useSearchParams } from "react-router-dom";
import { Check, ChevronDown, ChevronUp, Download, Layers, Link2, Maximize2, Minus, Plus, RotateCcw, RotateCw, Search, X } from "lucide-react";
import { toast } from "sonner";
import { http, useApi } from "@/lib/api";
import { foundKey } from "@/lib/progress";
import { usePrefs, useProgress } from "@/lib/store";
import { usePage } from "@/lib/page";
import { Credit } from "@/components/kit";

const C = { water: "#0a0f2c", shallow: "#121b47", land: "#262850", sand: "#57506e", park: "#23463f", urban: "#34356a", street: "#4d4e86", main: "#8a8bc6", highway: "#ffb2c6", rail: "#15152c", label: "#fff9cb" };
const GROUPS = ["Collectibles", "Activities", "Crime", "Places", "Secrets", "Other"];
const CAM = { flat: { rot: 0, tilt: 1 }, tilted: { rot: -0.4, tilt: 0.5 } };
const TAU = Math.PI * 2;
const compactMap = () => window.matchMedia("(max-width: 767px), (max-height: 540px)").matches;
const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
const radius = (k, fit) => (k < fit * 2.5 ? 2.1 : k < 9 ? 3.2 : k < 22 ? 4.6 : 6.5);
const trace = (path, pts) => {
  path.moveTo(pts[0], pts[1]);
  for (let i = 2; i < pts.length; i += 2) path.lineTo(pts[i], pts[i + 1]);
};
const buildPaths = (g) => {
  const land = new Path2D();
  g.land.forEach((poly) => poly.forEach((r) => { trace(land, r); land.closePath(); }));
  const area = (rings) => { const p = new Path2D(); rings.forEach((r) => { trace(p, r); p.closePath(); }); return p; };
  const lines = (ls) => { const p = new Path2D(); ls.forEach((l) => trace(p, l)); return p; };
  return { land, shallow: area(g.surface.shallow), sand: area(g.surface.sand), park: area(g.surface.park), urban: area(g.surface.urban),
    street: lines(g.roads.street), main: lines(g.roads.main), highway: lines(g.roads.highway), rail: lines(g.rails) };
};

function MapPinCredits({ pin }) {
  const { links, adaptation } = mapCreditMetadata(pin);
  return (
    <>
      <div className="mt-4 flex flex-wrap items-baseline gap-x-3 gap-y-1">
        {pin.source && <Credit source={pin.source} />}
        {pin.reference_source && <Credit source={pin.reference_source} />}
        {links.map(({ url, label }) => (
          <ReferenceLink key={url} className="credit" href={url} target="_blank" rel="noopener noreferrer">{label}</ReferenceLink>
        ))}
      </div>
      {adaptation.map((note) => <p key={note} className="xs mute mb-0 mt-1">{note}</p>)}
    </>
  );
}

export default function MapPage({ route }) {
  const is3d = route.mode === "3d";
  usePage(route.title, route.theme);
  const { data: geo } = useApi("/map/geometry");
  const { data: pinData } = useApi("/map/pins");
  const [params, setParams] = useSearchParams();
  const { done, toggle } = useProgress();
  const [prefs] = usePrefs();
  const wrap = useRef(null);
  const cv = useRef(null);
  const layersButton = useRef(null);
  const view = useRef({ k: 1, x: 0, y: 0 });
  const cam = useRef({ ...(is3d ? CAM.tilted : CAM.flat) });
  const fit = useRef(1);
  const paths = useRef(null);
  const raf = useRef(0);
  const anim = useRef(0);
  const live = useRef({});
  const ptrs = useRef(new Map());
  const gesture = useRef(null);
  const skipFlight = useRef(null);
  const animate = useRef(true);
  animate.current = prefs.motion;
  const [pinDetails, setPinDetails] = useState(null);
  const [panel, setPanel] = useState(() => window.innerWidth >= 1024);
  const [query, setQuery] = useState("");
  const kinds = pinData?.kinds;
  const pins = pinData?.pins;

  const aliases = pinData?.aliases;
  const pinIndex = useMemo(() => new Map((pins || []).map(p => [p[0], p])), [pins]);
  const layers = useMemo(() => readMapLayers(params), [params]);
  const on = useMemo(() => kinds?.map(k => !layers || layers.has(k.key)), [kinds, layers]);
  const { pin: focusedPin, x: linkedX, y: linkedY } = readMapFocus(params, pinIndex, aliases, layers);
  const sel = useMemo(() => focusedPin ? {
    id: focusedPin[0], x: focusedPin[2], y: focusedPin[3], name: focusedPin[4],
    ...(pinDetails?.id === focusedPin[0] ? pinDetails.data : {}), kind: focusedPin[1],
  } : null, [focusedPin, pinDetails]);

  const setOn = update => {
    const values = update(on);
    const keys = kinds.filter((_, i) => values[i]).map(k => k.key);
    const next = writeMapLayers(params, keys, keys.length === kinds.length);
    if (next.toString() !== params.toString()) setParams(next, { replace: true });
  };
  const byKind = useMemo(() => pinData ? visiblePinGroups(pinData, on) : null, [pinData, on]);
  const aliasCounts = useMemo(() => {
    const counts = {};
    for (const alias of Object.values(aliases || {})) counts[alias.layer] = (counts[alias.layer] || 0) + 1;
    return counts;
  }, [aliases]);

  const draw = useCallback(() => {
    raf.current = 0;
    const c = cv.current;
    const P = paths.current;
    if (!c || !P) return;
    const ctx = c.getContext("2d");
    const dpr = window.devicePixelRatio || 1;
    const W = c.width / dpr;
    const H = c.height / dpr;
    const { k, x, y } = view.current;
    const { rot, tilt } = cam.current;
    const cx = W / 2;
    const cy = H / 2;
    const co = Math.cos(rot);
    const si = Math.sin(rot);
    const sxOf = (wx, wy) => cx + (wx * k + x - cx) * co - (wy * k + y - cy) * si;
    const syOf = (wx, wy) => cy + ((wx * k + x - cx) * si + (wy * k + y - cy) * co) * tilt;
    const L = live.current;
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.fillStyle = C.water;
    ctx.fillRect(0, 0, W, H);
    ctx.translate(cx, cy); ctx.scale(1, tilt); ctx.rotate(rot); ctx.translate(-cx, -cy);
    ctx.translate(x, y); ctx.scale(k, k);
    ctx.fillStyle = C.shallow; ctx.fill(P.shallow);
    ctx.fillStyle = C.land; ctx.fill(P.land, "evenodd");
    ctx.fillStyle = C.sand; ctx.fill(P.sand);
    ctx.fillStyle = C.park; ctx.fill(P.park);
    ctx.fillStyle = C.urban; ctx.fill(P.urban);
    ctx.lineCap = "round"; ctx.lineJoin = "round";
    ctx.strokeStyle = C.rail; ctx.lineWidth = Math.max(0.9 / k, 0.1); ctx.stroke(P.rail);
    if (k > fit.current * 2.2) { ctx.strokeStyle = C.street; ctx.lineWidth = Math.max(0.7 / k, 0.1); ctx.stroke(P.street); }
    ctx.strokeStyle = C.main; ctx.lineWidth = Math.max(1 / k, 0.18); ctx.stroke(P.main);
    ctx.globalAlpha = 0.85; ctx.strokeStyle = C.highway; ctx.lineWidth = Math.max(1.4 / k, 0.3); ctx.stroke(P.highway); ctx.globalAlpha = 1;
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);

    const r = radius(k, fit.current);
    const stem = is3d ? r * 2.4 + 5 : 0;
    if (L.groups && L.on) {
      L.groups.forEach((list, i) => {
        if (!L.on[i] || !list.length) return;
        const kind = L.kinds[i];
        const up = [];
        const found = [];
        for (const p of list) {
          const sx = sxOf(p[2], p[3]);
          const sy = syOf(p[2], p[3]);
          if (sx < -8 || sy < -8 || sx > W + 8 || sy > H + 8 + stem) continue;
          (L.done[foundKey(L.kinds[p[1]].key, p[0])] ? found : up).push(sx, sy);
        }
        if (stem && up.length) {
          ctx.beginPath();
          for (let j = 0; j < up.length; j += 2) { ctx.moveTo(up[j], up[j + 1]); ctx.lineTo(up[j], up[j + 1] - stem); }
          ctx.strokeStyle = kind.colour; ctx.globalAlpha = 0.45; ctx.lineWidth = 1; ctx.stroke(); ctx.globalAlpha = 1;
        }
        ctx.beginPath();
        for (let j = 0; j < up.length; j += 2) { ctx.moveTo(up[j] + r, up[j + 1] - stem); ctx.arc(up[j], up[j + 1] - stem, r, 0, TAU); }
        ctx.fillStyle = kind.colour;
        ctx.fill();
        if (r > 3) { ctx.strokeStyle = "#0c0d1bcc"; ctx.lineWidth = 1; ctx.stroke(); }
        if (found.length) {
          ctx.beginPath();
          for (let j = 0; j < found.length; j += 2) { ctx.moveTo(found[j] + r, found[j + 1]); ctx.arc(found[j], found[j + 1], r, 0, TAU); }
          ctx.globalAlpha = 0.25; ctx.fill(); ctx.globalAlpha = 1;
        }
      });
      if (k >= 26) {
        ctx.font = "500 12px Lexend, sans-serif"; ctx.textAlign = "left"; ctx.textBaseline = "middle";
        ctx.lineWidth = 3; ctx.strokeStyle = "#0a0f2ce6"; ctx.fillStyle = "#fff";
        let n = 0;
        for (let i = 0; i < L.groups.length && n < 140; i += 1) {
          if (!L.on[i]) continue;
          for (const p of L.groups[i]) {
            const sx = sxOf(p[2], p[3]);
            const sy = syOf(p[2], p[3]) - stem;
            if (sx < 0 || sy < 0 || sx > W || sy > H) continue;
            ctx.strokeText(p[4], sx + 10, sy); ctx.fillText(p[4], sx + 10, sy);
            n += 1;
            if (n >= 140) break;
          }
        }
      }
    }
    if (L.districts && k < 16) {
      const fs = clamp(11 + k * 1.3, 12, 28);
      ctx.font = `800 ${fs}px "Big Shoulders Display", sans-serif`; ctx.textAlign = "center"; ctx.textBaseline = "middle";
      ctx.lineWidth = 4; ctx.strokeStyle = "#0a0f2ccc"; ctx.fillStyle = C.label;
      for (const d of L.districts) {
        const t = d.name.toUpperCase();
        const sx = sxOf(d.x, d.y);
        const sy = syOf(d.x, d.y);
        ctx.strokeText(t, sx, sy); ctx.fillText(t, sx, sy);
      }
    }
    if (L.sel) {
      const sx = sxOf(L.sel.x, L.sel.y);
      const sy = syOf(L.sel.x, L.sel.y) - stem;
      ctx.beginPath(); ctx.arc(sx, sy, 13, 0, TAU); ctx.fillStyle = "#ffffff26"; ctx.fill();
      ctx.strokeStyle = "#fff"; ctx.lineWidth = 2.5; ctx.stroke();
      ctx.beginPath(); ctx.arc(sx, sy, 6, 0, TAU); ctx.fillStyle = L.kinds[L.sel.kind].colour; ctx.fill();
    }
  }, [is3d]);

  const schedule = useCallback(() => {
    if (!raf.current) raf.current = requestAnimationFrame(draw);
  }, [draw]);

  const unproject = useCallback((sx, sy) => {
    const { rot, tilt } = cam.current;
    const cx = cv.current.clientWidth / 2;
    const cy = cv.current.clientHeight / 2;
    const qx = sx - cx;
    const qy = (sy - cy) / tilt;
    const co = Math.cos(rot);
    const si = Math.sin(rot);
    return [cx + qx * co + qy * si, cy - qx * si + qy * co];
  }, []);

  const zoomAt = useCallback((px, py, k2) => {
    const v = view.current;
    const [ux, uy] = unproject(px, py);
    const k = clamp(k2, fit.current * 0.7, 90);
    const wx = (ux - v.x) / v.k;
    const wy = (uy - v.y) / v.k;
    view.current = { k, x: ux - wx * k, y: uy - wy * k };
    schedule();
  }, [schedule, unproject]);

  const flyTo = useCallback((wx, wy, k2) => {
    cancelAnimationFrame(anim.current);
    const el = wrap.current;
    if (!el) return;
    const w = el.clientWidth;
    const h = el.clientHeight;
    const from = { ...view.current };
    const k = clamp(k2, fit.current * 0.7, 90);
    if (!animate.current) {
      view.current = { k, x: w / 2 - wx * k, y: h / 2 - wy * k };
      schedule();
      return;
    }
    const cx0 = (w / 2 - from.x) / from.k;
    const cy0 = (h / 2 - from.y) / from.k;
    const t0 = performance.now();
    const step = (t) => {
      const p = Math.min(1, (t - t0) / 750);
      const e = 1 - (1 - p) ** 3;
      const kk = from.k * (k / from.k) ** e;
      const cx = cx0 + (wx - cx0) * e;
      const cy = cy0 + (wy - cy0) * e;
      view.current = { k: kk, x: w / 2 - cx * kk, y: h / 2 - cy * kk };
      schedule();
      if (p < 1) anim.current = requestAnimationFrame(step);
    };
    anim.current = requestAnimationFrame(step);
  }, [schedule]);

  const turn = useCallback((dr, dt) => {
    cam.current = { rot: cam.current.rot + dr, tilt: clamp(cam.current.tilt + dt, 0.3, 1) };
    schedule();
  }, [schedule]);

  const select = useCallback((p, fly) => {
    const next = selectMapPinUrl(params, p, kinds, aliases);
    if (focusedPin === p) {
      if (fly) flyTo(p[2], p[3], Math.max(view.current.k, 14));
      if (compactMap()) setPanel(false);
    } else {
      skipFlight.current = fly ? null : p[0];
    }
    if (next.toString() !== params.toString()) setParams(next, { replace: true });
  }, [params, kinds, aliases, focusedPin, flyTo, setParams]);

  const deselect = useCallback(() => {
    const next = new URLSearchParams(params);
    next.delete("pin");
    if (next.toString() !== params.toString()) setParams(next, { replace: true });
  }, [params, setParams]);

  useEffect(() => {
    const el = wrap.current;
    const c = cv.current;
    const resize = () => {
      const dpr = window.devicePixelRatio || 1;
      c.width = Math.round(el.clientWidth * dpr);
      c.height = Math.round(el.clientHeight * dpr);
      schedule();
    };
    const ro = new ResizeObserver(resize);
    ro.observe(el);
    resize();
    return () => {
      ro.disconnect();
      cancelAnimationFrame(raf.current);
      cancelAnimationFrame(anim.current);
      raf.current = 0;
    };
  }, [schedule]);

  const reset = useCallback((instant) => {
    if (!geo) return;
    const [x0, y0, x1, y1] = geo.bbox;
    const el = wrap.current;
    const k = Math.min(el.clientWidth / (x1 - x0), el.clientHeight / (y1 - y0)) * 0.9;
    fit.current = k;
    cam.current = { ...(is3d ? CAM.tilted : CAM.flat) };
    if (instant) {
      view.current = { k, x: (el.clientWidth - (x0 + x1) * k) / 2, y: (el.clientHeight - (y0 + y1) * k) / 2 };
      schedule();
    } else flyTo((x0 + x1) / 2, (y0 + y1) / 2, k);
  }, [geo, flyTo, schedule, is3d]);

  useEffect(() => {
    if (!geo) return;
    paths.current = buildPaths(geo);
    reset(true);
    if (document.fonts?.ready) document.fonts.ready.then(schedule);
  }, [geo]); // eslint-disable-line react-hooks/exhaustive-deps

  // The URL is the source of truth for both links and browser history.
  // Layer toggles leave the pin and camera alone unless a legacy alias changes identity.
  useEffect(() => {
    if (!pinData || !geo) return;
    if (focusedPin) {
      if (skipFlight.current !== focusedPin[0]) flyTo(focusedPin[2], focusedPin[3], Math.max(view.current.k, 14));
      if (compactMap()) setPanel(false);
    } else if (linkedX !== null && linkedY !== null) {
      const [minX, minY, maxX, maxY] = geo.bbox;
      flyTo(clamp(linkedX, minX, maxX), clamp(linkedY, minY, maxY), fit.current * 7);
    }
    skipFlight.current = null;
  }, [pinData, geo, focusedPin, linkedX, linkedY, flyTo]);

  useEffect(() => {
    if (!focusedPin) return;
    let active = true;
    const id = focusedPin[0];
    http.get(`/map/pins/${encodeURIComponent(id)}`)
      .then(({ data }) => { if (active) setPinDetails({ id, data }); })
      .catch(() => {});
    return () => { active = false; };
  }, [focusedPin]);

  useEffect(() => {
    live.current = { on, sel, done, groups: byKind, kinds, districts: geo?.districts };
    schedule();
  }, [on, sel, done, byKind, kinds, geo, schedule]);

  useEffect(() => {
    const c = cv.current;
    const onWheel = (e) => {
      e.preventDefault();
      cancelAnimationFrame(anim.current);
      const r = c.getBoundingClientRect();
      zoomAt(e.clientX - r.left, e.clientY - r.top, view.current.k * Math.exp(-e.deltaY * 0.0016));
    };
    c.addEventListener("wheel", onWheel, { passive: false });
    return () => c.removeEventListener("wheel", onWheel);
  }, [zoomAt]);

  const local = (e) => {
    const r = cv.current.getBoundingClientRect();
    return [e.clientX - r.left, e.clientY - r.top];
  };
  const pickAt = (px, py) => {
    const L = live.current;
    if (!L.groups || !L.on) return;
    const { k, x, y } = view.current;
    const { rot, tilt } = cam.current;
    const cx = cv.current.clientWidth / 2;
    const cy = cv.current.clientHeight / 2;
    const co = Math.cos(rot);
    const si = Math.sin(rot);
    const stem = is3d ? radius(k, fit.current) * 2.4 + 5 : 0;
    let best = null;
    let bd = 16 * 16;
    L.groups.forEach((list, i) => {
      if (!L.on[i]) return;
      for (const p of list) {
        const key = L.kinds[p[1]].key;
        const ax = p[2] * k + x - cx;
        const ay = p[3] * k + y - cy;
        const dx = cx + ax * co - ay * si - px;
        const dy = cy + (ax * si + ay * co) * tilt - (stem && !L.done[foundKey(key, p[0])] ? stem : 0) - py;
        const d = dx * dx + dy * dy;
        if (d < bd) { bd = d; best = p; }
      }
    });
    if (best) select(best, false);
    else if (L.sel) deselect();
  };
  const spread = (pts) => Math.hypot(pts[0][0] - pts[1][0], pts[0][1] - pts[1][1]);
  const panFrom = (px, py, moved) => ({ type: "pan", px, py, u: unproject(px, py), v: { ...view.current }, moved });
  const onDown = (e) => {
    cancelAnimationFrame(anim.current);
    e.currentTarget.setPointerCapture(e.pointerId);
    const [px, py] = local(e);
    ptrs.current.set(e.pointerId, [px, py]);
    const pts = [...ptrs.current.values()];
    if (pts.length > 1) gesture.current = { type: "pinch", d: spread(pts) };
    else if (is3d && (e.shiftKey || e.button === 2)) gesture.current = { type: "spin", px, py, cam: { ...cam.current } };
    else gesture.current = panFrom(px, py, false);
  };
  const onMove = (e) => {
    if (!ptrs.current.has(e.pointerId)) return;
    const [px, py] = local(e);
    ptrs.current.set(e.pointerId, [px, py]);
    const g = gesture.current;
    if (!g) return;
    if (g.type === "pan") {
      if (Math.abs(px - g.px) + Math.abs(py - g.py) > 5) g.moved = true;
      if (g.moved) {
        const [ux, uy] = unproject(px, py);
        view.current = { k: g.v.k, x: g.v.x + ux - g.u[0], y: g.v.y + uy - g.u[1] };
        schedule();
      }
    } else if (g.type === "spin") {
      cam.current = { rot: g.cam.rot + (px - g.px) * 0.008, tilt: clamp(g.cam.tilt + (py - g.py) * 0.004, 0.3, 1) };
      schedule();
    } else {
      const pts = [...ptrs.current.values()];
      if (pts.length < 2) return;
      const d = spread(pts);
      zoomAt((pts[0][0] + pts[1][0]) / 2, (pts[0][1] + pts[1][1]) / 2, view.current.k * (d / g.d));
      g.d = d;
    }
  };
  const onUp = (e) => {
    const g = gesture.current;
    const had = ptrs.current.size;
    ptrs.current.delete(e.pointerId);
    if (e.type === "pointerup" && g?.type === "pan" && !g.moved && had === 1) pickAt(...local(e));
    const pts = [...ptrs.current.values()];
    gesture.current = pts.length === 1 ? panFrom(pts[0][0], pts[0][1], true) : null;
  };
  const nudge = (sx, sy) => {
    const cx = cv.current.clientWidth / 2;
    const cy = cv.current.clientHeight / 2;
    const [ax, ay] = unproject(cx, cy);
    const [bx, by] = unproject(cx + sx, cy + sy);
    view.current = { ...view.current, x: view.current.x + bx - ax, y: view.current.y + by - ay };
    schedule();
  };
  const onKey = (e) => {
    const c = cv.current;
    const cx = c.clientWidth / 2;
    const cy = c.clientHeight / 2;
    const move = { ArrowLeft: [80, 0], ArrowRight: [-80, 0], ArrowUp: [0, 80], ArrowDown: [0, -80] }[e.key];
    const spin = is3d && { q: [-0.2, 0], e: [0.2, 0], r: [0, -0.1], f: [0, 0.1] }[e.key.toLowerCase()];
    if (move) { nudge(...move); e.preventDefault(); }
    else if (spin) turn(...spin);
    else if (e.key === "+" || e.key === "=") zoomAt(cx, cy, view.current.k * 1.5);
    else if (e.key === "-") zoomAt(cx, cy, view.current.k / 1.5);
    else if (e.key === "0") reset(false);
    else if (e.key === "Escape" && sel) deselect();
  };
  const zoomBy = (f) => zoomAt(cv.current.clientWidth / 2, cv.current.clientHeight / 2, view.current.k * f);

  const results = useMemo(() => searchMapPins(query, pins, aliases, pinIndex), [query, pins, aliases, pinIndex]);
  const grouped = useMemo(() => (kinds
    ? GROUPS.map((name) => ({ name, items: kinds.map((kd, i) => ({ ...kd, i })).filter((kd) => (GROUPS.includes(kd.group) ? kd.group : "Other") === name) })).filter((g) => g.items.length)
    : []), [kinds]);
  const found = useMemo(() => {
    const m = {};
    for (const [key, checked] of Object.entries(done)) {
      if (!checked || !key.startsWith("pin:")) continue;
      const [, kind, id] = key.split(":");
      const layer = displayedPinKind(kind, id);
      m[layer] = (m[layer] || 0) + 1;
      const alias = aliases?.[id]?.layer;
      if (alias && alias !== layer) m[alias] = (m[alias] || 0) + 1;
    }
    return m;
  }, [done, aliases]);
  const activeCount = on ? on.filter(Boolean).length : 0;
  const setAll = (value, items) => setOn((o) => o.map((v, i) => (!items || items.some((it) => it.i === i) ? value : v)));
  const selKind = sel && kinds ? kinds[sel.kind] : null;
  const selKey = sel && selKind ? foundKey(selKind.key, sel.id) : null;
  const selAlias = sel && aliases?.[sel.id];
  const aliasSelected = sel?.id === AQUATIC_PIN && selAlias && !on?.[sel.kind] && on?.[aliasLayerIndex(kinds, selAlias)];
  const selTitle = aliasSelected ? selAlias.name : sel?.name;
  const copy = async () => {
    try { await navigator.clipboard.writeText(window.location.href); toast("Pin link copied"); }
    catch { toast("Copy the address bar link to share this pin"); }
  };
  const exportImage = () => {
    const src = cv.current;
    const out = document.createElement("canvas");
    out.width = src.width;
    out.height = src.height;
    const ctx = out.getContext("2d");
    const dpr = window.devicePixelRatio || 1;
    const text = `${geo.credit} · GTA VI Companion (unofficial)`;
    ctx.drawImage(src, 0, 0);
    ctx.font = `500 ${12 * dpr}px Lexend, sans-serif`;
    ctx.fillStyle = "#0a0f2cd9";
    ctx.fillRect(0, out.height - 28 * dpr, ctx.measureText(text).width + 24 * dpr, 28 * dpr);
    ctx.fillStyle = "#fff";
    ctx.textBaseline = "middle";
    ctx.fillText(text, 12 * dpr, out.height - 14 * dpr);
    out.toBlob((blob) => {
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = "leonida-map.png";
      a.click();
      setTimeout(() => URL.revokeObjectURL(url), 1000);
      toast("Map image exported");
    });
  };

  const layersOpen = Boolean(panel && on && !results);
  const closeLayers = () => {
    layersButton.current?.focus({ preventScroll: true });
    setPanel(false);
  };

  return (
    <div className="map" ref={wrap} data-testid="map-page" data-mode={is3d ? "3d" : "2d"} data-layers={panel && !results ? "open" : "closed"} data-search={results ? "open" : "closed"}>
      <h1 className="sr-only">{route.title} of Leonida</h1>
      <canvas ref={cv} className="map__canvas" tabIndex={0} role="application" data-testid="map-canvas"
        aria-label={`${route.title} of Leonida. Drag to pan, scroll or pinch to zoom, arrow keys to move, plus and minus to zoom.${is3d ? " Hold Shift and drag, or press Q, E, R and F, to rotate and tilt." : ""} Use the search field to find a pin by name.`}
        onPointerDown={onDown} onPointerMove={onMove} onPointerUp={onUp} onPointerCancel={onUp} onKeyDown={onKey} onContextMenu={(e) => is3d && e.preventDefault()}
        onDoubleClick={(e) => zoomAt(...local(e), view.current.k * 1.8)} />
      {routeBannerArt(route) && <div className="map-official-banner" aria-hidden="true" style={{ "--scene": `url("${localMedia(routeBannerArt(route), 1600)}")` }} />}
      {(!geo || !pinData) && <div className="map__loading" data-testid="map-loading"><p className="d4">Loading the map…</p></div>}

      <div className="map__tools">
        <div className="map__search min-w-[6rem]">
          <label>
            <span className="sr-only">Search map pins or documented streets</span>
            <Search className="absolute left-[1.1rem] top-[calc(var(--btn-h)/2)] -translate-y-1/2 w-4 h-4 text-[var(--t-300)] pointer-events-none" aria-hidden="true" />
            <input type="search" className="input glass !pl-11" value={query} onChange={(e) => setQuery(e.target.value)}
              onKeyDown={(e) => { if (e.key === "Escape" && query) { e.preventDefault(); setQuery(""); } }}
              placeholder="Search pins or streets" data-testid="map-search-input" />
          </label>
          {results && (
            <ul className="map__results glass" data-testid="map-search-results">
              {results.length === 0 && <li className="sm soft p-3">No pins match “{query.trim()}”.</li>}
              {results.map((p) => (
                <li key={p[0]}>
                  <button type="button" className="layer" aria-pressed="true" onClick={() => { select(p, true); setQuery(""); }} data-testid={`map-result-${p[0]}`}>
                    <i className="dot" style={{ background: kinds[p[1]].colour }} />
                    <span className="min-w-0 flex-1"><span className="block truncate">{p[4]}</span><span className="xs mute block truncate">{kinds[p[1]].name}{mapPinAddress(p[0]) ? ` · ${mapPinAddress(p[0])}` : ""}</span></span>
                  </button>
                </li>
              ))}
              {results.some(p => mapPinAddress(p[0])) && <li className="xs mute p-3" data-testid="map-address-credit">
                Game streets: <ReferenceLink className="credit" href={mapAddressCredit.source} target="_blank" rel="noopener noreferrer">GTA VI Landmarks Data</ReferenceLink>
                {" · "}<ReferenceLink className="credit" href={mapAddressCredit.licence} target="_blank" rel="noopener noreferrer">CC BY 4.0</ReferenceLink>{" · Selected fields adapted by ViceOS."}
              </li>}
            </ul>
          )}
        </div>
        <button ref={layersButton} type="button" className="btn btn--ghost glass" onClick={() => { setQuery(""); setPanel((v) => results ? true : !v); }} aria-expanded={layersOpen} aria-controls={layersOpen ? "map-layers" : undefined} data-testid="map-layers-button">
          <Layers aria-hidden="true" /> <span>Layers</span> <span className="count" data-testid="map-layers-count">{activeCount}</span>
        </button>
        <Link to={{ pathname: is3d ? "/map" : "/3d", search: params.toString() ? `?${params}` : "" }} className="btn btn--ghost glass" aria-label={is3d ? "Switch to the flat 2D map" : "Switch to the tilted 3D map"} data-testid="map-mode-link">{is3d ? "2D" : "3D"}</Link>
        <button type="button" className="btn btn--ghost glass" disabled={!geo} onClick={exportImage} aria-label="Export this view as an image" data-testid="map-export-button">
          <Download aria-hidden="true" /> <span className="hidden md:inline">Export image</span>
        </button>
      </div>

      {layersOpen && (
        <section className="map__panel glass" id="map-layers" aria-label="Map layers" data-testid="map-layers-panel">
          <div className="flex items-center justify-between gap-2 mb-4">
            <h2 className="d3">Layers</h2>
            <div className="flex items-center gap-2">
              <button type="button" className="chip" onClick={() => setAll(true)} data-testid="map-layers-all">All</button>
              <button type="button" className="chip" onClick={() => setAll(false)} data-testid="map-layers-none">None</button>
              <button type="button" className="icon-btn icon-btn--sm" onClick={closeLayers} aria-label="Close layers" data-testid="map-layers-close"><X /></button>
            </div>
          </div>
          {grouped.map((g) => {
            const all = g.items.every((it) => on[it.i]);
            return (
              <div key={g.name} className="mb-5">
                <button type="button" className="d4 flex items-center justify-between w-full bg-transparent border-0 p-0 mb-2 cursor-pointer" onClick={() => setAll(!all, g.items)}
                  aria-label={`${all ? "Hide" : "Show"} all ${g.name}`} data-testid={`map-group-${g.name.toLowerCase()}`}>
                  <span>{g.name}</span><span className="xs mute normal-case tracking-normal font-[var(--font-text)]">{all ? "Hide all" : "Show all"}</span>
                </button>
                {g.items.map((it) => (
                  <button key={it.key} type="button" className="layer" aria-pressed={on[it.i]} onClick={() => setOn((o) => o.map((v, i) => (i === it.i ? !v : v)))} data-testid={`map-layer-${it.key}`}>
                    <i className="dot" style={{ background: it.colour }} />
                    <span className="flex-1 truncate">{it.name}</span>
                    <span className="xs mute tabular-nums">{found[it.key] ? `${found[it.key]}/` : ""}{it.count + (aliasCounts[it.key] || 0)}</span>
                    <span className="layer__check">{on[it.i] && <Check />}</span>
                  </button>
                ))}
              </div>
            );
          })}
        </section>
      )}

      {sel && selKind && (
        <section className="map__info glass" aria-live="polite" aria-label="Selected pin" data-testid="map-pin-info">
          <div className="flex items-start justify-between gap-3">
            <div className="min-w-0">
              <span className="chip"><i className="dot" style={{ background: selKind.colour }} />{sel.type || selKind.name}</span>
              <h2 className="d3 mt-3 break-words" data-testid="map-pin-name">{selTitle}</h2>
              {sel.area && <p className="sm soft mt-1 mb-0">{sel.area}</p>}
            </div>
            <button type="button" className="icon-btn icon-btn--sm" onClick={deselect} aria-label="Close pin details" data-testid="map-pin-close"><X /></button>
          </div>
          {sel.description && <p className="sm mt-3 mb-0" data-testid="map-pin-description">{sel.description}</p>}
          {sel.edition && <p className="sm soft mt-2 mb-0">Edition: {sel.edition}</p>}
          {sel.real_world && <p className="sm soft mt-2 mb-0"><ReferenceLink href={sel.real_world.url} target="_blank" rel="noopener noreferrer" className="credit" data-testid="map-real-world-link">{sel.real_world.name} · Google Maps</ReferenceLink> · Community match</p>}
          {sel.discovery && <div className="mt-4">
            <h3 className="d4">{sel.discovery.name}</h3>
            <p className="sm soft mt-2 mb-0" data-testid="map-pin-discovery">{sel.discovery.note}</p>
            <Credit source={sel.discovery.source} />
          </div>}
          <div className="flex flex-wrap gap-2 mt-4">
            <button type="button" className="btn btn--ghost btn--sm" aria-pressed={Boolean(done[selKey])} onClick={() => toggle(selKey)} data-testid="map-pin-found-toggle">
              <Check aria-hidden="true" /> {done[selKey] ? "Found" : "Mark as found"}
            </button>
            <button type="button" className="btn btn--ghost btn--sm" onClick={copy} data-testid="map-pin-copy-link"><Link2 aria-hidden="true" /> Copy link</button>
          </div>
          <MapPinCredits pin={sel} />
        </section>
      )}

      <div className="map__zoom">
        <button type="button" className="icon-btn glass" onClick={() => zoomBy(1.6)} aria-label="Zoom in" data-testid="map-zoom-in"><Plus /></button>
        <button type="button" className="icon-btn glass" onClick={() => zoomBy(1 / 1.6)} aria-label="Zoom out" data-testid="map-zoom-out"><Minus /></button>
        <button type="button" className="icon-btn glass" onClick={() => reset(false)} aria-label="Reset view" data-testid="map-zoom-reset"><Maximize2 /></button>
        {is3d && (
          <>
            <button type="button" className="icon-btn glass" onClick={() => turn(-0.26, 0)} aria-label="Rotate left" data-testid="map-rotate-left"><RotateCcw /></button>
            <button type="button" className="icon-btn glass" onClick={() => turn(0.26, 0)} aria-label="Rotate right" data-testid="map-rotate-right"><RotateCw /></button>
            <button type="button" className="icon-btn glass" onClick={() => turn(0, -0.1)} aria-label="Tilt more" data-testid="map-tilt-more"><ChevronUp /></button>
            <button type="button" className="icon-btn glass" onClick={() => turn(0, 0.1)} aria-label="Tilt less" data-testid="map-tilt-less"><ChevronDown /></button>
          </>
        )}
      </div>
      <div className="map__credit flex flex-wrap items-center gap-x-4 gap-y-1">
        {geo && <ReferenceLink className="credit w-fit" href={geo.credit_url} target="_blank" rel="noopener noreferrer" data-testid="map-credit">{geo.credit}</ReferenceLink>}
        {is3d && <span className="xs mute hidden md:inline" data-testid="map-3d-hint">Shift + drag to rotate and tilt</span>}
      </div>
    </div>
  );
}
