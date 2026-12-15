export const clothingVariants = [
  {
    "id": "eris-manatees",
    "name": "Eris Manatees Merch",
    "variant": "Manatees Jersey & Shorts",
    "search": [
      "pink number 9",
      "neon pink"
    ],
    "character": "Lucia",
    "store": "Eris, Sahara Arena (Downtown)",
    "prompt": "Outfit",
    "price": 325,
    "edition": null,
    "source": "https://www.magicgameworld.com/gta-6-how-to-get-the-eris-manatees-and-narcos-jersey-sets-for-lucia-and-jason/",
    "sourceLabel": "Magic Game World · captured rack and wardrobe walkthrough"
  },
  {
    "id": "eris-narcos",
    "name": "Eris Narcos Merch",
    "variant": "Narcos Jersey & Shorts",
    "search": [
      "black jersey",
      "black vice city narcos"
    ],
    "character": "Jason",
    "store": "Eris, Sahara Arena (Downtown)",
    "prompt": "Outfit",
    "price": 325,
    "edition": null,
    "source": "https://www.magicgameworld.com/gta-6-how-to-get-the-eris-manatees-and-narcos-jersey-sets-for-lucia-and-jason/",
    "sourceLabel": "Magic Game World · captured rack and wardrobe walkthrough"
  },
  {
    "id": "hawaiian-teal",
    "name": "Hawaiian Shirt",
    "variant": "Teal Tropical Leaf Print",
    "search": [],
    "character": "Jason",
    "store": "Nifty Threads Island Wear, Key Lento",
    "prompt": "Hawaiian Shirts",
    "price": 19,
    "was": 22,
    "edition": null,
    "source": "https://allthings.how/gta-6-nifty-threads-thrift-store/",
    "sourceLabel": "All Things How · captured Nifty Threads menu"
  },
  {
    "id": "ski-mask-navy",
    "name": "1 Hole Ski Mask",
    "variant": "Navy Barbed Wire",
    "search": [],
    "character": null,
    "store": "Aline’s Thrift Store, La Perle",
    "prompt": "Masks table, by the changing rooms",
    "price": 115,
    "edition": null,
    "source": "https://allthings.how/gta-6-ski-mask-location/",
    "sourceLabel": "All Things How · captured Aline’s MASKS menu"
  },
  {
    "id": "ski-mask-paisley",
    "name": "1 Hole Ski Mask",
    "variant": "Paisley Pattern",
    "search": [],
    "character": null,
    "store": "Stock 305, Stockyard",
    "prompt": "Masks case, back of shop",
    "price": 205,
    "edition": "Ultimate Edition required",
    "source": "https://allthings.how/gta-6-ski-mask-location/",
    "sourceLabel": "All Things How · captured Stock 305 MASKS case"
  }
];

const tokens = (value) => String(value ?? "").normalize("NFKD").toLowerCase().replace(/\p{M}/gu, "").replace(/[^\p{L}\p{N}]+/gu, " ").trim().split(/\s+/).filter(Boolean);

export function findClothingVariants(query, character = "all") {
  const terms = tokens(query);
  return clothingVariants.filter((row) => {
    if (character !== "all" && row.character !== character) return false;
    const fields = new Set(tokens([row.name, row.variant, ...row.search, row.store, row.prompt, row.edition, row.character].join(" ")));
    return terms.every((term) => fields.has(term));
  });
}
