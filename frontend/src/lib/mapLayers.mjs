// Before the layer split, BASE jump links selected both jumps and gear.
export function readMapLayers(params) {
  const raw = params.get("layers");
  if (raw === null) return null;
  const keys = new Set(raw.split(",").filter(Boolean));
  if (params.get("layers_v") !== "2" && keys.has("basejump")) keys.add("parachute");
  return keys;
}

export function writeMapLayers(params, keys, all) {
  const next = new URLSearchParams(params);
  if (all) {
    next.delete("layers");
    next.delete("layers_v");
  } else {
    next.set("layers", keys.join(","));
    if (keys.includes("basejump") || keys.includes("parachute")) next.set("layers_v", "2");
    else next.delete("layers_v");
  }
  return next;
}

export const mapLayerHref = kind => `/map?${writeMapLayers("", [kind], false)}`;

// Preserve the saved key and restore the correct new layer's badge count.
export const progressPinKind = kind => kind === "parachute" ? "basejump" : kind;
export const displayedPinKind = (kind, id) =>
  kind === "basejump" && /^parachuting-\d+$/.test(id) ? "parachute" : kind;

// A discovery may also be a Secret. Keep one pin and one saved key.
export function aliasLayerIndex(kinds, alias) {
  return alias ? kinds.findIndex(kind => kind.key === alias.layer) : -1;
}

export function visiblePinGroups({ kinds, pins, aliases }, on) {
  const groups = kinds.map(() => []);
  const indices = new Map(kinds.map((kind, i) => [kind.key, i]));
  for (const pin of pins) {
    const primary = pin[1];
    const secondary = indices.get(aliases?.[pin[0]]?.layer);
    if (on?.[primary]) groups[primary].push(pin);
    else if (secondary !== undefined && on?.[secondary]) groups[secondary].push(pin);
  }
  return groups;
}

export const AQUATIC_PIN = "easter-egg-051";
export const LEGACY_LEVIATHAN_PIN = "easter-egg-113";

// Dive-only bookmarks from the earlier map should open the corrected point.
// Secrets bookmarks continue to open the existing southern viewpoint.
export function resolveMapPinId(id, layers, aliases) {
  return id === LEGACY_LEVIATHAN_PIN && layers?.has("underwater") &&
    !layers.has("x-easter-egg") && aliases?.[AQUATIC_PIN]?.layer === "underwater"
    ? AQUATIC_PIN : id;
}
