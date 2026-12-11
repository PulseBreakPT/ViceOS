import test from "node:test";
import assert from "node:assert/strict";
import { GAME_GOALS, objectiveRows, reviewProposedChanges, normalizeGameGoals } from "../src/lib/gameGoals.mjs";
test("35 distinct gameplay objectives with correct units and isolated counts", () => {
  assert.equal(GAME_GOALS.length, 35);
  assert.equal(new Set(GAME_GOALS.map(x => x.id)).size, 35);
  assert.deepEqual(["story", "exploration", "discovery"].map(g => GAME_GOALS.filter(x => x.group === g).length), [12,20,3]);
  assert.equal(GAME_GOALS.filter(x => x.spoiler).length,2);
  assert.equal(GAME_GOALS.filter(x => x.unit === "usd").length,4);
  const goals = new Map(GAME_GOALS.map(x => [x.id,x]));
  for (const [id,target] of [["race-gold",10],["shooting-gold",42],["animals",100],["fenced-narcotics",100000],["fenced-vehicles",200000]]) assert.equal(goals.get(id).target,target);
});
test("manual progress never derives a game percentage from map ticks or story completion", () => {
  const values = { story:100, animals:132, cards:0, "pins/123":true, "fenced-jewelry":"100000" };
  assert.deepEqual(normalizeGameGoals(values,GAME_GOALS), {story:100,animals:132,cards:0});
  const rows = new Map(objectiveRows(GAME_GOALS,values).map(x => [x.id,x]));
  assert.equal(rows.get("story").met,true);
  assert.equal(rows.get("animals").value,132);
  assert.equal(rows.get("cards").value,0);
  assert.equal(rows.get("optional").value,null);
});
test("future import preview only shows changed valid values and never mutates prior data", () => {
  const prior={animals:100,story:60.5};
  assert.deepEqual(reviewProposedChanges(GAME_GOALS,prior,{animals:61,story:100.1,cards:0}),[
    {id:"cards",previous:null,proposed:0},{id:"animals",previous:100,proposed:61},
  ]);
  assert.deepEqual(prior,{animals:100,story:60.5});
});
