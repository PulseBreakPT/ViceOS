// Keep the FNV-1a bucket calculation in sync with the static exporter.
export function mapDetailBucket(id) {
  let hash = 2166136261;
  for (const byte of new TextEncoder().encode(id)) {
    hash = Math.imul(hash ^ byte, 16777619) >>> 0;
  }
  return hash % 32;
}

const own = (value, key) =>
  value && Object.prototype.hasOwnProperty.call(value, key) ? value[key] : undefined;

export async function readStaticMapDetail(load, id) {
  // MapPage already requested this file; staticFile deduplicates it.
  const index = await load("map/pins").catch(() => null);
  const version = index?.detailsVersion;
  if (typeof version === "string" && /^[a-f0-9]{64}$/.test(version)) {
    const key = String(mapDetailBucket(id)).padStart(2, "0");
    // Retain the old file for previous deployments and partial cache rollovers.
    const shard = await load("map/detail-shards/" + version + "/" + key).catch(() => null);
    if (shard && typeof shard === "object" && !Array.isArray(shard)) {
      const detail = own(shard, id);
      if (detail && typeof detail === "object" && detail.id === id) return detail;
      // A valid JSON bucket can still be incomplete. Only retry known pins:
      // unknown detail links should not trigger the large fallback download.
      if (!Array.isArray(index.pins) || !index.pins.some(row => row?.[0] === id)) return undefined;
    }
  }
  return own(await load("map/details"), id);
}
