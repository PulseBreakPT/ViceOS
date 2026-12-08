import { useEffect, useRef, useState } from "react";
import { useApi } from "@/lib/api";

const TAU = Math.PI * 2;

export const MiniMap = ({ points, line, onPick, label = "Map of Leonida", className = "" }) => {
  const { data: geo } = useApi("/map/geometry");
  const ref = useRef(null);
  const t = useRef(null);
  const [size, setSize] = useState(0);

  useEffect(() => {
    const ro = new ResizeObserver(([e]) => setSize(Math.round(e.contentRect.width)));
    ro.observe(ref.current);
    return () => ro.disconnect();
  }, []);

  useEffect(() => {
    const c = ref.current;
    if (!geo || !c.clientWidth) return;
    const dpr = window.devicePixelRatio || 1;
    const W = c.clientWidth;
    const H = c.clientHeight;
    c.width = Math.round(W * dpr);
    c.height = Math.round(H * dpr);
    const [x0, y0, x1, y1] = geo.bbox;
    const k = Math.min(W / (x1 - x0), H / (y1 - y0)) * 0.94;
    const ox = (W - (x0 + x1) * k) / 2;
    const oy = (H - (y0 + y1) * k) / 2;
    t.current = { k, ox, oy };
    const ctx = c.getContext("2d");
    ctx.setTransform(k * dpr, 0, 0, k * dpr, ox * dpr, oy * dpr);
    const land = new Path2D();
    geo.land.forEach((poly) => poly.forEach((r) => {
      land.moveTo(r[0], r[1]);
      for (let i = 2; i < r.length; i += 2) land.lineTo(r[i], r[i + 1]);
      land.closePath();
    }));
    ctx.fillStyle = "#262850";
    ctx.fill(land, "evenodd");
    const roads = new Path2D();
    geo.roads.highway.forEach((l) => {
      roads.moveTo(l[0], l[1]);
      for (let i = 2; i < l.length; i += 2) roads.lineTo(l[i], l[i + 1]);
    });
    ctx.strokeStyle = "#ffb2c655";
    ctx.lineWidth = 1 / k;
    ctx.stroke(roads);
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    if (line?.length > 1) {
      ctx.beginPath();
      line.forEach(([x, y], i) => (i ? ctx.lineTo(x * k + ox, y * k + oy) : ctx.moveTo(x * k + ox, y * k + oy)));
      ctx.strokeStyle = "#fff9cb";
      ctx.lineWidth = 1.4;
      ctx.lineJoin = "round";
      ctx.stroke();
    }
    (points || []).forEach((p) => {
      ctx.beginPath();
      ctx.arc(p.x * k + ox, p.y * k + oy, p.r || 3, 0, TAU);
      ctx.fillStyle = p.colour || "#ffb2c6";
      ctx.fill();
      if (p.ring) { ctx.strokeStyle = "#fff"; ctx.lineWidth = 2; ctx.stroke(); }
    });
  }, [geo, points, line, size]);

  const pick = (e) => {
    if (!t.current) return;
    const r = ref.current.getBoundingClientRect();
    onPick([(e.clientX - r.left - t.current.ox) / t.current.k, (e.clientY - r.top - t.current.oy) / t.current.k]);
  };
  return <canvas ref={ref} className={`minimap ${onPick ? "minimap--pick" : ""} ${className}`} role="img" aria-label={label} onClick={onPick ? pick : undefined} data-testid="minimap" />;
};
