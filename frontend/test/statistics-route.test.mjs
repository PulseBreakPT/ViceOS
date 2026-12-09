import test from "node:test";
import assert from "node:assert/strict";
import { STATISTICS_ROUTE, withStatisticsRoute } from "../src/lib/statisticsRoute.mjs";

test("older cached manifest gains the statistics route without removing any pages", () => {
  const prior = { routes: [{path:"/progress",template:"dashboard"},{path:"/account/stats",template:"stats"}], sections: [{id:"progress",routes:["/progress"]},{id:"account",routes:["/account/stats"]}] };
  const result = withStatisticsRoute(prior);
  assert.deepEqual(result.routes.slice(0,2),prior.routes);
  assert.equal(result.routes[2],STATISTICS_ROUTE);
  assert.deepEqual(result.sections[0].routes,["/gta6-statistics","/progress"]);
  assert.equal(result.sections[1],prior.sections[1]);
  assert.equal(prior.routes.length,2);
  assert.equal(withStatisticsRoute(result),result);
});
test("fresh manifest keeps its own route and metadata", () => {
  const route = {...STATISTICS_ROUTE,blurb:"Updated copy"};
  const manifest = {routes:[route],sections:[{id:"progress",routes:[route.path]}]};
  assert.equal(withStatisticsRoute(manifest),manifest);
});
test("repair an old route template without losing other routes", () => {
  const old = {...STATISTICS_ROUTE,template:"article"};
  const manifest = {routes:[old],sections:[{id:"progress",routes:[]}]};
  const fixed = withStatisticsRoute(manifest);
  assert.equal(fixed.routes.length,1);
  assert.equal(fixed.routes[0].template,"game-statistics");
  assert.deepEqual(fixed.sections[0].routes,[old.path]);
});
