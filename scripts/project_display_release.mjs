/** Compare the Pages candidate with public identities using the real browser adapter.
 * Provider rows stay in process memory; only effective (category, slug) pairs
 * go into the temporary parity report. No input or report is a Pages asset.
 */
import fs from "node:fs/promises";
import path from "node:path";
import { createGtaTownClient, GTA_TOWN_CATEGORIES } from "../frontend/src/lib/gtatownLive.mjs";
import { createDisplayProjection } from "../frontend/src/lib/gtatownDisplay.mjs";

const [candidateArg, beforeArg, indexArg] = process.argv.slice(2);
if (!candidateArg || !beforeArg || !indexArg) throw new Error("Usage: project_display_release.mjs candidate-data temp-before temp-identities");
const candidate = path.resolve(candidateArg), before = path.resolve(beforeArg), index = path.resolve(indexArg);
const privatePaths = [before, index];
if (privatePaths.some(p => p === candidate || p.startsWith(candidate + path.sep))) throw new Error("Audit files must not be written inside candidate data");
const origin = "https://pulsebreakpt.github.io";
const MAX = 16 * 1024 * 1024;
async function getPublic(file) {
  const response = await fetch(origin + "/ViceOS/data/" + file + ".json", { redirect: "error", signal: AbortSignal.timeout(25000), cache: "no-store" });
  if (!response.ok || !response.body) throw new Error("Cannot compare public " + file);
  const chunks = [];
  let size = 0;
  for await (const chunk of response.body) {
    size += chunk.length;
    if (size > MAX) throw new Error("Oversized public baseline " + file);
    chunks.push(chunk);
  }
  return JSON.parse(Buffer.concat(chunks).toString("utf8"));
}
await fs.mkdir(before, { recursive: false });
await Promise.all(["routes", "pages", "search-index"].map(async file =>
  fs.writeFile(path.join(before, file + ".json"), JSON.stringify(await getPublic(file)), { flag: "wx" })));
const provider = createGtaTownClient({ timeoutMs: 20000, fetcher: async (target, options) => {
  const headers = new Headers(options.headers);
  headers.set("Origin", origin);
  const response = await fetch(target, { ...options, headers, cache: "no-store" });
  const cors = response.headers.get("access-control-allow-origin");
  if (cors !== "*" && cors !== origin) throw new Error("Source no longer allows the Pages origin");
  return response;
} });
const verifiedFeeds = await Promise.all(GTA_TOWN_CATEGORIES.map(async category => [category, await provider.load(category)]));
const lookup = new Map(verifiedFeeds);
const runtime = createDisplayProjection({
  provider: { load: async category => lookup.get(category) },
  local: async name => {
    try {
      return JSON.parse(await fs.readFile(path.join(candidate, name + ".json"), "utf8"));
    } catch (error) {
      if (error.code === "ENOENT") error.response = { status: 404 };
      throw error;
    }
  }
});
const identities = (await runtime.index()).map(({ category, slug }) => ({ category, slug }));
await fs.writeFile(index, JSON.stringify(identities), { flag: "wx" });
console.log("Verified " + GTA_TOWN_CATEGORIES.length + " fresh source catalogues; projected " + identities.length + " candidate identities.");
