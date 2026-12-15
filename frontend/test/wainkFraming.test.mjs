import test from "node:test";
import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import { findWainkFrame, wainkFrames } from "../src/lib/wainkFrames.mjs";

test("the framing tool only links to existing WAiNK Field Routes pins", async () => {
  const guide = JSON.parse(await readFile(new URL("../../backend/content/pages/guides-waink-field-routes.json", import.meta.url), "utf8"));
  const keys = new Set(guide.sections.flatMap((s) => s.links).map(([, href]) => href));
  const marks = new Set(wainkFrames.map((frame) => frame.pin));
  assert.equal(guide.path, "/guides/waink-field-routes");
  assert.equal(marks.size, 3);
  assert.equal(wainkFrames.length, 3);
  for (const frame of wainkFrames) {
    assert.ok(keys.has(`/map?pin=${frame.pin}`), frame.name);
    assert.ok(frame.approach && frame.aim && frame.alt);
    assert.equal(new URL(frame.source).protocol, "https:");
  }
});

test("landmarks and sculptures are never confused, including unknown lookup", () => {
  assert.equal(findWainkFrame("old-goliath").list, "Landmarks");
  assert.equal(findWainkFrame("vice-city-sign").list, "Landmarks");
  assert.equal(findWainkFrame("vice-museum").list, "Sculptures");
  assert.equal(findWainkFrame("constructor"), null);
  assert.equal(findWainkFrame(""), null);
});
