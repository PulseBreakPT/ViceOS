import test from "node:test";
import assert from "node:assert/strict";
import { usesTextHub, usesTextList } from "../src/lib/cataloguePresentation.mjs";

test("text lists are restricted to the lookup catalogues", () => {
  for (const category of ["challenges", "guides", "activities", "trophies", "collectibles", "cheats"]) {
    assert.equal(usesTextList(category), true, category);
  }
  for (const category of ["vehicles", "weapons", "characters", "animals", "outfits", "radio", "news", "missions", "secrets", "shops", "landmarks"]) {
    assert.equal(usesTextList(category), false, category);
  }
  assert.equal(usesTextHub("/tools"), true);
  assert.equal(usesTextHub("/tools/compare"), false);
  assert.equal(usesTextHub("/explore"), false);
});
