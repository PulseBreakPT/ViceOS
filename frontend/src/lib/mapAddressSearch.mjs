// GTA VI Landmarks Data (CC BY 4.0), GTADB.ORG and contributors.
// Five street/area fields adapted from map/data/6/landmarks.json; no coordinates imported.
export const mapAddressCredit = Object.freeze({
  source: "https://map.gtadb.org",
  licence: "https://creativecommons.org/licenses/by/4.0/",
});

const addresses = new Map([
  ["place-L172", ["Miramar Dr", "Crosstown, Vice City"]],
  ["place-L25", ["Shore Dr", "Ocean Beach, Vice Beach"]],
  ["place-L32", ["Shore Dr", "Ocean Beach, Vice Beach"]],
  ["place-L36", ["Shore Dr", "Ocean Beach, Vice Beach"]],
  ["place-L304", ["Historic Route 628", "Kelly County"]],
]);

const abbreviations = new Map([["dr", "drive"], ["ave", "avenue"], ["blvd", "boulevard"], ["st", "street"], ["rd", "road"], ["rte", "route"]]);
const routeWords = new Set(["drive", "avenue", "boulevard", "street", "road", "route"]);
const tokens = (value) => String(value ?? "").normalize("NFKD").toLowerCase().replace(/\p{M}/gu, "")
  .match(/[a-z0-9]+/g)?.map(word => abbreviations.get(word) ?? word) ?? [];

export function mapPinAddress(id) {
  return addresses.get(id)?.join(", ") ?? null;
}

function scoreAddress(entry, wanted, pinName) {
  const [street, district] = entry;
  const streetTokens = tokens(street);
  const fields = new Set([...streetTokens, ...tokens(district), ...tokens(pinName)]);
  if (wanted.length < 1 || !wanted.every(word => fields.has(word))) return false;
  // A district alone is not a street match. A house number must be documented verbatim.
  return wanted.some(word => !routeWords.has(word) && word.length >= 3 && streetTokens.includes(word));
}

export function searchMapPins(query, pins, aliases, pinIndex) {
  const nameQuery = String(query ?? "").trim().toLowerCase();
  if (nameQuery.length < 2 || !pins) return null;
  const wanted = tokens(nameQuery);
  const index = pinIndex ?? new Map(pins.map(pin => [pin[0], pin]));
  const results = [];
  const seen = new Set();
  for (const [id, entry] of addresses) {
    const pin = index.get(id);
    if (pin && scoreAddress(entry, wanted, pin[4])) {
      results.push(pin);
      seen.add(id);
    }
  }
  for (const pin of pins) {
    if (seen.has(pin[0])) continue;
    if (pin[4].toLowerCase().includes(nameQuery) || aliases?.[pin[0]]?.name?.toLowerCase().includes(nameQuery)) {
      results.push(pin);
      seen.add(pin[0]);
      if (results.length >= 40) break;
    }
  }
  return results;
}
