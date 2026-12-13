import { mapDetailBucket } from "../frontend/src/lib/mapDetails.mjs";

const LICENSE = "https://creativecommons.org/licenses/by/4.0/";
const EXPECTED = [
  ["hidden-package-388", "Lockbox (by the basketball hoop)"],
  ["clothing-001", "Stock 305"],
];

async function assertPin(page, name) {
  await page.getByRole("heading", { name, exact: true })
    .waitFor({ state: "visible", timeout: 15000 });
  const credit = page.getByRole("link", { name: "License", exact: true });
  await credit.waitFor({ state: "visible", timeout: 15000 });
  if (await credit.getAttribute("href") !== LICENSE) throw Error("Pin lost its licence");
}

export async function auditMapDetailShards(context, base, index, mode) {
  const version = index?.detailsVersion;
  if (!version) return {};
  if (!/^[a-f0-9]{64}$/.test(version)) throw Error("Invalid map details manifest revision");
  for (const [id, name] of EXPECTED) {
    if (!index.pins.some(row => row[0] === id && row[4] === name)) {
      throw Error("Missing map details fixture: " + id);
    }
  }
  const monolith = new URL("data/map/details.json", base).pathname;
  const prefix = new URL("data/map/detail-shards/", base).pathname;
  const shard = id => prefix + version + "/" + String(mapDetailBucket(id)).padStart(2, "0") + ".json";
  const direct = (id, dimension = "map") => base + "#/" + dimension + "?pin=" + encodeURIComponent(id);
  const observe = page => {
    const paths = [];
    page.on("request", request => {
      const url = new URL(request.url());
      if (url.origin === new URL(base).origin &&
          (url.pathname === monolith || url.pathname.startsWith(prefix))) paths.push(url.pathname);
    });
    return paths;
  };
  const requirePaths = (actual, expected) => {
    if (JSON.stringify(actual) !== JSON.stringify(expected)) {
      throw Error("Unexpected map details requests: " + JSON.stringify(actual));
    }
  };

  const page = await context.newPage();
  const first = EXPECTED[0], second = EXPECTED[1];
  try {
    const paths = observe(page);
    await page.goto(direct(first[0]), { waitUntil: "domcontentloaded" });
    await assertPin(page, first[1]);
    requirePaths(paths, [shard(first[0])]);
    if (mode === "desktop") {
      // Same pin in the other map view uses the already fetched shard.
      await page.goto(direct(first[0], "3d"), { waitUntil: "domcontentloaded" });
      await assertPin(page, first[1]);
      requirePaths(paths, [shard(first[0])]);
      await page.goto(direct(second[0]), { waitUntil: "domcontentloaded" });
      await assertPin(page, second[1]);
      requirePaths(paths, [shard(first[0]), shard(second[0])]);
    }
  } finally { await page.close(); }

  if (mode !== "desktop") return { mapDetailsShardCold: true };
  const fallback = await context.newPage();
  try {
    const paths = observe(fallback);
    await fallback.route(url => url.pathname === shard(first[0]),
      route => route.fulfill({ status: 404, body: "Fixture: shard unavailable" }));
    await fallback.goto(direct(first[0]), { waitUntil: "domcontentloaded" });
    await assertPin(fallback, first[1]);
    requirePaths(paths, [shard(first[0]), monolith]);
  } finally { await fallback.close(); }
  return { mapDetailsShardCold: true, mapDetailsShardReuse: true, mapDetailsFallback: true };
}
