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
  }
].map(Object.freeze));

export const completionDiagnostic = (id) => COMPLETION_DIAGNOSTICS.find((entry) => entry.id === id) ?? null;
