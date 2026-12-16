import test from "node:test";
import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import { clothingVariants, findClothingVariants } from "../src/lib/clothingVariantLookup.mjs";

test("the documented examples keep exact branches, characters and observed amounts", () => {
  assert.equal(new Set(clothingVariants.map((row) => row.id)).size, clothingVariants.length);
  const variants = findClothingVariants("nola finery");
  assert.ok(variants.some((row) => row.id === "nola-finery-gator"));
  assert.ok(variants.some((row) => row.id === "nola-finery-snakeskin"));
  assert.equal(findClothingVariants("nola finery", "Jason").find((row) => row.id === "nola-finery-gator").price, 2229);
  assert.equal(findClothingVariants("nola finery", "Lucia").find((row) => row.id === "nola-finery-snakeskin").price, 4249);
  const jeans = findClothingVariants("slinger straight raw indigo", "Jason").find((row) => row.id === "slinger-straight-raw-indigo");
  assert.ok(jeans.store.includes("ground floor") && jeans.prompt.startsWith("Straight Jeans rack"));
  assert.equal(findClothingVariants("how do i look", "Lucia").filter((row) => row.id.startsWith("bargain-")).reduce((total, row) => total + row.price, 0), 29);
  assert.equal(findClothingVariants("blue abstract scales", "Jason").find((row) => row.id === "chucks-reel-gaiter-blue-scales").price, 35);
  assert.equal(findClothingVariants("paisley").find((row) => row.id === "ski-mask-paisley").edition, "Ultimate Edition required");
});

test("clothing stores links out to the existing native finder", async () => {
  const page = JSON.parse(await readFile(new URL("../../backend/content/pages/style-stores.json", import.meta.url), "utf8"));
  assert.equal(page.path, "/style/stores");
  assert.ok(page.sections.some((section) => section.links.some(([label, target]) => label.includes("exact clothing variant") && target === "/style/clothes")));
});
