import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";

const read = path => readFileSync(new URL(path, import.meta.url), "utf8");
const dataset = JSON.parse(read("../src/data/game-statistics.json"));

test("statistics snapshot has stable unique groups and valid count formats", () => {
  assert.equal(dataset.date, "2026-12-09");
  assert.match(dataset.status, /not independently reverified/);
  assert.equal(dataset.groups.length, 19);
  assert.equal(new Set(dataset.groups.map(g => g.id)).size, dataset.groups.length);
  assert.equal(dataset.groups.reduce((n, g) => n + g.rows.length, 0), 374);
  for (const group of dataset.groups) {
    assert.equal(new Set(group.rows.map(r => r.label)).size, group.rows.length);
    for (const row of group.rows) {
      assert.ok(row.label);
      assert.match(row.value, /^[~≤]?\d+(?:[–-]\d+|\+|%)?$/);
      assert.ok(["official", "progress", "catalogue", "technical"].includes(row.kind));
    }
  }
});

test("comparison tables keep distinct samples and nulls", () => {
  assert.equal(dataset.comparisons.catalogues.length, 8);
  assert.equal(dataset.comparisons.maps.length, 6);
  assert.ok(dataset.comparisons.catalogues.some(row => row.includes(null)));
});

test("dedicated route is registered, lazy-loaded and navigable", () => {
  assert.match(read("../../backend/sitemap.py"), /r\("\/gta6-statistics", "GTA6 statistics", "progress", "game-statistics"/);
  assert.match(read("../src/App.js"), /"game-statistics": lazy\(\(\) => import\("@\/pages\/GameStatistics"\)\)/);
  assert.match(read("../src/lib/menuGroups.js"), /featured: \["\/gta6-statistics"/);
});
