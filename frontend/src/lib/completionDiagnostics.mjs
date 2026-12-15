export const COMPLETION_DIAGNOSTICS = Object.freeze([
  {
    "id": "meditations",
    "label": "Meditation did not add a session",
    "rule": "For the eight regular outdoor spots, one completed session per character can count separately. Revisiting with the same character is not another session.",
    "check": "Check your Meditations list in GTA VI. If you have only finished that spot as one character, try the other when character switching is available.",
    "url": "https://www.powerpyx.com/gta-6-all-meditation-spot-locations"
  },
  {
    "id": "waink",
    "label": "A scan did not add to WAiNK Locations",
    "rule": "Using the same scanner does not make every scan a WAiNK Location. AHOL Street Art and 1010 Murals have separate lists.",
    "check": "Confirm the new entry under Progress → Collections → WAiNK Locations. If it only appears under Street Art or Murals, it is progress for that list instead.",
    "url": "https://www.powerpyx.com/gta-6-all-waink-scan-locations/"
  },
  {
    "id": "small-bank",
    "label": "A small bank did not count as complete",
    "rule": "PowerPyx reports that the small Bank Job counts only after both listed game objectives are marked: Cash Drawer and Safe.",
    "check": "Highlight the bank’s icon on the in-game map and compare its marked objectives. If one is missing, the game has not recorded the full job.",
    "url": "https://www.powerpyx.com/gta-6-100-completion-checklist-guide/"
  },
  {
    "id": "reading",
    "label": "A magazine or Book Swap did not add to reading progress",
    "rule": "For the 100% goal, 27 magazine, book and comic entries plus seven Book Swaps form one pool of 34. Any 30 distinct entries count; a duplicate copy of the same title is not another entry.",
    "check": "Check Progress → Collections → Exploration. Compare the Magazines, Books & Comics and Book Swaps lists separately; a new swap may move its own list, not the magazine counter. Try one unread title rather than another copy.",
    "url": "https://www.powerpyx.com/gta-6-all-magazines-books-comics-locations/"
  },
  {
    "id": "underwater-visit",
    "label": "The underwater challenge says completed, but 100% is still short",
    "rule": "The Underwater Discoveries challenge takes any 25. The 100% checklist requires all 33 discoveries; treasure sets are a separate target.",
    "check": "Compare the challenge result in Progress → Challenges with Collections → Exploration → Points of Interest → Underwater Discoveries. Dive to a missing named discovery rather than returning treasure for a different counter.",
    "url": "https://www.powerpyx.com/gta-6-all-challenges-guide/"
  },
  {
    "id": "optional-total",
    "label": "I missed a side task or cannot find the 100% checklist",
    "rule": "100% needs 100 optional tasks in total, not every optional mission. Progress during the story counts, but the game only shows the full 100% checklist after the story.",
    "check": "Before the credits, complete a different in-game optional task if one expired. Afterwards, open Progress → Stats → 100% Completion and read Optional Tasks Completed; the ViceOS tick is not the game’s counter.",
    "url": "https://www.powerpyx.com/gta-6-100-completion-checklist-guide/"
  }
].map(Object.freeze));

export const completionDiagnostic = (id) => COMPLETION_DIAGNOSTICS.find((entry) => entry.id === id) ?? null;
