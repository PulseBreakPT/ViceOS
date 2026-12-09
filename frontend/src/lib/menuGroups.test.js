import { groupCount, menuCount, menuEntries, menuGroupFor, MENU_GROUPS } from "./menuGroups";

test("the six groups retain every original destination exactly once", () => {
  const sectionById = Object.fromEntries(MENU_GROUPS.flatMap(g => g.sections).map(id => [id, {
    id, routes: [`/example/${id}`],
  }]));
  sectionById.story.routes.push("/music", "/music/songs", "/music/artists", "/more/radio");
  sectionById.map.routes.push("/map");
  const paths = Object.values(sectionById).flatMap(s => s.routes);
  const byPath = Object.fromEntries(paths.map(path => [path, { path }]));
  const result = MENU_GROUPS.flatMap(g => {
    const { featured, remaining } = menuEntries(g, { byPath, sectionById });
    return [...featured, ...remaining.flatMap(s => s.routes)].map(r => r.path);
  });
  expect(result).toHaveLength(paths.length);
  expect(new Set(result)).toEqual(new Set(paths));
  expect(menuGroupFor({ path: "/music/songs", section: "story" })).toBe("news");
});

test("badges report real counts and distinguish markers from records", () => {
  expect(menuCount({ template: "map" }, { pins: 31 })).toEqual([31, "pins"]);
  expect(menuCount({ template: "catalog", count: 0 })).toEqual([0, "entries"]);
  expect(menuCount({ template: "tool" })).toBeNull();
  const g = MENU_GROUPS.find(x => x.id === "guides");
  expect(groupCount(g, { featured: [], remaining: [] }, { counts: { cheats: 61, missions: 198 } })).toEqual([259, "entries"]);
});
