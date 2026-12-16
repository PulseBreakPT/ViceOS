const SOURCES = {
  rum: ["PowerPyx · Shirley’s first errand", "https://www.powerpyx.com/gta-6-get-shirleys-rum-walkthrough/"],
  scooter: ["GTA Base · Shirley’s follow-up and cutoff", "https://www.gtabase.com/gta-6/strangers/steal-the-scooter"],
  bottles: ["VGC · Day Release walkthrough", "https://www.videogameschronicle.com/guide/gta-6-day-release-mission-walkthrough/"],
  day: ["PowerPyx · Day Release objectives", "https://www.powerpyx.com/gta-6-day-release-meet-mattia-kat-walkthrough/"],
  antiques: ["PowerPyx · Optional return call and cutoff", "https://www.powerpyx.com/gta-6-dubious-provenance-visit-the-antique-store-walkthrough/"],
  appraisal: ["PC Gamer · The appraisal choice", "https://www.pcgamer.com/games/grand-theft-auto/gta-6-give-statue-to-benedict-halifax-or-not/"],
  motel: ["GTA Base · Starlet Motel collectibles", "https://www.gtabase.com/gta-6/articles/everything-to-do-before-the-final-mission-of-chapter-2-in-gta-6"],
  checkout: ["PowerPyx · Starting Checking Out", "https://www.powerpyx.com/gta-6-checking-out-move-to-vice-city-walkthrough/"],
  reading: ["PowerPyx · 100% reading target", "https://www.powerpyx.com/gta-6-100-completion-checklist-guide/"],
  driver: ["GTA Base · Bad Driver! cutoff", "https://www.gtabase.com/gta-6/missions/bad-driver"],
  felipe: ["PowerPyx · Bad Driver! walkthrough", "https://www.powerpyx.com/gta-6-bad-driver-find-felipe-walkthrough/"],
  sunset: ["PowerPyx · Sunset and the temporary free-roam break", "https://www.powerpyx.com/gta-6-sunset-stop-by-the-front-desk-walkthrough/"],
  reception: ["GTA Base · The Y Hotel front desk trigger", "https://www.gtabase.com/gta-6/articles/things-to-do-before-the-last-mission-of-chapter-4-in-gta-6"],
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
    id: "c2-motel-reading", chapter: 2, type: "Missable access",
    title: "Read the Starlet Motel magazines before checking out",
    next: "Look at the reception desk and on the cafeteria counter for the two documented magazine copies. Read them rather than counting their map pins.",
    cutoff: "Do this before starting Checking Out.",
    consequence: "You lose access to these motel copies. The 100% reading goal is any 30 of 34 distinct entries, including Book Swaps, so the two motel copies are not individually mandatory.",
    sources: [SOURCES.motel, SOURCES.checkout, SOURCES.reading],
  },
  {
    id: "c3-follow-up-window", chapter: 3, type: "Optional follow-up",
    title: "Keep the Dubious Provenance follow-up open",
    next: "If you declined the first offer, use the optional Call Halifax about the Statue objective if you want to continue this strand.",
    cutoff: "PowerPyx reports that the callback expires when Chapter 3 ends. Don’t wait for a later chapter.",
    consequence: "Refusing first does not itself close the strand; leaving the callback unanswered through the cutoff is what PowerPyx reports will block the two follow-up parts. PC Gamer also found that declining leaves a route to continue, but does not confirm the exact deadline.",
    sources: [SOURCES.antiques, SOURCES.appraisal],
  },
  {
    id: "c4-felipe-window", chapter: 4, type: "Missable side job",
    title: "Check for Bad Driver! before Power Play",
    next: "If Bad Driver! (Find Felipe) is available after Party Hard and you want to see it, finish that optional job first.",
    cutoff: "Finish it before starting Power Play. Don’t leave this one for the end of Chapter 4.",
    consequence: "The optional job becomes unavailable. The 100% checklist asks for a total of 100 optional tasks, not this particular scene.",
    sources: [SOURCES.driver, SOURCES.felipe, SOURCES.reading],
  },
  {
    id: "c4-front-desk-transition", chapter: 4, type: "Temporary free-roam pause",
    title: "Finish current errands before the Y Hotel front-desk message",
    next: "If you want to explore now, keep a separate manual save and finish or postpone your current errands before interacting with the message at reception.",
    cutoff: "Collecting the front-desk message starts Sunset (Stop by the Front Desk).",
    consequence: "A story sequence delays your return to free roam. This is not evidence that every unfinished activity becomes permanently unavailable.",
    sources: [SOURCES.sunset, SOURCES.reception],
  },
];

export function storyDecisionsForChapter(chapter, spoilers) {
  if (spoilers !== true || !Number.isInteger(chapter) || chapter < 1 || chapter > 5) return [];
  return CASES.filter((entry) => entry.chapter === chapter);
}
