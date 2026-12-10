// These are lookup pages: the title, objective and progress matter more than art.
const READABLE_CATALOGUES = new Set([
  "challenges", "guides", "activities", "collectibles", "trophies", "cheats",
]);
export const usesTextList = category => READABLE_CATALOGUES.has(category);
export const usesTextHub = path => path === "/tools";
