import { PublisherSources } from "@/components/PublisherSources";
import { lazy } from "react";
import "@/App.css";
import "@/editorial.css";
import { BrowserRouter, HashRouter, Navigate, Route, Routes, useLocation } from "react-router-dom";
import { AudioProvider } from "@/lib/audio";
import { catalogPath, resolve, useManifestState } from "@/lib/routes";
import { Layout } from "@/components/layout/Layout";
import { SectionStrip } from "@/components/Page";
import Home from "@/pages/Home";

const pick = (load, name) => lazy(() => load().then((mod) => ({ default: mod[name] })));
const sheet = () => import("@/pages/Sheet");
const progress = () => import("@/pages/Progress");
const garage = () => import("@/pages/Garage");
const heists = () => import("@/pages/Heists");
const story = () => import("@/pages/Story");
const play = () => import("@/pages/Play");
const account = () => import("@/pages/Account");

const Detail = lazy(() => import("@/pages/Detail"));
const NotFound = lazy(() => import("@/pages/NotFound"));
const SheetRecord = pick(sheet, "SheetRecord");
const Notes = pick(sheet, "Notes");
const Collections = pick(progress, "Collections");
const TEMPLATES = {
  hub: lazy(() => import("@/pages/Hub")),
  catalog: lazy(() => import("@/pages/Catalog")),
  detail: Detail,
  map: lazy(() => import("@/pages/MapPage")),
  sheet: pick(sheet, "Sheet"),
  article: pick(sheet, "Article"),
  about: lazy(() => import("@/pages/About")),
  coverage: lazy(() => import("@/pages/Coverage")),
  "game-statistics": lazy(() => import("@/pages/GameStatistics")),
  dashboard: pick(progress, "Dashboard"),
  tracker: lazy(() => import("@/pages/Completion")),
  planner: pick(progress, "Planner"),
  tour: pick(progress, "Tour"),
  collections: Collections,
  "progress-compare": pick(progress, "ProgressCompare"),
  checklist: pick(progress, "Checklist"),
  compare: lazy(() => import("@/pages/Compare")),
  tiers: pick(garage, "Tiers"),
  bestfor: pick(garage, "BestFor"),
  budget: pick(garage, "Budget"),
  money: pick(heists, "Money"),
  heists: pick(heists, "Targets"),
  heist: pick(heists, "HeistPlanner"),
  answers: pick(story, "Answers"),
  editions: lazy(() => import("@/pages/Editions")),
  online: lazy(() => import("@/pages/Online")),
  story: pick(story, "Story"),
  walkthrough: pick(story, "Walkthrough"),
  chapters: pick(story, "Chapters"),
  songs: pick(story, "Songs"),
  music: lazy(() => import("@/pages/Music")),
  media: lazy(() => import("@/pages/Media")),
  quiz: lazy(() => import("@/pages/Quiz")),
  trivia: pick(play, "Trivia"),
  daily: pick(play, "Daily"),
  truefalse: pick(play, "TrueFalse"),
  "game-who": pick(play, "WhoKnows"),
  "game-photo": pick(play, "PhotoMatch"),
  "game-rank": pick(play, "RankIt"),
  "game-where": pick(play, "WhereIn"),
  leaderboards: pick(play, "Leaderboards"),
  account: pick(account, "AccountHome"),
  profile: pick(account, "Profile"),
  favorites: lazy(() => import("@/pages/Favorites")),
  history: pick(account, "History"),
  settings: pick(account, "Settings"),
  notifications: pick(account, "Notifications"),
  saved: pick(account, "Saved"),
  stats: pick(account, "Stats"),
};
const LEGACY = { "/completion": "/track", "/compare": "/garage/compare", "/quiz": "/play/quiz" };

function Resolver() {
  const { pathname, search } = useLocation();
  const {isValidating}=useManifestState();
  const { path, route, parent, slug } = resolve(pathname);
  if (route) {
    const Page = TEMPLATES[route.template] || NotFound;
    const fixed = route.fixed ? { category: route.fixed[0], slug: route.fixed[1] } : {};
    return (
      <>
        <Page key={route.path} route={route} {...fixed} />
        {route.notes && <Notes route={route} />}
        {route.template !== "map" && <SectionStrip route={route} />}
      </>
    );
  }
  if (parent?.template === "collections") return <><Collections key={path} route={parent} slug={slug} /><SectionStrip route={parent} /></>;
  if (parent?.template === "sheet") return <><SheetRecord key={path} route={parent} slug={slug} /><SectionStrip route={parent} /></>;
  if (parent) return <><Detail key={path} route={parent} category={parent.entity} slug={slug} dynamic /><SectionStrip route={parent} /></>;
  if (LEGACY[path]) return <Navigate to={`${LEGACY[path]}${search}`} replace />;
  const old = path.match(/^\/db\/([a-z]+)(?:\/(.+))?$/);
  if (old && !catalogPath(old[1]).startsWith("/db/")) return <Navigate to={`${catalogPath(old[1])}${old[2] ? `/${old[2]}` : ""}${search}`} replace />;
  if(isValidating)return <div className="wrap page-head"><div className="skeleton h-64" aria-label="Checking route" /></div>;
  return <NotFound />;
}

export default function App() {
  const Router = process.env.REACT_APP_ROUTER_MODE === "hash" ? HashRouter : BrowserRouter;
  return (
    <Router>
      <AudioProvider>
        <Layout>
          {(location, openSearch) => (
            <PublisherSources key={location.pathname}>
              <Routes location={location}>
                <Route index element={<Home onSearch={openSearch} />} />
                <Route path="*" element={<Resolver />} />
              </Routes>
            </PublisherSources>
          )}
        </Layout>
      </AudioProvider>
    </Router>
  );
}
