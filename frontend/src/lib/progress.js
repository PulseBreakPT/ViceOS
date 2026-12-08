import { useMemo } from "react";
import { useApi } from "@/lib/api";
import { useProgress } from "@/lib/store";

export const PIN_GROUPS = ["Collectibles", "Activities", "Crime"];
export const foundKey = (kind, id) => `pin:${kind}:${id}`;
const TRACKED = [["missions", "Missions", "/walkthrough"], ["trophies", "Trophies", "/track/trophies"], ["challenges", "Challenges", "/challenges"],
  ["vehicles", "Vehicle collections", "/garage/collections"], ["outfits", "Wardrobe", "/style/wardrobe"]];
const sum = (list, key) => list.reduce((a, x) => a + x[key], 0);

export const useCompletion = () => {
  const { data: meta } = useApi("/meta");
  const { done } = useProgress();
  return useMemo(() => {
    if (!meta) return null;
    const by = {};
    Object.keys(done).forEach((k) => {
      const g = k.startsWith("pin:") ? `pin:${k.split(":")[1]}` : k.split("/")[0];
      by[g] = (by[g] || 0) + 1;
    });
    const rows = TRACKED.map(([key, label, to]) => ({ key, label, to, total: meta.counts[key] || 0, n: Math.min(by[key] || 0, meta.counts[key] || 0) }));
    const sets = meta.kinds.filter((k) => PIN_GROUPS.includes(k.group)).map((k) => ({ key: k.key, label: k.name, colour: k.colour, group: k.group, total: k.count, n: Math.min(k.count, by[`pin:${k.key}`] || 0) }));
    const all = [...rows, { key: "pins", label: "Map pins", to: "/map", n: sum(sets, "n"), total: sum(sets, "total") }];
    const got = sum(all, "n");
    const total = sum(all, "total");
    return { rows: all, sets, got, total, pct: total ? (got / total) * 100 : 0 };
  }, [meta, done]);
};
