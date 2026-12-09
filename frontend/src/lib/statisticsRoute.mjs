// This page ships with the frontend, so it remains available even when the
// server or a cached manifest predates its introduction.
export const STATISTICS_ROUTE = {
  path: "/gta6-statistics",
  title: "GTA6 statistics",
  section: "progress",
  template: "game-statistics",
  blurb: "Explore the numbers behind Leonida: characters, vehicles, collectibles, locations, customization and game assets.",
  theme: "green",
  parent: "/progress",
  status: "live",
};

export function withStatisticsRoute(manifest) {
  if (!manifest || !Array.isArray(manifest.routes) || !Array.isArray(manifest.sections)) return manifest;
  const path = STATISTICS_ROUTE.path;
  const existing = manifest.routes.find(r => r.path === path);
  const progress = manifest.sections.find(s => s.id === "progress");
  if (existing?.template === STATISTICS_ROUTE.template && progress?.routes?.includes(path)) return manifest;
  const routes = existing ? manifest.routes.map(r => r.path === path ? {...r, ...STATISTICS_ROUTE} : r) : [...manifest.routes, STATISTICS_ROUTE];
  const sections = manifest.sections.map(s => s.id === "progress" && !s.routes.includes(path)
    ? {...s, routes: [path, ...s.routes]} : s);
  return {...manifest, routes, sections};
}
