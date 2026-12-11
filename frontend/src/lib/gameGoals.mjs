// Native checklist input model; does not calculate the game's percentage.
export const GAME_GOALS = [
  {
    "id": "story",
    "label": "Campaign progress",
    "group": "story",
    "target": 100,
    "unit": "percent",
    "spoiler": false
  },
  {
    "id": "optional",
    "label": "Optional tasks completed",
    "group": "story",
    "target": 100,
    "unit": "count",
    "spoiler": false
  },
  {
    "id": "gang-operations",
    "label": "Gang operations cleared",
    "group": "story",
    "target": 39,
    "unit": "count",
    "spoiler": false
  },
  {
    "id": "bank-jobs",
    "label": "Bank jobs completed",
    "group": "story",
    "target": 22,
    "unit": "count",
    "spoiler": false
  },
  {
    "id": "payday-jobs",
    "label": "Payday loan jobs completed",
    "group": "story",
    "target": 7,
    "unit": "count",
    "spoiler": false
  },
  {
    "id": "smash-grabs",
    "label": "Smash-and-grab jobs completed",
    "group": "story",
    "target": 34,
    "unit": "count",
    "spoiler": false
  },
  {
    "id": "stickups",
    "label": "Stick-ups completed",
    "group": "story",
    "target": 50,
    "unit": "count",
    "spoiler": false
  },
  {
    "id": "fenced-narcotics",
    "label": "Proceeds from fenced narcotics",
    "group": "story",
    "target": 100000,
    "unit": "usd",
    "spoiler": false
  },
  {
    "id": "fenced-jewelry",
    "label": "Proceeds from fenced jewelry",
    "group": "story",
    "target": 100000,
    "unit": "usd",
    "spoiler": false
  },
  {
    "id": "fenced-marked-bills",
    "label": "Marked bills fenced",
    "group": "story",
    "target": 250000,
    "unit": "usd",
    "spoiler": false
  },
  {
    "id": "vaults",
    "label": "Vaults hit",
    "group": "story",
    "target": 8,
    "unit": "count",
    "spoiler": false
  },
  {
    "id": "fenced-vehicles",
    "label": "Proceeds from fenced vehicles",
    "group": "story",
    "target": 200000,
    "unit": "usd",
    "spoiler": false
  },
  {
    "id": "kenton-sets",
    "label": "Kenton's treasure sets completed",
    "group": "exploration",
    "target": 5,
    "unit": "count",
    "spoiler": true
  },
  {
    "id": "cards",
    "label": "Complete collectible card sets",
    "group": "exploration",
    "target": 15,
    "unit": "count",
    "spoiler": false
  },
  {
    "id": "waink",
    "label": "WAiNK locations scanned",
    "group": "exploration",
    "target": 100,
    "unit": "count",
    "spoiler": false
  },
  {
    "id": "underwater",
    "label": "Underwater discoveries",
    "group": "exploration",
    "target": 33,
    "unit": "count",
    "spoiler": false
  },
  {
    "id": "reading",
    "label": "Magazines, books and comics found",
    "group": "exploration",
    "target": 30,
    "unit": "count",
    "spoiler": false
  },
  {
    "id": "meditation",
    "label": "Meditation spots completed",
    "group": "exploration",
    "target": 15,
    "unit": "count",
    "spoiler": false
  },
  {
    "id": "flamingos",
    "label": "Flamingos destroyed",
    "group": "exploration",
    "target": 100,
    "unit": "count",
    "spoiler": false
  },
  {
    "id": "playlists",
    "label": "Unique music playlists completed",
    "group": "exploration",
    "target": 2,
    "unit": "count",
    "spoiler": false
  },
  {
    "id": "styles",
    "label": "Styles discovered",
    "group": "exploration",
    "target": 70,
    "unit": "count",
    "spoiler": false
  },
  {
    "id": "races",
    "label": "Unique races won",
    "group": "exploration",
    "target": 30,
    "unit": "count",
    "spoiler": false
  },
  {
    "id": "race-gold",
    "label": "Gold medals in Race Challenges",
    "group": "exploration",
    "target": 10,
    "unit": "count",
    "spoiler": false
  },
  {
    "id": "shooting-gold",
    "label": "Gold medals at shooting ranges",
    "group": "exploration",
    "target": 42,
    "unit": "count",
    "spoiler": false
  },
  {
    "id": "arcade",
    "label": "Different video games played",
    "group": "exploration",
    "target": 4,
    "unit": "count",
    "spoiler": false
  },
  {
    "id": "pool",
    "label": "Pool opponents defeated",
    "group": "exploration",
    "target": 5,
    "unit": "count",
    "spoiler": false
  },
  {
    "id": "mini-golf",
    "label": "Different mini-golf locations played",
    "group": "exploration",
    "target": 2,
    "unit": "count",
    "spoiler": false
  },
  {
    "id": "hoops",
    "label": "Basketball hoops",
    "group": "exploration",
    "target": 90,
    "unit": "count",
    "spoiler": false
  },
  {
    "id": "drone-trials",
    "label": "Drone time trials completed",
    "group": "exploration",
    "target": 42,
    "unit": "count",
    "spoiler": false
  },
  {
    "id": "stunts",
    "label": "Stunts completed",
    "group": "exploration",
    "target": 300,
    "unit": "count",
    "spoiler": false
  },
  {
    "id": "challenges",
    "label": "Challenges completed",
    "group": "exploration",
    "target": 70,
    "unit": "count",
    "spoiler": false
  },
  {
    "id": "bret-decks",
    "label": "Bret's target decks completed",
    "group": "exploration",
    "target": 15,
    "unit": "count",
    "spoiler": true
  },
  {
    "id": "base-vehicles",
    "label": "Base-model vehicles scanned",
    "group": "discovery",
    "target": 200,
    "unit": "count",
    "spoiler": false
  },
  {
    "id": "standard-weapons",
    "label": "Standard-issue weapons found",
    "group": "discovery",
    "target": 50,
    "unit": "count",
    "spoiler": false
  },
  {
    "id": "animals",
    "label": "Animals studied",
    "group": "discovery",
    "target": 100,
    "unit": "count",
    "spoiler": false
  }
];
export function validObjectiveValue(value, unit) {
  if (typeof value !== "number" || !Number.isFinite(value) || value < 0) return false;
  if (unit === "percent") return value <= 100;
  return (unit === "count" || unit === "usd") && Number.isSafeInteger(value);
}
export function normalizeGameGoals(raw, schema) {
  if (!raw || typeof raw !== "object" || Array.isArray(raw)) return {};
  return Object.fromEntries(schema
    .filter(x => Object.hasOwn(raw, x.id) && validObjectiveValue(raw[x.id], x.unit))
    .map(x => [x.id, raw[x.id]]));
}
export function objectiveRows(schema, userInput) {
  const values = normalizeGameGoals(userInput, schema);
  return schema.map(x => {
    const value = values[x.id] ?? null;
    return { ...x, value, met: value !== null && value >= x.target };
  });
}
export function reviewProposedChanges(schema, oldInput, proposedInput) {
  const previous = normalizeGameGoals(oldInput, schema);
  const proposed = normalizeGameGoals(proposedInput, schema);
  return schema.flatMap(x => Object.hasOwn(proposed, x.id) && previous[x.id] !== proposed[x.id]
    ? [{ id: x.id, previous: previous[x.id] ?? null, proposed: proposed[x.id] }]
    : []);
}
