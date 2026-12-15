const fieldSource = "https://www.powerpyx.com/gta-6-all-brets-target-decks-locations-brets-hunts";
export const fieldFinder = "https://gtaafterdark.com/wildlife/";
export const tripPlanner = "https://gta6transit.com/plan/";
export const sightings = [
  { id: "northern-albino-raccoon", name: "Northern Albino Raccoon", deck: "White Fur and Feathers", hour: 19, when: "After nightfall, around 19:30 in one playthrough", source: fieldSource },
  { id: "canada-goose", name: "Canada Goose", deck: "White Fur and Feathers", hour: null, when: "Seen at night; exact hour unreported", source: fieldSource },
  { id: "white-river-otter", name: "White River Otter", deck: "White Fur and Feathers", hour: null, when: "Seen at night; exact hour unreported", source: fieldSource },
  { id: "gloriana-opossum", name: "Gloriana Opossum", deck: "Boar Meat and Bear Meat", hour: null, when: "Seen at night; exact hour unreported", source: fieldSource },
];

export function filterSightings({ species = "", hour = "", includeUnknown = true } = {}) {
  const hourChosen = hour !== "";
  if (hourChosen && !/^(?:[01][0-9]|2[0-3])$/.test(hour)) return [];
  return sightings.filter((s) => (!species || s.id === species)
    && (s.hour === null ? includeUnknown : !hourChosen || s.hour === Number(hour)));
}

const ferrySource = "https://gta6transit.com/routes/ferry/";
export const confirmedTrips = [
  { from: "Draper Island", to: "Port Gellhorn", service: "Amloco Railway towards Capri", note: "The reverse direction bypasses the Port Gellhorn platform.", source: "https://gta6transit.com/routes/aml/" },
  { from: "Catalan Boulevard G", to: "Panos Plaza K", service: "1618 via Koko Boulevard", note: "This loop lists Catalan Boulevard H after G. The other 1618 loop lists I after G.", source: "https://gta6transit.com/routes/1618/" },
  { from: "Waxman Island", to: "Dalton Island", service: "Dalton Island Ferry", note: "Board at the Waxman terminal. Check the prompt at the dock.", source: ferrySource },
  { from: "Dalton Island", to: "Waxman Island", service: "Dalton Island Ferry", note: "Use the return crossing from Dalton Island.", source: ferrySource },
];
export const tripStops = [...new Set(confirmedTrips.flatMap(({ from, to }) => [from, to]))].sort();
export const findTrip = (from, to) => confirmedTrips.find((trip) => trip.from === from && trip.to === to) || null;
