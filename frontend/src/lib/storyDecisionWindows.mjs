const SOURCES = {
  rum: ["PowerPyx · Shirley’s first errand", "https://www.powerpyx.com/gta-6-get-shirleys-rum-walkthrough/"],
  scooter: ["GTA Base · Shirley’s follow-up and cutoff", "https://www.gtabase.com/gta-6/strangers/steal-the-scooter"],
  bottles: ["VGC · Day Release walkthrough", "https://www.videogameschronicle.com/guide/gta-6-day-release-mission-walkthrough/"],
  day: ["PowerPyx · Day Release objectives", "https://www.powerpyx.com/gta-6-day-release-meet-mattia-kat-walkthrough/"],
  antiques: ["PowerPyx · Optional return call and cutoff", "https://www.powerpyx.com/gta-6-dubious-provenance-visit-the-antique-store-walkthrough/"],
  appraisal: ["PC Gamer · The appraisal choice", "https://www.pcgamer.com/games/grand-theft-auto/gta-6-give-statue-to-benedict-halifax-or-not/"],
};
const CASES = [
  {
    id: "c1-optional-errands", chapter: 1, type: "Missable side jobs",
    title: "Finish Shirley’s two errands",
    next: "Complete Get Shirley’s Rum as Jason, then watch for Shirley’s second request, Steal the Scooter.",
    cutoff: "Finish both before starting Tourist Trap (Take Up Mattia’s Offer).",
    consequence: "The two optional errands become unavailable. This is a side-job cutoff, not an ending recommendation.",
    sources: [SOURCES.rum, SOURCES.scooter],
  },
  {
    id: "c1-dialogue-variation", chapter: 1, type: "Dialogue only",
    title: "The bottle challenge in Day Release",
    next: "Play the bottle challenge as you prefer; there is no need to redo it just for story progress.",
    cutoff: "The result is decided during the activity.",
    consequence: "The walkthroughs report a different line in the following scene, not a progression requirement. Other choices in the same mission can affect different things.",
    sources: [SOURCES.bottles, SOURCES.day],
  },
  {
    id: "c3-follow-up-window", chapter: 3, type: "Optional follow-up",
    title: "Keep the Dubious Provenance follow-up open",
    next: "If you declined the first offer, use the optional Call Halifax about the Statue objective if you want to continue this strand.",
    cutoff: "PowerPyx reports that the callback expires when Chapter 3 ends. Don’t wait for a later chapter.",
    consequence: "Refusing first does not itself close the strand; leaving the callback unanswered through the cutoff is what PowerPyx reports will block the two follow-up parts. PC Gamer also found that declining leaves a route to continue, but does not confirm the exact deadline.",
    sources: [SOURCES.antiques, SOURCES.appraisal],
  },
];

export function storyDecisionsForChapter(chapter, spoilers) {
  if (spoilers !== true || !Number.isInteger(chapter) || chapter < 1 || chapter > 5) return [];
  return CASES.filter((entry) => entry.chapter === chapter);
}
