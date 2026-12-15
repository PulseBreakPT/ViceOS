import { test } from "node:test";
import assert from "node:assert/strict";
import { mapCreditMetadata } from "../src/lib/mapCredits.mjs";

const map = "https://creativecommons.org/licenses/by/4.0/";
const other = "https://example.test/terms";

test("a gameplay source cannot hide map data license or adaptation", () => {
  assert.deepEqual(mapCreditMetadata({
    source: { name: "Open GTA 6 Map" },
    attribution: { licence_url: map, adaptation: "Coordinates adapted for ViceOS." },
    reference_source: { name: "Gameplay reference" },
  }), {
    links: [{ url: map, label: "License" }],
    adaptation: ["Coordinates adapted for ViceOS."],
  });
});

test("independent map and reference licenses are labelled separately", () => {
  assert.deepEqual(mapCreditMetadata({
    source: { licence_url: map, adaptation: "Map detail changed." },
    reference_source: { licence_url: other, adaptation: "Reference detail changed." },
  }), {
    links: [{ url: map, label: "Map data license" }, { url: other, label: "Reference license" }],
    adaptation: ["Map detail changed.", "Reference detail changed."],
  });
});

test("duplicate credits are collapsed and optional credits stay optional", () => {
  assert.deepEqual(mapCreditMetadata({
    source: { licence_url: map, adaptation: "Adapted." },
    reference_source: { licence_url: map, adaptation: "Adapted." },
  }), { links: [{ url: map, label: "License" }], adaptation: ["Adapted."] });
  assert.deepEqual(mapCreditMetadata({ reference_source: { licence_url: other } }), {
    links: [{ url: other, label: "License" }], adaptation: [],
  });
  assert.deepEqual(mapCreditMetadata(), { links: [], adaptation: [] });
});
