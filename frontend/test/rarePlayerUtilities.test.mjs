import { test } from "node:test";
import assert from "node:assert/strict";
import { findClothingVariants } from "../src/lib/clothingVariantLookup.mjs";
import { completionDiagnostic } from "../src/lib/completionDiagnostics.mjs";
import { storyDecisionsForChapter } from "../src/lib/storyDecisionWindows.mjs";
import { mapPinAddress, searchMapPins } from "../src/lib/mapAddressSearch.mjs";
import { changedPinHref, changedPinWasFound, filterMapPinChanges, mapPinChanges } from "../src/lib/mapPinChangeHistory.mjs";
import { progressPinKind } from "../src/lib/mapLayers.mjs";

test("street search preserves homonyms, aliases, and unknown addresses", () => {
  const pins = [
    ["place-L172", 0, 0, 0, "Jack of Hearts"], ["place-L25", 0, 0, 0, "Dominion Hotel"],
    ["place-L32", 0, 0, 0, "Hotel Dixon"], ["place-L36", 0, 0, 0, "Ocean View Hotel"],
    ["place-L304", 0, 0, 0, "Starlet Motel"], ["another", 0, 0, 0, "Another venue"],
  ];
  const ids = (q) => searchMapPins(q, pins, { another: {name:"Exact Alias"} }).map((row) => row[0]);
  assert.deepEqual(ids("shóre drive"), ["place-L25", "place-L32", "place-L36"]);
  assert.deepEqual(ids("shore dr dixon"), ["place-L32"]);
  assert.deepEqual(ids("180 shore dr"), []);
  assert.deepEqual(ids("miramar drive"), ["place-L172"]);
  assert.deepEqual(ids("exact alias"), ["another"]);
  assert.deepEqual(ids("Rte 628"), ["place-L304"]);
  assert.equal(mapPinAddress("unknown"), null);
});
test("story helper does not expose case names before spoilers are enabled", () => {
  for (const chapter of [1,2,3,4,5]) assert.deepEqual(storyDecisionsForChapter(chapter,false), []);
  assert.equal(storyDecisionsForChapter(1,true).length, 2);
  assert.equal(storyDecisionsForChapter(3,true).length, 1);
  assert.deepEqual(storyDecisionsForChapter(3,"true"), []);
  assert.deepEqual(storyDecisionsForChapter(5,true), []);
});
test("an ambiguous wardrobe name remains two variants, and unknown character is not autoassigned", () => {
  assert.deepEqual(findClothingVariants("1 Hole Ski Mask").map((row) => row.id), ["ski-mask-navy","ski-mask-paisley"]);
  assert.equal(findClothingVariants("1 Hole Ski Mask","Jason").length, 0);
  assert.equal(findClothingVariants("Paisley Pattern")[0].edition, "Ultimate Edition required");
  assert.equal(findClothingVariants("Nifty Teal")[0].was, 22);
  assert.equal(findClothingVariants("manatees","Lucia").length, 1);
});
test("counter diagnostic neither guesses an unsupported case nor conflates counters", () => {
  assert.equal(completionDiagnostic("unknown"), null);
  assert.match(completionDiagnostic("meditations").rule, /per character/);
  assert.match(completionDiagnostic("waink").rule, /separate lists/);
  assert.match(completionDiagnostic("small-bank").rule, /Cash Drawer and Safe/);
});

test("map history keeps stable IDs and reads rather than mutating old progress", () => {
  assert.equal(mapPinChanges.length, 14);
  assert.equal(new Set(mapPinChanges.map((pin) => pin.id)).size, 14);
  const oldKey = "pin:" + progressPinKind("x-clothing-pickups", "clothing-071") + ":clothing-071";
  const progress = Object.freeze({ [oldKey]: true });
  assert.equal(changedPinWasFound("clothing-071", progress), true);
  assert.equal(changedPinWasFound("clothing-072", progress), false);
  assert.deepEqual(filterMapPinChanges("scuba gear", true, progress).map((pin) => pin.id), ["clothing-071"]);
  assert.deepEqual(filterMapPinChanges("clothing-pickups-9071").map((pin) => pin.id), ["clothing-071"]);
  assert.match(changedPinHref("clothing-071"), /pin=clothing-071$/);
  assert.equal(changedPinHref("unknown"), null);
});
