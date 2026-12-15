import { test } from "node:test";
import assert from "node:assert/strict";
import { findTrip, filterSightings, sightings, tripStops } from "../src/lib/explorationPilots.mjs";

test("documented hour does not become an all-day spawn", () => {
  assert.deepEqual(filterSightings({hour:"19",includeUnknown:false}).map((x) => x.id), ["northern-albino-raccoon"]);
  assert.deepEqual(filterSightings({hour:"18",includeUnknown:false}), []);
  assert.deepEqual(filterSightings({hour:"20",includeUnknown:false}), []);
  assert.deepEqual(filterSightings({hour:"24"}), []);
});
test("unknown hours are independently opt-in/out and retain uncertainty", () => {
  assert.equal(filterSightings({hour:"23",includeUnknown:true}).length, 3);
  assert.ok(filterSightings({hour:"23"}).every((x) => x.hour === null && x.when.includes("unreported")));
  assert.deepEqual(filterSightings({species:"gloriana-opossum",includeUnknown:false}), []);
  assert.deepEqual(filterSightings({species:"northern-albino-raccoon",hour:"19"}).map((x) => x.id), ["northern-albino-raccoon"]);
  assert.equal(new Set(sightings.map((x) => x.id)).size, sightings.length);
});
test("asymmetric train and bus routes are not reversed or combined", () => {
  assert.match(findTrip("Draper Island","Port Gellhorn").service,/Capri/);
  assert.match(findTrip("Catalan Boulevard G","Panos Plaza K").service,/1618/);
  assert.equal(findTrip("Port Gellhorn","Draper Island"), null);
  assert.equal(findTrip("Panos Plaza K","Catalan Boulevard G"), null);
  assert.equal(findTrip("Catalan Boulevard G","Port Gellhorn"), null);
  assert.equal(findTrip("Draper Island","Draper Island"), null);
});
test("the ferry works both ways and has exact boarding stops", () => {
  assert.equal(findTrip("Waxman Island","Dalton Island").service,"Dalton Island Ferry");
  assert.equal(findTrip("Dalton Island","Waxman Island").service,"Dalton Island Ferry");
  assert.equal(new Set(tripStops).size,6);
});
