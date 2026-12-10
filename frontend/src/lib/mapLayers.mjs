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
