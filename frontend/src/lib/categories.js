import {
  Users, Car, Crosshair, MapPin, Flag, Trophy, Gamepad2, Target, Store, Shirt, Building2, Home, Skull, BadgeCheck,
  Sparkles, Radio, Activity, Gem, Eye, PawPrint, Landmark, Newspaper, BookOpen, Vault, Map, ListChecks, Clapperboard, Wrench, Dices, Camera, User, Info,
  Scale, BarChart3, Award, Wallet, Banknote, Route, Compass, LayoutDashboard, FolderHeart, Brain, CalendarDays, Heart, History, Settings, Bell, Bookmark,
  Image, Music, Disc3, Footprints, BookMarked, CircleHelp, Package, Globe, FileText, Network,
} from "lucide-react";

const VEHICLE_STATS = [["speed", "Speed"], ["acceleration", "Acceleration"], ["handling", "Handling"], ["offroad", "Off-road"], ["strength", "Strength"]];
const WEAPON_STATS = [["damage", "Damage"], ["fire_rate", "Fire rate"], ["accuracy", "Accuracy"], ["range", "Range"]];
const statSorts = (stats) => [["-tier", "Best tier (S–D)"], ...stats.map(([k, l]) => [`-stats.${k}`, `Best ${l.toLowerCase()}`])];

export const CATS = {
  characters: { label: "Characters", one: "Character", group: "Database", theme: "indigo", icon: Users, layout: "media", blurb: "Meet the people of Leonida through editorial biographies and sourced artwork.", facets: [["role", "Role"], ["region", "Region"]], spoilers: true },
  vehicles: { label: "Vehicles", one: "Vehicle", group: "Database", theme: "teal", icon: Car, layout: "spec", dock: "type", stats: VEHICLE_STATS, blurb: "Every car, bike, boat and aircraft with in-game stat bars and real-life counterparts.", facets: [["type", "Type"], ["class", "Class"], ["kind", "Kind"], ["manufacturer", "Brand"], ["drivetrain", "Drivetrain"], ["edition", "Edition"]], sorts: statSorts(VEHICLE_STATS) },
  weapons: { label: "Weapons", one: "Weapon", group: "Database", theme: "wine", icon: Crosshair, layout: "spec", dock: "class", stats: WEAPON_STATS, blurb: "Pistols to launchers: damage, range, attachments and how to unlock each one.", facets: [["class", "Class"], ["manufacturer", "Brand"], ["edition", "Edition"]], sorts: statSorts(WEAPON_STATS) },
  brands: { label: "Brands", one: "Brand", group: "Database", theme: "blue", icon: BadgeCheck, layout: "rows", dock: "type", blurb: "The manufacturers behind Leonida's vehicles and weapons.", facets: [["type", "Makes"]], sorts: [["-count", "Largest line-up"]] },
  animals: { label: "Animals", one: "Animal", group: "Database", theme: "green", icon: PawPrint, layout: "rows", dock: "type", partial: "Only fish from mapped hotspots and hunting grounds are catalogued so far. The full wildlife index is not yet known.", blurb: "Fish species and hunting grounds mapped by the community.", facets: [["type", "Type"]] },
  gangs: { label: "Gangs", one: "Gang", group: "Database", theme: "wine", icon: Skull, layout: "rows", partial: "Built from mapped gang operations. Organizations without a mapped operation are not listed yet.", blurb: "Criminal organizations and the operations they run across the state.", facets: [] },

  locations: { label: "Locations", one: "Location", group: "World", theme: "plum", icon: MapPin, layout: "media", dock: "type", blurb: "From the neon of Vice City to the backwoods of Mount Kalaga.", facets: [["type", "Type"]] },
  landmarks: { label: "Landmarks", one: "Landmark", group: "World", theme: "blue", icon: Landmark, layout: "rows", dock: "type", blurb: "Named buildings and places, with the real-life spots that inspired them.", facets: [["type", "Type"], ["inspiration", "Inspiration"]] },
  properties: { label: "Properties", one: "Property", group: "World", theme: "teal", icon: Home, layout: "rows", dock: "type", blurb: "Safehouses and garages for Jason and Lucia.", facets: [["type", "Type"], ["area", "Area"]] },
  businesses: { label: "Businesses", one: "Business", group: "World", theme: "plum", icon: Building2, layout: "rows", dock: "type", blurb: "Bars, clubs, cafés, street food and hotels.", facets: [["type", "Type"], ["area", "Area"]] },
  shops: { label: "Shops", one: "Shop", group: "World", theme: "green", icon: Store, layout: "rows", dock: "type", blurb: "Ammu-Nation, mod shops, salons, tattoo parlours and more.", facets: [["type", "Type"], ["area", "Area"]] },
  clothing: { label: "Clothing", one: "Clothing store", group: "World", theme: "wine", icon: Shirt, layout: "rows", dock: "type", blurb: "Every clothes and shoe store on the map.", facets: [["type", "Type"], ["area", "Area"]] },
  outfits: { label: "Outfits", one: "Outfit", group: "World", theme: "plum", icon: Sparkles, layout: "media", dock: "source", partial: "Only official edition looks and mapped clothing pickups are listed. A full wardrobe index is not yet known.", blurb: "Official edition looks and clothing found in the world.", facets: [["source", "Source"]] },

  missions: { label: "Missions", one: "Mission", group: "Story", theme: "indigo", icon: Flag, layout: "rows", dock: "type", spoilers: true, blurb: "The full story in order, plus every side mission. Spoiler-safe by default.", facets: [["type", "Type"], ["chapter", "Chapter"], ["protagonist", "Played as"]] },
  activities: { label: "Activities", one: "Activity", group: "Story", theme: "teal", icon: Activity, layout: "sets", blurb: "Races, stunts, hunting, fishing, drone trials and everything else to do.", facets: [], sorts: [["-count", "Most locations"]] },
  collectibles: { label: "Collectibles", one: "Collectible set", group: "Story", theme: "plum", icon: Gem, layout: "sets", blurb: "Every collectible set, counted and pinned on the map.", facets: [], sorts: [["-count", "Most locations"]] },
  secrets: { label: "Secrets", one: "Secret", group: "Story", theme: "blue", icon: Eye, layout: "rows", dock: "type", blurb: "Easter eggs and oddities hidden around Leonida.", facets: [["collection", "Category"], ["type", "Type"], ["area", "Area"]] },
  robberies: { label: "Robberies", one: "Robbery type", group: "Story", theme: "wine", icon: Vault, layout: "sets", blurb: "Banks, safes, smash 'n' grabs and gang operations.", facets: [], sorts: [["-count", "Most locations"]] },

  cheats: { label: "Cheats", one: "Cheat", group: "Guides", theme: "plum", icon: Gamepad2, layout: "cheats", dock: "category", blurb: "Button codes for PS5 and Xbox. Codes not yet confirmed are marked unknown.", facets: [["category", "Category"], ["code", "Code"]] },
  trophies: { label: "Trophies", one: "Trophy", group: "Guides", theme: "wine", icon: Trophy, layout: "rows", dock: "grade", spoilers: true, blurb: "All trophies and achievements, with missable flags.", facets: [["grade", "Grade"], ["missable", "Missable"]] },
  challenges: { label: "Challenges", one: "Challenge", group: "Guides", theme: "green", icon: Target, layout: "rows", dock: "category", spoilers: true, blurb: "Every in-game challenge and what it asks for.", facets: [["category", "Category"], ["difficulty", "Difficulty"]] },
  guides: { label: "Guides", one: "Guide", group: "Guides", theme: "indigo", icon: BookOpen, layout: "rows", blurb: "Short, sourced explainers built from the database.", facets: [] },

  radio: { label: "Radio Stations", one: "Radio station", group: "Media", theme: "plum", icon: Radio, layout: "media", partial: "Only stations verified in Rockstar’s music credits or official previews are listed.", blurb: "Rockstar-credited stations, hosts and available official previews.", facets: [["genre", "Genre"]] },
  news: { label: "News", one: "News", group: "Media", theme: "indigo", icon: Newspaper, layout: "media", blurb: "Official Rockstar Newswire posts.", facets: [] },
};

