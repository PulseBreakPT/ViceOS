import { mapLayerHref, progressPinKind } from "./mapLayers.mjs";

// Documented ViceOS changes, not a reconstruction of Rockstar's patch history.
export const mapPinHistory = Object.freeze({
  date: "2026-12-13",
  title: "14 clothing pins changed layer",
  before: "Shops & Services",
  after: "Clothing Pickups",
  kind: "x-clothing-pickups",
  change: "Layer corrected; pin IDs and positions unchanged.",
  revision: "https://github.com/PulseBreakPT/ViceOS/pull/200",
  source: "https://github.com/fbritoferreira/gta6",
  licence: "https://creativecommons.org/licenses/by/4.0/",
});

const clothing = [
  [
    "clothing-071",
    "Scuba Gear"
  ],
  [
    "clothing-072",
    "Scuba Gear"
  ],
  [
    "clothing-073",
    "Coastal Auto Care (clothing)"
  ],
  [
    "clothing-074",
    "Scuba Gear"
  ],
  [
    "clothing-075",
    "Scuba Gear (jetty)"
  ],
  [
    "clothing-076",
    "Scuba Gear (shipwreck)"
  ],
  [
    "clothing-077",
    "Donnie's Aviators"
  ],
  [
    "clothing-078",
    "Scuba Gear (last dock)"
  ],
  [
    "clothing-079",
    "Snakeskin Bucket Hat"
  ],
  [
    "clothing-080",
    "Scuba Gear"
  ],
  [
    "clothing-081",
    "Thrillbilly Merch Store"
  ],
  [
    "clothing-082",
    "Scuba Gear"
  ],
  [
    "clothing-083",
    "Scuba Gear"
  ],
  [
    "clothing-084",
    "Scuba Gear"
  ]
];

export const mapPinChanges = Object.freeze(clothing.map(([id, name]) => Object.freeze({
  id,
  name,
  upstreamAlias: `clothing-pickups-${9000 + Number(id.slice(-3))}`,
})));

export function changedPinHref(id) {
  if (!mapPinChanges.some(row => row.id === id)) return null;
  return `${mapLayerHref(mapPinHistory.kind)}&pin=${encodeURIComponent(id)}`;
}

export function changedPinWasFound(id, done) {
  const key = `pin:${progressPinKind(mapPinHistory.kind, id)}:${id}`;
  return Object.prototype.hasOwnProperty.call(done ?? {}, key) && done[key] === true;
}

export function filterMapPinChanges(query = "", foundOnly = false, done = {}) {
  const search = String(query ?? "").trim().toLowerCase();
  return mapPinChanges.filter(row => (!foundOnly || changedPinWasFound(row.id, done)) &&
    (!search || [row.id, row.name, row.upstreamAlias].some(field => field.toLowerCase().includes(search))));
}
