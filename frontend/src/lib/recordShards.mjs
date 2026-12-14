const own = (map, key) => map && Object.hasOwn(map, key) ? map[key] : undefined;
const object = value => value !== null && typeof value === "object" && !Array.isArray(value);
const validCategory = c => typeof c === "string" && /^[a-z0-9][a-z0-9-]{0,63}$/.test(c);
export const createReader = (load, manifest) => {
  const validatedVersion = /^[a-f0-9]{64}$/.test(manifest?.version ?? "") ? manifest.version : null;
  const allowed = new Set(Array.isArray(manifest?.categories) ? manifest.categories.filter(validCategory) : []);
  const memo = new Map();
  return async function read(category, slug, {eligible, masked} = {}) {
    // The existing application still owns the mask and only passes approved route entities.
    if (!eligible || masked) return null;
    const key = category + "/" + slug;
    if (validatedVersion && allowed.has(category)) {
      if (!memo.has(category)) memo.set(category, Promise.resolve().then(() => load("record-shards/" + validatedVersion + "/part-" + category, {timeout: 2000})).catch(() => { memo.delete(category); return null; }));
      const envelope = await memo.get(category);
      if (envelope?.category === category && envelope?.version === validatedVersion && object(envelope.records)) {
        const row = own(envelope.records, key);
        if (object(row) && row.key === category && row.slug === slug) return row;
      }
    }
    return own(await load("records"), key) ?? null;
  };
};
