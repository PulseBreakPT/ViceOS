import test from "node:test";
import assert from "node:assert/strict";
import { AQUATIC_PIN, LEGACY_LEVIATHAN_PIN, resolveMapPinId, visiblePinGroups } from "../src/lib/mapLayers.mjs";
import { foundKey, migrateAquaticBonesProgress } from "../src/lib/pageIntelligence.mjs";

const north = foundKey("x-easter-egg", AQUATIC_PIN);
const south = foundKey("x-easter-egg", LEGACY_LEVIATHAN_PIN);
const aliases = { [AQUATIC_PIN]: { layer: "underwater", name: "Aquatic Bones" } };

test("old discovery bookmarks resolve only when opened in dive mode", () => {
  for (const [layers, expected] of [
    [new Set(["underwater"]), AQUATIC_PIN],
    [new Set(["underwater", "x-easter-egg"]), LEGACY_LEVIATHAN_PIN],
    [new Set(["x-easter-egg"]), LEGACY_LEVIATHAN_PIN],
    [null, LEGACY_LEVIATHAN_PIN],
  ]) assert.equal(resolveMapPinId(LEGACY_LEVIATHAN_PIN, layers, aliases), expected);
  assert.equal(resolveMapPinId(LEGACY_LEVIATHAN_PIN, new Set(["underwater"]), {}), LEGACY_LEVIATHAN_PIN);
  assert.equal(resolveMapPinId(AQUATIC_PIN, new Set(["underwater"]), aliases), AQUATIC_PIN);
});

test("copies an existing dive mark, preserves southern and unrelated marks, never restores after unmark", () => {
  const prior = { [south]: true, "trophies/example": true };
  const migrated = migrateAquaticBonesProgress(prior);
  assert.equal(prior[north], undefined);
  assert.equal(migrated[north], true);
  assert.equal(migrated[south], true);
  assert.equal(migrated["trophies/example"], true);
  delete migrated[north]; // user's deliberate change
  assert.equal(migrateAquaticBonesProgress(migrated)[north], undefined);
  assert.equal(migrateAquaticBonesProgress({ ...migrateAquaticBonesProgress({}), [south]: true })[north], undefined);
  assert.equal(migrateAquaticBonesProgress(null)[north], undefined);
  assert.equal(migrateAquaticBonesProgress({ [north]: true })[south], undefined);
});

test("only the northern marker contributes to the dive layer", () => {
  const point1 = [AQUATIC_PIN, 0, 278.4375, 603.5];
  const point2 = [LEGACY_LEVIATHAN_PIN, 0, 288.25, 609.6875];
  const map = { kinds: [{ key: "x-easter-egg" }, { key: "underwater" }], pins: [point1, point2], aliases };
  assert.deepEqual(visiblePinGroups(map, [false, true]), [[], [point1]]);
  assert.deepEqual(visiblePinGroups(map, [true, true]), [[point1, point2], []]);
});