export const cat = (key) => CATS[key] || { label: key, one: key, theme: "indigo", icon: MapPin, layout: "rows", facets: [], blurb: "" };
export { entityPath } from "@/lib/routes";
export const slugify = (s) => String(s).toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "");
export const mapPath = (m) => (m.pin ? `/map?pin=${encodeURIComponent(m.pin)}` : `/map?x=${m.x}&y=${m.y}`);

export const SECTION_ICONS = { economy: Banknote, map: Map, progress: ListChecks, style: Shirt, garage: Car, guides: BookOpen, story: Clapperboard, news: Newspaper, tools: Wrench, play: Dices, creators: Camera, account: User, site: Info };
export const TEMPLATE_ICONS = {
  map: Map, compare: Scale, tiers: BarChart3, bestfor: Award, budget: Wallet, money: Banknote, heists: Vault, heist: Vault, planner: Route, tour: Compass,
  tracker: ListChecks, checklist: ListChecks, dashboard: LayoutDashboard, collections: FolderHeart, "progress-compare": Scale, answers: CircleHelp, editions: Package,
  online: Globe, story: Clapperboard, walkthrough: Footprints, chapters: BookMarked, songs: Disc3, music: Music, media: Image, quiz: Brain, trivia: Brain,
  daily: CalendarDays, truefalse: Dices, leaderboards: Trophy, favorites: Heart, history: History, settings: Settings, notifications: Bell, saved: Bookmark,
  stats: BarChart3, "game-statistics": BarChart3, profile: User, article: FileText, coverage: Network, about: Info,
};
