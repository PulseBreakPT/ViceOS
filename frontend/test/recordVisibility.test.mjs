import test from "node:test";
import assert from "node:assert/strict";
import { recordForSpoilerPreference, visibleRecordSections } from "../src/lib/recordVisibility.mjs";

const show = { title: "Context", blocks: [{ t: "p", text: "Public note" }] };
const hide = { title: "Ending", spoiler: true, blocks: [{ t: "p", text: "Hidden note" }] };
const credit = { name: "Original source", url: "https://example.com/credits" };
const record = Object.freeze({ sections: Object.freeze([show, hide]), sources: [credit] });

test("default preference removes the flagged section from the content and navigation projection", () => {
  const filtered = recordForSpoilerPreference(record);
  assert.deepEqual(filtered.sections, [show]);
  assert.deepEqual(visibleRecordSections(record), [show]);
  assert.deepEqual(filtered.sources, [credit]);
  assert.deepEqual(record.sections, [show, hide]);
});

test("only an explicit reveal restores flagged sections in order", () => {
  assert.deepEqual(visibleRecordSections(record, "false"), [show]);
  assert.equal(recordForSpoilerPreference(record, true), record);
  assert.deepEqual(visibleRecordSections(record, true), [show, hide]);
});

test("no record and only flagged sections are empty without dropping attribution", () => {
  const onlyHidden = { sections: [hide], sources: [credit] };
  assert.deepEqual(visibleRecordSections(null), []);
  assert.equal(recordForSpoilerPreference(null), null);
  assert.deepEqual(visibleRecordSections(onlyHidden), []);
  assert.deepEqual(recordForSpoilerPreference(onlyHidden).sources, [credit]);
});

test("Ahol Blista pickup details and map link require the spoiler preference", async () => {
  const { readFile } = await import("node:fs/promises");
  const path = new URL("../../backend/content/records/vehicles/ahol-blista.json", import.meta.url);
  const dossier = JSON.parse(await readFile(path, "utf8"));
  const off = recordForSpoilerPreference(dossier, false);
  assert.deepEqual(visibleRecordSections(dossier, false), []);
  assert.doesNotMatch(JSON.stringify(off), /112|Diablo Roofing|standout-vehicle-307|Collection requirement/i);
  const [detail] = visibleRecordSections(dossier, true);
  assert.match(detail.blocks[0].text, /112/);
  assert.match(detail.blocks[1].text, /Diablo Roofing/);
  assert.equal(detail.blocks[2].items[0].map_pin, "standout-vehicle-307");
});
