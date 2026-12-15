import { readFile } from "node:fs/promises";
import { resolve } from "node:path";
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

const CREDIT_FIXTURE = ["public-transport-006", "Ambrosia Station"];
const ORIGINAL_SOURCE = "https://github.com/fbritoferreira/gta6";
const SECONDARY_SOURCE = "https://leonidanotebook.com/guides/gta-6-train-stations-locations/";
const GARAGE_FIXTURE = ["garage-009", "Store n’ Bolt"];
const GARAGE_PRICE_SOURCE = "https://www.gtafinder.com/gta-6/guides/garages";
const GARAGE_PRICE_LABEL = "$21,000 list price · $16,800 with BuckMe Gold · 1 parking spot";
const MAP_ADAPTATION = "Map data adapted by ViceOS; community identities and legacy layers retained.";

async function assertIndependentCredits(page, name, reference = SECONDARY_SOURCE) {
  const panel = page.getByTestId("map-pin-info");
  await panel.getByRole("heading", { name, exact: true })
    .waitFor({ state: "visible", timeout: 15000 });
  for (const url of [ORIGINAL_SOURCE, reference]) {
    const link = panel.locator(`a[href="${url}"]`);
    await link.waitFor({ state: "visible", timeout: 15000 });
  }
  const license = panel.getByRole("link", { name: "License", exact: true });
  await license.waitFor({ state: "visible", timeout: 15000 });
  if (await license.getAttribute("href") !== LICENSE) throw Error("Pin lost its map data licence");
  await panel.getByText(MAP_ADAPTATION, { exact: true })
    .waitFor({ state: "visible", timeout: 15000 });
}

async function assertGarage(page) {
  await assertIndependentCredits(page, GARAGE_FIXTURE[1], GARAGE_PRICE_SOURCE);
  const description = page.getByTestId("map-pin-description");
  await description.waitFor({ state: "visible", timeout: 15000 });
  if (await description.textContent() !== GARAGE_PRICE_LABEL) throw Error("Garage prices lost their list and Gold labels");
}

export async function auditMapDetailShards(context, base, index, mode, build) {
  const version = index?.detailsVersion;
  if (!version) return {};
  if (!/^[a-f0-9]{64}$/.test(version)) throw Error("Invalid map details manifest revision");
  for (const [id, name] of [...EXPECTED, CREDIT_FIXTURE, GARAGE_FIXTURE]) {
    if (!index.pins.some(row => row[0] === id && row[4] === name)) {
      throw Error("Missing map details fixture: " + id);
    }
  }
  const monolith = new URL("data/map/details.json", base).pathname;
  const prefix = new URL("data/map/detail-shards/", base).pathname;
  const shardName = id => String(mapDetailBucket(id)).padStart(2, "0") + ".json";
  const shard = id => prefix + version + "/" + shardName(id);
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

  const creditsPage = await context.newPage();
  try {
    const paths = observe(creditsPage);
    await creditsPage.goto(direct(CREDIT_FIXTURE[0]), { waitUntil: "domcontentloaded" });
    await assertIndependentCredits(creditsPage, CREDIT_FIXTURE[1]);
    requirePaths(paths, [shard(CREDIT_FIXTURE[0])]);
  } finally { await creditsPage.close(); }

  const garagePage = await context.newPage();
  try {
    const paths = observe(garagePage);
    await garagePage.goto(direct(GARAGE_FIXTURE[0]), { waitUntil: "domcontentloaded" });
    await assertGarage(garagePage);
    requirePaths(paths, [shard(GARAGE_FIXTURE[0])]);
  } finally { await garagePage.close(); }

  if (mode !== "desktop") return { mapDetailsShardCold: true, mapCreditsIndependent: true, mapGaragePriceContext: true };
  const fallback = await context.newPage();
  try {
    const paths = observe(fallback);
    await fallback.route(url => url.pathname === shard(first[0]),
      route => route.fulfill({ status: 404, body: "Fixture: shard unavailable" }));
    await fallback.goto(direct(first[0]), { waitUntil: "domcontentloaded" });
    await assertPin(fallback, first[1]);
    requirePaths(paths, [shard(first[0]), monolith]);
  } finally { await fallback.close(); }
  const incomplete = await context.newPage();
  try {
    const paths = observe(incomplete);
    let omitted = false;
    await incomplete.route(url => url.origin === new URL(base).origin && url.pathname === shard(GARAGE_FIXTURE[0]), async route => {
      // route.fetch() bypasses the context's local-build route and can hit live Pages.
      // Read the same built, versioned shard that the healthy browser request just used.
      const file = resolve(build, "data/map/detail-shards", version, shardName(GARAGE_FIXTURE[0]));
      const payload = JSON.parse(await readFile(file, "utf8"));
      const id = GARAGE_FIXTURE[0];
      if (!payload || !Object.hasOwn(payload, id) || payload[id]?.id !== id) {
        throw Error("Incomplete-shard fixture did not contain its garage");
      }
      delete payload[id];
      omitted = true;
      await route.fulfill({ status: 200, json: payload });
    });
    await incomplete.goto(direct(GARAGE_FIXTURE[0]), { waitUntil: "domcontentloaded" });
    await assertGarage(incomplete);
    if (!omitted) throw Error("Incomplete-shard fixture was not exercised");
    requirePaths(paths, [shard(GARAGE_FIXTURE[0]), monolith]);
  } finally { await incomplete.close(); }
  return { mapDetailsShardCold: true, mapDetailsShardReuse: true, mapDetailsFallback: true,
    mapDetailsMissingRecordFallback: true, mapCreditsIndependent: true, mapGaragePriceContext: true };
}
