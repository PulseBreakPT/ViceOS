// Player-facing scope first; inventory breakdowns and internal assets last.
const GROUP_ORDER = [
  "story-characters", "world-geography", "vehicles", "weapons-gear",
  "collectibles-exploration", "completion-weighting", "activities-minigames", "wildlife",
  "properties-transport", "businesses-services", "music-media-phone",
  "appearance-grooming", "clothing-accessories", "atms-criminal-activities", "enterable-buildings",
  "vehicle-customization", "standout-vehicle-collections", "hair-fur-assets", "game-assets-engine",
];

const ROW_FIRST = {
  "story-characters": ["Playable protagonists", "Story chapters", "Main missions", "Named characters catalogued", "100% completion requirements", "PlayStation trophies", "Missions and tasks", "Challenges"],
  "world-geography": ["Main regions", "Counties", "Cities and localities", "Landmarks"],
  vehicles: ["Progress vehicles and variants", "Base vehicle models", "Standout variants", "Vehicle manufacturers"],
  "weapons-gear": ["Total progress weapon entries", "Firearms", "Melee weapons", "Explosives", "Exclusive weapon variants"],
  "collectibles-exploration": ["Collectible cards", "Card collections", "WAiNK entries", "Cocaine flamingos"],
  "activities-minigames": ["Total progress stunts", "Stunt jumps", "Race challenges", "Shooting challenges"],
  wildlife: ["Animal progress entries", "Game animals", "Legendary Snapmatic animals"],
  "music-media-phone": ["Radio stations", "Catalogued radio songs", "Music stations", "Talk stations", "Official album tracks (reported)", "Original score album tracks", "Phone applications"],
  "properties-transport": ["Safehouses", "Personal garages", "Dealerships", "Modification shops", "Vehicle spawn points"],
  "businesses-services": ["Shops and services catalogue", "Progress clothing stores", "Mapped clothing stores"],
  "standout-vehicle-collections": ["Reported collection total"],
};

const HIGHLIGHT_KEYS = [
  ["story-characters", "Playable protagonists"], ["story-characters", "Story chapters"],
  ["story-characters", "Main missions"], ["world-geography", "Main regions"],
  ["vehicles", "Progress vehicles and variants"], ["weapons-gear", "Total progress weapon entries"],
  ["wildlife", "Animal progress entries"], ["collectibles-exploration", "Collectible cards"],
];

const rank = items => new Map(items.map((id, i) => [id, i]));
const groupRank = rank(GROUP_ORDER);
const getRank = (ranks, id) => ranks.get(id) ?? Number.MAX_SAFE_INTEGER;
const isTechnical = row => Number(row.kind === "technical");

export function prioritizeStatistics(groups) {
  return [...groups].sort((a, b) => getRank(groupRank, a.id) - getRank(groupRank, b.id)).map(g => {
    const rowRank = rank(ROW_FIRST[g.id] || []);
    return { ...g, rows: [...g.rows].sort((a, b) =>
      getRank(rowRank, a.label) - getRank(rowRank, b.label) || isTechnical(a) - isTechnical(b)) };
  });
}

export function statisticsHighlights(groups) {
  const byGroup = new Map(groups.map(g => [g.id, g.rows]));
  return HIGHLIGHT_KEYS.flatMap(([id, label]) => {
    const row = byGroup.get(id)?.find(r => r.label === label);
    return row ? [{ ...row, label: row.label === "Main missions" ? "Main missions (reported range)" : row.label }] : [];
  });
}
