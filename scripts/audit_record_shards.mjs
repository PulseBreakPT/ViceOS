import { readFile } from "node:fs/promises";
import { resolve } from "node:path";
import { gzipSync } from "node:zlib";

const route = "/activities/fishing";
const category = "activities";

export async function auditRecordShards(context, base, build, mode, manifest) {
  if (!manifest || !["desktop", "mobile"].includes(mode)) return {};
  const revision = manifest.version;
  if (!/^[a-f0-9]{64}$/.test(revision ?? "") || !manifest.categories?.includes(category)) {
    throw Error("Record shard preview lacks a valid activities fixture");
  }
  const part = "data/record-shards/" + revision + "/part-" + category + ".json";
  const legacy = "data/records.json";
  const [wholeBytes, partBytes] = await Promise.all([legacy, part].map(file => readFile(resolve(build, file))));
  const compressedBytes = data => gzipSync(data, { level: 6 }).length;
  const localGzipBytes = { legacy: compressedBytes(wholeBytes), activityShard: compressedBytes(partBytes) };
  if (localGzipBytes.activityShard >= localGzipBytes.legacy) throw Error("Activities shard exceeds legacy payload");
  const origin = new URL(base).origin;
  const prefix = new URL("data/record-shards/", base).pathname;
  const monolith = new URL(legacy, base).pathname;
  const shard = new URL(part, base).pathname;
  const open = async (missing = false) => {
    const page = await context.newPage();
    const seen = [];
    page.on("request", req => {
      const url = new URL(req.url());
      if (url.origin === origin && (url.pathname === monolith || url.pathname.startsWith(prefix))) seen.push(url.pathname);
    });
    try {
      if (missing) await page.route(url => url.origin === origin && url.pathname === shard,
        request => request.fulfill({ status: 404, body: "Fixture: record shard unavailable" }));
      const renderedRecord = page.getByRole("heading", { name: "For catch-based progress", exact: true });
      const assertPaths = expected => {
        if (JSON.stringify(seen) !== JSON.stringify(expected)) throw Error("Unexpected dossier requests: " + JSON.stringify(seen));
      };
      await page.goto(base + "#" + route, { waitUntil: "domcontentloaded", timeout: 20000 });
      await renderedRecord.waitFor({ timeout: 20000 });
      if (!(await page.getByText(/This changes how you reel, not the requirement to land the fish/).isVisible())) {
        throw Error("Fishing record did not show the expected published guidance");
      }
      assertPaths(missing ? [shard, monolith] : [shard]);
      if (!missing) {
        // Hash changes keep the same document, isolating the app's in-memory cache.
        await page.evaluate(() => { window.location.hash = "/"; });
        await renderedRecord.waitFor({ state: "detached", timeout: 10000 });
        await page.evaluate(path => { window.location.hash = path; }, route);
        await renderedRecord.waitFor({ timeout: 20000 });
        assertPaths([shard]);
      }
    } finally { await page.close(); }
  };
  await open();
  if (mode === "desktop") await open(true);
  return { recordShardColdOnly: true, recordShardWarmReuse: true,
    ...(mode === "desktop" ? { recordShardFallback: true } : {}), recordShardLocalGzipBytes: localGzipBytes };
}
