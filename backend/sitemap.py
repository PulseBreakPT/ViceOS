"""Central route registry: the single source for navigation, routing, page sheets, the SEO sitemap and coverage reports."""
import json
import re
import records
import tier_intelligence
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

DATA = Path(__file__).parent / "data"
OUT = Path(__file__).parent / "generated"
PAGES = Path(__file__).parent / "content" / "pages"
SRC = "https://gtatown.com"
SECTIONS = [("map", "Map", "/explore", "blue"), ("progress", "Progress", "/progress", "green"), ("style", "Style", "/style", "plum"), ("garage", "Garage", "/garage", "teal"),
            ("guides", "Guides", "/guides", "indigo"), ("story", "Story", "/story", "wine"), ("news", "News", "/news", "indigo"), ("tools", "Tools", "/tools", "teal"),
            ("play", "Daily Games", "/play", "wine"), ("creators", "Creator Kit", "/creators", "blue"), ("account", "Account", "/account", "plum"), ("site", "Institutional", "/about", "blue")]
OUTLINE = {"guide": ["Overview", "How it works", "Tips"], "feed": ["Latest", "Archive"], "catalogue": ["Overview", "Categories", "How to obtain"],
           "community": ["Overview", "How to take part", "Rules"], "tool": ["What it does", "Inputs", "Results"], "kit": ["What's included", "How to use", "Licence"],
           "place": ["Overview", "List", "On the map"], "story": ["Overview", "Details"]}
PAGE_TYPE = {"hub": "hub", "catalog": "catalog", "detail": "entity", "map": "map", "sheet": "sheet", "article": "article", "about": "article", "coverage": "article"}
LIGHT = ("path", "title", "blurb", "section", "template", "entity", "preset", "match", "fixed", "related", "status", "count", "parent", "children", "theme", "nav", "detail",
         "notes", "form", "kind", "only", "mode", "spoiler", "note", "rkey")
ROUTES = []


def r(path, title, section, template, blurb="", **kw):
    ROUTES.append({"path": path, "title": title, "section": section, "template": template, "blurb": blurb, **kw})


def sheet(path, title, section, kind, blurb="", **kw):
    r(path, title, section, "sheet", blurb, kind=kind, **kw)


def S(heading, *body, links=None):
    return {"heading": heading, "body": list(body), "links": links or []}


r("/", "Home", "site", "home", "An unofficial fan encyclopedia for Grand Theft Auto VI.", nav=False)
# ---- MAP
r("/explore", "Explore", "map", "hub", "Every way into Leonida: maps, places, shops, properties, secrets and things to do.")
r("/map", "Interactive Map", "map", "map", "Every pin on a pannable 2D map of Leonida, in switchable layers.")
r("/3d", "3D Map", "map", "map", "Leonida tilted and rotatable, with every pin standing on the map.", mode="3d")
r("/locations", "Locations", "map", "catalog", "Regions and districts of Leonida.", entity="locations")
r("/locations/region", "Regions", "map", "catalog", "The six regions Rockstar has introduced, in Rockstar's own words.", entity="locations", preset=["type:Region"], match={"type": "Region"})
r("/locations/landmarks", "Buildings & Landmarks", "map", "catalog", "Named buildings and points of interest, with the real-life places that inspired them.", entity="landmarks")
r("/locations/businesses", "Food, Bars & Hotels", "map", "catalog", "Bars, clubs, cafés, street food and hotels.", entity="businesses")
sheet("/locations/counties", "Cities & Counties", "map", "place", "Cities, counties and neighbourhoods of Leonida.", fields=["Type", "County", "Region", "Known for"])
r("/shops", "Shops", "map", "catalog", "Ammu-Nation, mod shops, salons, tattoo parlours and more.", entity="shops")
r("/properties", "Properties", "map", "catalog", "Safehouses and garages for Jason and Lucia.", entity="properties")
r("/secrets", "Secrets", "map", "catalog", "Hidden places and oddities around Leonida.", entity="secrets")
r("/secrets/easter-eggs", "Easter Eggs", "map", "catalog", "References and in-jokes tucked away across the map.", entity="secrets", preset=["type:Easter egg"])
r("/activities", "Activities", "map", "catalog", "Races, stunts, hunting, fishing, drone trials and everything else to do.", entity="activities")
# ---- PROGRESS
r("/progress", "Progress Dashboard", "progress", "dashboard", "Your save at a glance. Everything here is stored on this device.")
r("/gta6-statistics", "GTA6 statistics", "progress", "game-statistics", "Explore the numbers behind Leonida: characters, vehicles, collectibles, locations, customization and game assets.", related=["/garage/vehicles", "/garage/weapons", "/wildlife", "/collectibles"])
r("/track", "100% Checklist", "progress", "tracker", "Tick off every mission, trophy, challenge and collectible pin in the database.")
r("/collectibles", "Collectibles", "progress", "catalog", "Every collectible set, counted and pinned on the map.", entity="collectibles")
r("/collectibles/collectible-cards", "Collectible Cards", "progress", "detail", "Every collectible card pin.", fixed=["collectibles", "card"])
r("/collectibles/hidden-stashes", "Hidden Stashes", "progress", "detail", "Every hidden package pin.", fixed=["collectibles", "package"])
r("/collectibles/tour", "Collectible Route Planner", "progress", "tour", "Pick a set and get a short route through every pin you have not found yet.")
r("/garage/collections", "Vehicle Collections", "progress", "collections", "Vehicle classes and standout sets, with a tick-list for each.")
r("/wildlife", "Wildlife", "progress", "catalog", "Fish species and hunting grounds mapped by the community.", entity="animals",
  note="The in-game 100% checklist asks for 100 animal studies, not 100 map pins. The same animal can appear at more than one hunting ground here. Use binoculars to study land wildlife, or swim near aquatic wildlife until the study prompt appears. You do not have to hunt or catch it. Ticking a pin in ViceOS does not update your game.")
r("/track/trophies", "Trophies", "progress", "catalog", "Every PlayStation trophy, with missable flags.", entity="trophies")
r("/track/achievements", "Achievements", "progress", "catalog", "The achievement list for Xbox players.", entity="trophies",
  note="Xbox Series has 55 achievements for 1,000 Gamerscore in the platform list tracked by Exophase. This catalogue uses the shared checklist and still shows PlayStation grades. Those grades are not Xbox points. Vice Got a Price! is listed on Xbox for 0 Gamerscore; Platinum is a PS5 grade.")
r("/track/missable", "Missable Trophies", "progress", "catalog", "Trophies you can miss if you move on.", entity="trophies", preset=["missable:Missable"])
r("/track/platinum", "Platinum Roadmap", "progress", "detail", "The trophy list at a glance.", fixed=["guides", "trophy-roadmap"])
r("/challenges", "Challenges", "progress", "catalog", "Every in-game challenge and what it asks for.", entity="challenges")
r("/progress/compare", "Progress Comparison", "progress", "progress-compare", "Trade a progress code with a friend and see who is ahead.")
# ---- STYLE
r("/style", "Style", "style", "hub", "Outfits, stores and everything about how Jason and Lucia look.")
r("/style/outfits", "Outfits", "style", "catalog", "Official edition looks and clothing found in the world.", entity="outfits", src="/style/looks")
sheet("/style/clothes", "Clothing", "style", "catalogue", "Every piece of clothing, by category.", entity="clothes", fields=["Category", "Brand", "Price", "Sold at", "Worn by"],
      groups=["Tops", "Jackets", "Pants and skirts", "Shorts", "Dresses", "Swimwear", "Outfits and sets", "Footwear", "Hats and caps", "Glasses", "Masks", "Jewelry", "Watches", "Gear"])
sheet("/style/accessories", "Accessories", "style", "catalogue", "Hats, glasses, jewelry, watches, bags and masks.", entity="accessories", fields=["Type", "Brand", "Price", "Sold at", "Worn by"],
      groups=["Hats and caps", "Glasses", "Jewelry", "Watches", "Bags", "Masks"])
sheet("/appearance/hairstyles", "Hairstyles", "style", "catalogue", "Haircuts and facial hair for Jason and Lucia.", entity="hairstyles", fields=["Type", "Price", "Available at", "Worn by"], related=["/shops"])
sheet("/appearance/tattoos", "Tattoos", "style", "catalogue", "Tattoo designs and the parlours that ink them.", entity="tattoos", fields=["Placement", "Price", "Available at", "Worn by"], related=["/shops"])
sheet("/appearance/makeup", "Makeup", "style", "catalogue", "Makeup looks and nail styles.", entity="makeup", fields=["Type", "Price", "Available at"], related=["/shops"])
r("/style/stores", "Clothing Stores", "style", "catalog", "Browse stores and choose your stop by garment type and brand.", entity="clothing", notes=True)
sheet("/style/brands", "Clothing Brands", "style", "catalogue", "The fashion labels of Leonida.", entity="labels", fields=["Style", "Stores", "Pieces"])
sheet("/style/create", "Build and Save an Outfit", "style", "guide", "Choose garments in GTA VI, save the look and pack it for the road.", related=["/style/outfits", "/style/wardrobe"])
sheet("/style/challenges", "Style Challenges", "style", "community", "Separate wardrobe ideas and community showcases from in-game Shopping goals.")
sheet("/style/creators", "Creators", "style", "community", "Profiles of people who share outfits and builds.", entity="creators", fields=["Handle", "Outfits", "Builds", "Links"])
r("/style/wardrobe", "Wardrobe", "style", "checklist", "Track owned outfits in this browser, separately from your GTA VI save.", entity="outfits", notes=True)
# ---- GARAGE
r("/garage", "Garage", "garage", "hub", "Vehicles, weapons, manufacturers and the tools to compare them.")
r("/garage/vehicles", "Vehicles", "garage", "catalog", "Explore the cars, bikes, boats and aircraft of Leonida. Read the model profiles and open the technical reference when you need the numbers.", entity="vehicles")
r("/garage/weapons", "Weapons", "garage", "catalog", "Pistols to launchers: damage, range, attachments and how to unlock each one.", entity="weapons")
sheet("/garage/builds", "Vehicle Builds", "garage", "community", "Custom vehicle builds with parts and paint.", entity="builds", fields=["Vehicle", "Builder", "Parts", "Paint", "Cost"])
r("/garage/free-cars", "Free Cars", "garage", "detail", "Where standout vehicles are parked around the map.", fixed=["collectibles", "vehicle"])
r("/garage/compare", "Vehicle Comparison", "garage", "compare", "Put up to three vehicles side by side, stat by stat.", kind="vehicles", src="/compare")
r("/garage/compare/weapons", "Weapon Comparison", "garage", "compare", "Put up to three weapons side by side, stat by stat.", kind="weapons")
r("/garage/tier-lists", "Tier Lists", "garage", "tiers", "Vehicles and weapons ranked S to D, computed from their in-game stat bars.")
r("/garage/best-car-for", "Best Vehicles", "garage", "bestfor", "The top vehicles for speed, handling, off-road and strength, by vehicle type.")
r("/garage/swap-budget", "Budget Comparison", "garage", "budget", "Set a budget and see the best gear you can afford.")
r("/brands", "Manufacturers", "garage", "catalog", "The manufacturers behind Leonida's vehicles and weapons.", entity="brands")
# ---- GUIDES
r("/guides", "Guides", "guides", "catalog", "Short, sourced explainers built from the database.", entity="guides")
r("/cheats", "Cheats", "guides", "catalog", "Button codes for PS5 and Xbox. Codes not yet published are marked unknown.", entity="cheats")
r("/money", "Money Making", "guides", "money", "Known takes for every mapped robbery target, and a calculator for your cash goal.")
sheet("/guides/money-and-buckme", "Story Mode Money and BuckMe", "guides", "guide", "Make money by chapter, keep cash spendable and decide which Family Savings goals are worth it.", related=["/money", "/money/calculator", "/guides/phone-apps"])
sheet("/guides/fuel-and-charging", "Fuel, Charging and Repairs", "guides", "guide", "Find fuel pumps, electric charging bays and repair services in Leonida.", related=["/guides/beginners-guide", "/map"])
sheet("/guides/public-buses", "Public Buses", "guides", "guide", "Read the whole bus-stop name and check the line before boarding.", related=["/guides/fast-travel", "/map"])
sheet("/guides/fitness-and-gyms", "Fitness and Gyms", "guides", "guide", "Train Strength or Cardio and find the right kind of gym.", related=["/guides/health", "/guides/focus"])
sheet("/guides/arcade-games", "Arcade and JoySystem Games", "guides", "guide", "Play the four in-game titles or finish one for Stick Fiddler.", related=["/media/in-game", "/track/trophies", "/map"])
sheet("/guides/tree-effigies", "Search for Tree Effigies", "guides", "guide", "Follow Kirk’s message and inspect the three Pelican Valley figures in any order.", related=["/track/trophies", "/map"])
sheet("/guides/console-setup", "Console Setup", "guides", "guide", "Installation space, platform compatibility and ways to play remotely.", related=["/editions", "/guides/best-settings", "/patches"])
r("/answers", "Questions & Answers", "guides", "answers", "Quick answers computed from the database, each one linked to its source.")
r("/editions", "Game Editions", "guides", "editions", "Compare Standard and Ultimate, check the boxed release, and see what the separate Vintage Vice City Pack adds.")
r("/online", "GTA Online", "guides", "online", "What is confirmed for the online side of Grand Theft Auto VI, and what is not.")
for _slug, _title, _kw in [("beginners-guide", "Beginner's Guide", {}), ("gear", "Equipment", {"fields": ["Use", "How to get it"]}), ("controls", "Controls", {"fields": ["PS5", "Xbox"]}),
                           ("best-settings", "Best Settings", {}), ("saving", "Saving", {}), ("phone-apps", "Phone Apps", {"fields": ["What it does", "Unlocked"]}), ("fast-travel", "Fast Travel", {}),
                           ("wanted-level", "Wanted Level", {}), ("health", "Health", {"src": "/guides/how-to-heal"}), ("hud", "HUD", {"src": "/guides/map-and-hud-icons"}),
                           ("combat", "Combat", {"src": "/guides/combat-and-stealth"}), ("stealth", "Stealth", {}), ("ammunition", "Ammunition", {"fields": ["Used by", "Sold at"]}), ("armor", "Armor", {}),
                           ("focus", "Focus", {}), ("aircraft", "Aircraft", {"src": "/guides/flying", "related": ["/garage/vehicles"]}), ("pc-version", "PC Version", {}),
                           ("enterable-buildings", "Enterable Buildings", {"src": "/guides/which-buildings-can-you-enter", "related": ["/locations/landmarks"]}),
                           ("nightclubs", "Nightclubs", {"fields": ["Area", "Music", "Activities"], "related": ["/locations/businesses"]}), ("glitches", "Glitches", {})]:
    guide_leads = {
        "best-settings": "Find settings for clearer subtitles, a more readable HUD, a steadier camera and more usable audio.",
        "beginners-guide": "Set up your controls and HUD, make a fallback save, and choose the right service stop.",
        "saving": "Keep separate manual checkpoints and know when GTA VI disables saving.",
        "controls": "Find the built-in controller layouts, tune sticks and reduce long or repeated button inputs.",
        "fast-travel": "Call Paradise Taxi or use RydeMe and choose whether to pay to skip the trip.",
        "health": "Read the health bar and distinguish recovery items from temporary buffs.",
        "hud": "Read status symbols and adjust the minimap, GPS, captions and HUD visibility.",
        "focus": "Read the Focus meter, build the character stat and adjust the activation input.",
        "aircraft": "Find the Dodo and Maverick at Southwind, check flight controls and choose a landing surface.",
        "enterable-buildings": "Find documented walk-in shops and distinguish an open interior from a map marker.",
        "pc-version": "Rockstar lists PS5 and Xbox Series X|S. See how streaming differs from running GTA VI natively on a PC.",
    }
    sheet(f"/guides/{_slug}", _title, "guides", "guide", guide_leads.get(_slug, ""), **_kw)
sheet("/guides/field-manual", "Leonida Field Manual", "guides", "guide", "Nine focused guides with 52 practical tips for exploration, racing, console play and troubleshooting.", related=["/guides"])
sheet("/guides/waink-field-routes", "WAiNK Field Routes", "guides", "guide", "Plan a few useful scan stops in Ambrosia, Vice Beach, Bobcat Key and the city.", related=["/map", "/guides/phone-apps", "/collectibles"])
sheet("/guides/wildlife-fieldwork", "Wildlife Fieldwork", "guides", "guide", "Find missing animal entries by habitat and choose how to study them on land or in water.", related=["/wildlife", "/track", "/guides/focus"])
sheet("/guides/race-medal-workshop", "Race Medal Workshop", "guides", "guide", "Pick a setup for six distinct trial mechanics, from bike handling to score rings.", related=["/activities", "/garage/vehicles", "/track", "/guides/race-meet-playbook"])
sheet("/guides/race-meet-playbook", "Race Meet Playbook", "guides", "guide", "Use the entry menus and series requirements to find races you have not run yet.", related=["/activities", "/track", "/guides/race-medal-workshop"])
sheet("/guides/ps5-gameplay-captures", "PS5 Gameplay Captures", "guides", "guide", "Capture GTA VI on PS5, recover a moment you missed and get a usable copy on another device.", related=["/creators/photo-studio", "/media", "/guides/ps5-remote-play"])
sheet("/guides/ps5-remote-play", "GTA VI on PS Remote Play", "guides", "guide", "Stream your installed GTA VI session from your own PS5 to a supported phone or tablet.", related=["/guides/console-setup", "/guides/ps5-cloud-save-check", "/guides/ps5-gameplay-captures"])
sheet("/guides/ps5-cloud-save-check", "Check a GTA VI Cloud Save on PS5", "guides", "guide", "Verify which GTA VI save is current before changing console or downloading an older copy.", related=["/guides/saving", "/guides/ps5-remote-play", "/guides/console-setup"])
sheet("/guides/ps5-download-licence-fixes", "Fix GTA VI Download and Licence Issues on PS5", "guides", "guide", "Separate a stalled download from a licence problem or a bonus that has not unlocked yet.", related=["/guides/console-setup", "/editions", "/guides/ps5-cloud-save-check"])
sheet("/guides/patch-symptom-checks", "Diagnose Common GTA VI Patch Symptoms", "guides", "guide", "Compare what you see in the game with the exact problem Rockstar cited, without deleting saves.", related=["/patches", "/bugs", "/guides/saving"])
# ---- STORY
r("/story", "Story", "story", "story", "Two protagonists, five chapters. A spoiler-safe overview.")
r("/walkthrough", "Walkthrough", "story", "walkthrough", "The campaign in order, chapter by chapter, with a tick for every mission.")
r("/story/chapters", "Chapters", "story", "chapters", "The five chapters of the story and how much of each you have finished.", src="/track/chapters")
r("/track/missions", "Main Missions", "story", "catalog", "The full story in order, plus tasks and side missions. Spoiler-safe by default.", entity="missions")
r("/track/side-missions", "Side Missions", "story", "catalog", "Side missions handed out by characters across Leonida.", entity="missions", preset=["type:Side mission"], match={"type": "Side mission"})
r("/track/random-encounters", "Random Encounters", "story", "detail", "Random events mapped across the state.", fixed=["activities", "event"])
r("/robberies", "Robberies", "story", "catalog", "Banks, safes, smash 'n' grabs and gang operations.", entity="robberies")
r("/robberies/heists", "Heists", "story", "heists", "Every mapped target with a known take, from stores to bank vaults.")
r("/gangs", "Gangs", "story", "catalog", "Street gangs and the operations they run.", entity="gangs")
sheet("/organizations", "Criminal Organizations", "story", "story", "Cartels, syndicates and crews that work above street level.", entity="organizations",
      fields=["Type", "Territory", "Leader", "Business", "Allies", "Rivals"], related=["/gangs"])
sheet("/factions", "Factions", "story", "story", "Crews, companies and agencies outside the gangs.", entity="factions", fields=["Type", "Territory", "Leader", "Allies", "Rivals"], related=["/gangs"])
r("/more/characters", "Characters", "story", "catalog", "The people of Leonida, exactly as Rockstar Games introduces them.", entity="characters")
sheet("/story/relationships", "Character Relationships", "story", "story", "Who knows whom, and how.", fields=["Character", "Connected to", "Relationship"], related=["/more/characters"], spoiler=True)
sheet("/story/endings", "Endings", "story", "story", "How the story can end. Spoilers stay hidden until you ask for them.", fields=["Requirement", "Outcome"], spoiler=True, src="/track/endings")
sheet("/story/epilogues", "Epilogues", "story", "story", "What opens up after the credits.", fields=["Unlocks", "Requirement"], spoiler=True, src="/guides/after-the-story")
r("/more/radio", "Radio Stations", "story", "catalog", "Browse stations credited by Rockstar. Play official samples where a preview is available.", entity="radio")
r("/music", "Soundtracks", "story", "music", "Station previews, the album tracklist and the original score.")
r("/music/songs", "Songs", "story", "songs", "Every track on the official album and in the radio previews.", mode="songs")
r("/music/artists", "Artists", "story", "songs", "The artists credited on the album, the score and the radio previews.", mode="artists")
# ---- NEWS
r("/news", "Latest News", "news", "catalog", "Official Rockstar Newswire posts about Grand Theft Auto VI.", entity="news")
r("/news/official", "Official News", "news", "catalog", "Posts published by Rockstar Games.", entity="news", preset=["source:Rockstar Newswire"])
for _path, _title, _blurb in [("/updates", "Updates", "Title updates and what each one changed."), ("/patches", "Patch Notes", "Where to find Rockstar’s full title update and launch notes."),
                              ("/bugs", "Bugs", "Known bugs and workarounds."), ("/fixes", "Fixes", "Bugs that have been fixed, and in which update."),
                              ("/news/rumours", "Rumours", "Leaks and rumours, always labelled as speculative."), ("/reviews", "Reviews", "Critic and user scores."),
                              ("/sales", "Sales", "Copies sold and revenue."), ("/records", "Records", "Launch and industry records."),
                              ("/news/community", "Community", "Stories from the community."), ("/news/industry", "Industry", "Platform announcements and verified availability updates for Grand Theft Auto VI.")]:
    sheet(_path, _title, "news", "feed", _blurb, fields=["Date", "Summary", "Source link"])
# ---- TOOLS
r("/tools", "Tools", "tools", "hub", "Every interactive tool in one place.",
  related=["/garage/compare", "/garage/compare/weapons", "/collectibles/tour", "/garage/swap-budget", "/progress/compare", "/garage/tier-lists", "/garage/best-car-for"])
r("/money/calculator", "Money Calculator", "tools", "money", "Set a cash goal and see how many runs of each target it takes.", mode="calculator")
r("/robberies/planner", "Heist Planner", "tools", "heist", "Pick targets, see the combined take and the security you will face.")
r("/track/planner", "Completion Planner", "tools", "planner", "What is left, what to do next and how many sessions it will take.")
# ---- PLAY
r("/play", "Daily Games", "play", "hub", "Quick games built from the database. Scores stay on this device.")
r("/play/quiz", "Quiz", "play", "quiz", "Ten questions that adapt to the topics you miss.")
r("/play/trivia", "Trivia", "play", "trivia", "Pick a topic and play a themed round.")
r("/play/true-or-false", "True or False", "play", "truefalse", "Ten statements from the database. Call each one.")
r("/play/who-knows-whom", "Who Knows Whom", "play", "game-who", "Put a name to every face in Rockstar's character line-up.")
r("/play/photo-place-match", "Photo Place Match", "play", "game-photo", "Name the region from an official screenshot.")
r("/play/rank-it", "Rank It", "play", "game-rank", "Put four vehicles in order by a stat.")
r("/play/where-in-leonida", "Where in Leonida", "play", "game-where", "Find a district on the map. Closer is better.")
r("/play/daily", "Daily Challenges", "play", "daily", "Five questions, the same for everyone, new every day.")
r("/play/leaderboards", "Leaderboards", "play", "leaderboards", "Your best rounds in every game, on this device.")
# ---- CREATORS
r("/creators", "Creator Kit", "creators", "hub", "Sources, media and tools for videos, streams and posts.", related=["/music", "/map"])
r("/media", "Screenshots & Videos", "creators", "media", "Official trailers, screenshots and artwork, loaded straight from Rockstar Games.")
sheet("/media/in-game", "In-Game Media Credits", "creators", "guide", "Television and video games credited inside Grand Theft Auto VI.", related=["/media", "/music", "/creators/music"])
r("/media/wallpapers", "Wallpapers", "creators", "media", "Official artwork with download links from Rockstar Games.", only="artwork")
r("/creators/data", "Data Downloads", "creators", "article", "Where the companion's data comes from, and the reports it generates.", content=[
    S("Upstream datasets", "Use the original source for datasets and check its terms first. GTA Town’s website licence permits credited display but not distribution as a standalone file.", "Open GTA 6 Map publishes its own map data under CC BY 4.0. That licence does not cover Rockstar images.", links=[["GTA Town data files", "https://gtatown.com/creators/data"], ["Open GTA 6 Map on GitHub", "https://github.com/fbritoferreira/gta6"], ["Data licences", "/licence/data"]]),
    S("ViceOS diagnostic reports", "These reports show route, navigation and coverage metadata for this companion. Some cite third-party references. The reports are not game-data downloads and do not grant rights to the underlying data.", links=[["route-manifest.json", "api:/reports/route-manifest"], ["navigation-tree.json", "api:/reports/navigation-tree"], ["entity-relations.json", "api:/reports/entity-relations"], ["route-coverage.json", "api:/reports/route-coverage"], ["source-sitemap.json", "api:/reports/source-sitemap"], ["sitemap.xml", "api:/sitemap.xml"]])])
r("/creators/map-tools", "Map Tools", "creators", "article", "Export the map and link straight to a pin.", content=[
    S("Export an image", "Open the interactive map, frame the area you want and choose Export image. The file keeps the Open GTA 6 Map credit, which CC BY 4.0 requires.", links=[["Open the map", "/map"]]),
    S("Link to a pin or a layer", "Select any pin and choose Copy link to share it.", "Add ?layers= and one or more layer keys, separated by commas, to a map link to open the map with only those layers switched on.")])
r("/creators/guide", "Creator Guides", "creators", "article", "How to credit the sources behind anything you take from the companion.", content=[
    S("Crediting data", "For licensed GTA Town website display, show a readable credit linked to each original record. Check the source’s terms before other uses.", "Map positions: credit “Open GTA 6 Map (fbritoferreira), CC BY 4.0”."),
    S("Official media", "Screenshots, artwork, trailers and audio previews belong to Rockstar Games. Follow Rockstar's own policy for using its media in videos and streams.",
      links=[["Rockstar Games — Grand Theft Auto VI", "https://www.rockstargames.com/VI"]])])
for _path, _title, _blurb in [("/creators/graphics", "Graphics", "Find publisher artwork, screenshots and versions, with clear source links."), ("/creators/motion", "Motion Templates", "Animated templates for edits."),
                              ("/creators/music", "Music & Streaming", "Official audio settings and radio troubleshooting for GTA VI."), ("/creators/sfx", "Sound Effects", "Sound effects for edits."),
                              ("/creators/footage", "Footage Search", "Find Rockstar’s trailers and character clips, and distinguish them from your own captures."), ("/creators/widgets", "Widgets", "Embeddable cards for sites and docs."),
                              ("/creators/overlays", "Stream Overlays", "Browser-source overlays for streams."), ("/creators/photo-studio", "Photo Studio", "Open GTA VI’s photo mode, compose a shot and find the saved capture.")]:
    sheet(_path, _title, "creators", "kit", _blurb)
# ---- ACCOUNT
r("/account", "Dashboard", "account", "account", "Everything this device remembers about you. No login, nothing uploaded.")
r("/account/profile", "Profile", "account", "profile", "A name and a few preferences, kept in this browser.")
r("/favorites", "Favorites", "account", "favorites", "Everything you have saved, on this device only.")
r("/account/history", "History", "account", "history", "The pages you opened most recently.")
r("/account/settings", "Settings", "account", "settings", "Spoilers, motion, controller glyphs and your local data.")
r("/account/notifications", "Notifications", "account", "notifications", "News and data updates since your last visit.")
r("/account/collections", "Saved Collections", "account", "saved", "Sort your favorites into lists of your own.")
r("/account/stats", "Personal Statistics", "account", "stats", "Your numbers across favorites, progress and games.")
# ---- SITE
r("/about", "About", "site", "about", "An unofficial, fan-made encyclopedia for Grand Theft Auto VI.")
r("/contact", "Contact", "site", "article", "Send a note to the people who run this companion.", form="contact", content=[
    S("Get in touch", "Use the form to send a question or a suggestion. Messages are stored with the companion's database; add a way to reach you if you would like a reply.")])
r("/editorial-policy", "Editorial Policy", "site", "article", "What gets published here, and how it is labelled.", content=[
    S("Four labels", "Confirmed · Official: published by Rockstar Games and shown in Rockstar's own words.", "Community-sourced: documented by community databases from the released game.",
      "Speculative: rumour or expectation with no official confirmation.", "Unknown: not known yet. The companion says so instead of filling the gap."),
    S("No invented facts", "Pages without a licensed source are published as open sheets: the structure is there, the facts are added only when a source exists."),
    S("Spoilers", "Entries flagged as spoilers by their source stay masked until you switch Spoilers on.")])
r("/methodology", "Methodology", "site", "article", "How the database is built and kept current.", content=[
    S("Sources and evidence", "Read the source on the record. Rockstar announcements and documentation are primary evidence; community catalogues and map records are attributed separately. A community marker is a reference point, not proof of an official objective.", links=[["Data licence and credits", "/licence/data"]]),
    S("Freshness", "An editorial review and a source catalogue refresh are different events. A page’s checked date applies to that review; it does not mean every dataset was refreshed on that date. GTA Town sets its own resync rules on its licence page.", links=[["GTA Town resync requirements", "https://gtatown.com/licence/data"]]),
    S("Computed pages", "Tier lists and comparisons use recorded stats, not independently measured live gameplay. Some answers and quizzes are derived from the catalogue. When a source has no value, do not treat an omitted value as zero."),
    S("Route registry", "The route registry produces navigation, breadcrumbs and reports. The coverage report compares ViceOS routes with a reference sitemap; it is not a completeness score for GTA VI itself.", links=[["Sitemap and coverage", "/sitemap"]])])
r("/corrections", "Corrections", "site", "article", "Tell us what is wrong and where.", form="correction", content=[
    S("Report an error", "Paste the address of the page, say what is wrong and, if you can, link a source. Community-sourced entries are corrected at their source first, then re-synced here.")])
r("/community-rules", "Community Rules", "site", "article", "How to take part.", content=[
    S("Today", "The companion has no accounts, comments or public profiles, so there is nothing to moderate yet. Favorites, progress and scores stay on your device."),
    S("Corrections", "Corrections are welcome from anyone. Be specific, link a source and keep it civil.", links=[["Send a correction", "/corrections"]])])
r("/licence/data", "Data License", "site", "article", "The licences behind the data shown here.", content=[
    S("GTA Town and catalogue data", "GTA Town is a source for vehicles, weapons, cheats, trophies, missions and challenges. Its website licence requires visible, record-specific attribution and does not grant permission to redistribute the data as a standalone file or dataset.", "ViceOS loads covered GTA Town records for website display instead of bundling the upstream snapshot in the production export. Source credit does not grant redistribution rights.", links=[["Read the GTA Town data licence", "https://gtatown.com/licence/data"]]),
    S("Open GTA 6 Map", "ViceOS credits Open GTA 6 Map (fbritoferreira) for the map geometry and community points imported from that project. ViceOS simplifies the geometry for display. If you reuse the project’s CC BY 4.0 data, credit the author, link the licence and disclose any changes.", links=[["Open GTA 6 Map on GitHub", "https://github.com/fbritoferreira/gta6"], ["CC BY 4.0 licence", "https://creativecommons.org/licenses/by/4.0/"]]),
    S("Rockstar Games", "Rockstar’s official game imagery and audiovisual material are separate from community map data. A map-data licence does not grant reuse rights for Rockstar artwork or footage.", links=[["Rockstar Games GTA VI", "https://www.rockstargames.com/VI"]])])
r("/credits", "Credits", "site", "article", "Who made what.", content=[
    S("Data and media", "Rockstar Games — characters, regions, radio, music, editions, news and all official media.", "GTA Town — vehicles, weapons, cheats, trophies, missions and challenges.",
      "Open GTA 6 Map (fbritoferreira) — map geometry and pins, CC BY 4.0."),
    S("Typefaces and icons", "Big Shoulders Display and Lexend, served by Google Fonts under the SIL Open Font License. Icons by Lucide, ISC licence."),
    S("Site", "Code and design are original work for this fan project. The reference sitemap used for the coverage report is GTA Town's public sitemap.")])
r("/privacy", "Privacy Policy", "site", "article", "What is stored, and where.", content=[
    S("On your device", "Favorites, progress, game results, compare picks, recent searches, page history, your profile and preferences are saved in this browser's local storage. They are never sent to a server."),
    S("On the server", "Only messages you choose to send through the contact and corrections forms are stored. There are no accounts."),
    S("Third parties", "Images, video and audio load from rockstargames.com, fonts from Google Fonts, and embedded trailers from YouTube's privacy-enhanced player. Those services receive your IP address when they load.",
      "The hosting platform also loads its own script, which may collect basic usage analytics.")])
r("/terms", "Terms of Service", "site", "article", "The basics of using the companion.", content=[
    S("A fan project", "GTA VI Companion is unofficial. It is not affiliated with, endorsed by or sponsored by Rockstar Games or Take-Two Interactive."),
    S("As is", "Community-sourced data can be wrong or out of date. Use it at your own discretion; nothing here is guaranteed."),
    S("Reuse", "Each source keeps its own licence. Follow the Data License page when you reuse anything.", links=[["Data License", "/licence/data"]])])
r("/sitemap", "Sitemap & Coverage", "site", "coverage", "Every route in the companion, and how it maps to the reference sitemap.")


def slugify(s):
    return re.sub(r"[^a-z0-9]+", "-", str(s).lower()).strip("-")


def is_detail_parent(rt):
    return bool(rt.get("entity")) and rt["template"] in ("catalog", "sheet") and (not rt.get("preset") or bool(rt.get("match")))


def page_file(rt):
    return PAGES / f"{slugify(rt['path']) or 'home'}.json"


def scaffold(rt):
    is_sheet = rt["template"] == "sheet"
    sections = rt.get("content") or ([{"heading": h, "status": "unknown", "body": []} for h in OUTLINE[rt["kind"]]] if is_sheet else [])
    page = {"path": rt["path"], "title": rt["title"], "summary": rt["blurb"], "status": "unknown" if is_sheet else "live", "updated": None, "sections": sections, "sources": []}
    if rt.get("fields"):
        page.update(fields=rt["fields"], groups=rt.get("groups", []), records=[],
                    record_template={"name": "", "summary": "", "status": "community", "image": None, "fields": {f: "" for f in rt["fields"]}, "source": {"name": "", "url": ""}})
    return page


def load_page(rt):
    f = page_file(rt)
    try:
        return json.loads(f.read_text()) if f.exists() else scaffold(rt)
    except ValueError:
        return scaffold(rt)


def ensure_pages():
    PAGES.mkdir(parents=True, exist_ok=True)
    for rt in ROUTES:
        f = page_file(rt)
        if not f.exists():
            f.write_text(json.dumps(scaffold(rt), indent=2, ensure_ascii=False) + "\n")


def content_signature():
    stats = [f.stat().st_mtime_ns for f in [*PAGES.glob("*.json"), *records.DIR.glob("*/*.json")]]
    return (len(stats), max(stats, default=0))


def entity_path(e, routes):
    cands = [rt for rt in routes if rt.get("entity") == e["category"] and rt.get("detail")]
    hit = next((rt for rt in cands if rt.get("match") and all(e["facets"].get(k) == v for k, v in rt["match"].items())), None) or next((rt for rt in cands if not rt.get("match")), None)
    return f"{hit['path']}/{e['slug']}" if hit else None


def build(ents, source_paths, *, reviewed_records=None):
    now = datetime.now(timezone.utc).isoformat()
    paths = {rt["path"] for rt in ROUTES}
    labels = {s[0]: s for s in SECTIONS}
    counts = Counter(e["category"] for e in ents)
    rkeys = Counter(k for k, _ in (records.load() if reviewed_records is None else reviewed_records))
    routes = []
    for rt in ROUTES:
        p, sec, page = rt["path"], labels[rt["section"]], load_page(rt)
        parts = p.split("/")
        parent = next(("/".join(parts[:i]) for i in range(len(parts) - 1, 1, -1) if "/".join(parts[:i]) in paths), None)
        if p != "/" and not parent:
            parent = sec[2] if sec[2] != p else "/"
        filled = any(s.get("body") for s in page.get("sections", [])) or bool(page.get("records"))
        is_sheet = rt["template"] == "sheet"
        rkey = (rt.get("entity") or slugify(p)) if is_sheet else None
        filled = filled or bool(rkeys.get(rkey))
        status = "sheet" if is_sheet and not filled else "live"
        n = (len(page.get("records", [])) + rkeys.get(rkey, 0)) or None if is_sheet else None
        if rt.get("entity") and rt["template"] == "catalog":
            want = [f.split(":", 1) for f in rt.get("preset", [])]
            n = sum(1 for e in ents if e["category"] == rt["entity"] and all(e["facets"].get(k) == v for k, v in want))
        src = rt.get("src") or (p if p in source_paths else None)
        title, blurb = page.get("title") or rt["title"], page.get("summary") or rt["blurb"]
        routes.append({**{k: v for k, v in rt.items() if k not in ("content", "fields", "groups")}, "title": title, "blurb": blurb, "id": slugify(p) or "home", "slug": parts[-1], "parent": parent,
                       "children": [], "status": status, "validation": "validated" if status == "live" else "structure-only", "detail": is_detail_parent(rt) or bool(rkeys.get(rkey)), "rkey": rkey,
                       "notes": filled and rt["template"] not in ("sheet", "article"), "page_type": PAGE_TYPE.get(rt["template"], "game" if rt["section"] == "play" else "tool"),
                       "category": sec[1], "theme": rt.get("theme") or sec[3], "source_url": f"{SRC}{src}" if src else None, "count": n, "checked_at": now, "sheet_file": f"content/pages/{page_file(rt).name}",
                       "seo": {"title": f"{title} — GTA VI Companion (Unofficial)", "description": blurb or f"{title} in the unofficial GTA VI Companion."}})
    by = {rt["path"]: rt for rt in routes}
    for rt in routes:
        if rt["parent"] in by and rt.get("nav", True):
            by[rt["parent"]]["children"].append(rt["path"])
        rt["subcategory"] = by[rt["parent"]]["title"] if rt["parent"] in by and rt["parent"] != "/" else None
    patterns = [{"id": f"{rt['id']}-entry", "path": f"{rt['path']}/:slug", "title": f"{rt['title']} — entry", "parent": rt["path"], "children": [], "page_type": "entity", "template": "detail",
                 "category": rt["category"], "section": rt["section"], "entity": rt.get("entity"), "pattern": True, "checked_at": now,
                 "count": counts[rt.get("entity")] if rt["template"] == "catalog" else rt["count"] or 0, "source_url": f"{rt['source_url']}/:slug" if rt["source_url"] else None} for rt in routes if rt["detail"]]
    for pt in patterns:
        pt["status"] = "live" if pt["count"] else "sheet"
        pt["validation"] = "validated" if pt["count"] else "structure-only"
    patterns.append({"id": "garage-collections-entry", "path": "/garage/collections/:slug", "title": "Vehicle Collections — class", "parent": "/garage/collections", "children": [], "page_type": "entity",
                     "template": "collections", "category": "Progress", "section": "progress", "entity": "vehicles", "pattern": True, "checked_at": now, "status": "live", "validation": "validated",
                     "count": len({e["facets"].get("class") for e in ents if e["category"] == "vehicles"}), "source_url": f"{SRC}/garage/collections/:slug"})
    sections = [{"id": s[0], "label": s[1], "hub": s[2], "theme": s[3], "routes": [rt["path"] for rt in routes if rt["section"] == s[0] and rt.get("nav", True)]} for s in SECTIONS]
    return {"generated_at": now, "sections": sections, "routes": routes, "patterns": patterns}


def light(manifest):
    return {"sections": manifest["sections"], "routes": [{k: rt[k] for k in LIGHT if rt.get(k) not in (None, [], False) or (k == "count" and rt.get(k) == 0)} for rt in manifest["routes"]]}


def nav_tree(manifest):
    by = {rt["path"]: rt for rt in manifest["routes"]}

    def node(p):
        rt = by[p]
        return {"path": p, "title": rt["title"], "status": rt["status"], "children": [node(c) for c in rt["children"] if by[c]["section"] == rt["section"]]}
    tree = []
    for s in manifest["sections"]:
        inside = set(s["routes"])
        tree.append({"section": s["label"], "hub": s["hub"], "items": [node(p) for p in s["routes"] if by[p]["parent"] not in inside]})
    return {"generated_at": manifest["generated_at"], "tree": tree}


def coverage(manifest, source_paths, rows=True):
    by_src = {rt["source_url"][len(SRC):]: rt for rt in manifest["routes"] if rt["source_url"]}
    out, tally, per = [], Counter(), {}
    for p in sorted(source_paths):
        local, how, status = None, "unmapped", None
        if p in by_src:
            local, how, status = by_src[p]["path"], "exact", by_src[p]["status"]
        elif p.startswith("/@"):
            local, how, status = "/style/creators/:slug", "pattern", "sheet"
        else:
            parts = p.split("/")
            while len(parts) > 2 and not local:
                parts.pop()
                rt = by_src.get("/".join(parts))
                if rt:
                    local, how, status = (f"{rt['path']}/:slug", "pattern", rt["status"]) if rt["detail"] or rt["template"] == "collections" else (rt["path"], "parent", rt["status"])
        tally[how] += 1
        tally[f"status:{status or 'none'}"] += 1
        sec = "@profiles" if p.startswith("/@") else p.split("/")[1] or "home"
        per.setdefault(sec, Counter())[status or "unmapped"] += 1
        out.append({"source": f"{SRC}{p}", "local": local, "mapping": how, "status": status})
    total = len(out)
    report = {"generated_at": manifest["generated_at"], "reference": f"{SRC}/sitemap-index.xml", "discovered": total, "mapped": total - tally["unmapped"],
              "note": "“exact” is a page with the same purpose, “pattern” a dynamic entry route with the same shape, “parent” a page that covers the topic without a dedicated URL. "
                      "“sheet” means the structure exists and the content is still open.",
              "summary": {"exact": tally["exact"], "pattern": tally["pattern"], "parent": tally["parent"], "unmapped": tally["unmapped"], "live": tally["status:live"], "sheet": tally["status:sheet"]},
              "local_routes": {"total": len(manifest["routes"]), "live": sum(1 for x in manifest["routes"] if x["status"] == "live"),
                               "sheet": sum(1 for x in manifest["routes"] if x["status"] == "sheet"), "entity_patterns": len(manifest["patterns"])},
              "by_section": [{"section": k, "discovered": sum(v.values()), "live": v["live"], "sheet": v["sheet"], "unmapped": v["unmapped"]} for k, v in sorted(per.items(), key=lambda kv: -sum(kv[1].values()))],
              "unmapped": [x["source"] for x in out if x["mapping"] == "unmapped"]}
    if rows:
        report["rows"] = out
    return report


def relations(ents):
    def n(cat, test=lambda e: True):
        return sum(1 for e in ents if e["category"] == cat and test(e))
    rel = [("vehicles", "brands", "facets.manufacturer", n("vehicles", lambda e: e["facets"].get("manufacturer"))), ("weapons", "brands", "facets.manufacturer", n("weapons", lambda e: e["facets"].get("manufacturer"))),
           ("vehicles", "vehicle collections", "facets.class", n("vehicles")), ("characters", "locations", "facets.region", n("characters", lambda e: e["facets"].get("region"))),
           ("missions", "characters", "facets.protagonist", n("missions", lambda e: e["facets"].get("protagonist") in ("Jason", "Lucia", "Both", "Either"))),
           ("missions", "chapters", "facets.chapter", n("missions")), ("gangs", "map pins", "extra.operations", sum(len(e.get("extra", {}).get("operations", [])) for e in ents if e["category"] == "gangs")),
           ("collectibles", "map layers", "extra.kind", n("collectibles")), ("activities", "map layers", "extra.kind", n("activities")), ("robberies", "map layers", "extra.kind", n("robberies")),
           ("animals", "map pins", "map.pin", n("animals", lambda e: e.get("map"))), ("radio", "tracks", "extra.tracks", sum(len(e["extra"].get("tracks", [])) for e in ents if e["category"] == "radio")),
           ("outfits", "editions", "facets.source", n("outfits", lambda e: e["status"] == "official")), ("clothing", "locations", "facets.area", n("clothing", lambda e: e["facets"].get("area"))),
           ("properties", "locations", "facets.area", n("properties", lambda e: e["facets"].get("area"))), ("shops", "locations", "facets.area", n("shops", lambda e: e["facets"].get("area"))),
           ("businesses", "locations", "facets.area", n("businesses", lambda e: e["facets"].get("area"))), ("trophies", "progress tracker", "category/slug", n("trophies")),
           ("challenges", "progress tracker", "category/slug", n("challenges"))]
    return {"note": "Entities are stored once and linked; no entity is duplicated to appear in another category.",
            "relations": [{"from": a, "to": b, "via": via, "edges": edges} for a, b, via, edges in rel]}


def heists(pins, kinds):
    names = {k["key"]: k["name"] for k in kinds}
    out = []
    for p in pins:
        d = p.get("description") or ""
        m = re.search(r"Take value: \$([\d,]+)(?:\s*-\s*\$([\d,]+))?", d)
        if not m:
            continue
        sec, gang = re.search(r"Security: (\w+)", d), re.search(r"Gang: ([^;]+)", d)
        out.append({"id": p["id"], "name": p["name"], "kind": names.get(p["kind"], p["kind"]), "area": p.get("area"), "min": int(m[1].replace(",", "")),
                    "max": int((m[2] or m[1]).replace(",", "")), "security": sec[1] if sec else None, "gang": gang[1].strip() if gang else None, "text": d.split(";")[0]})
    return sorted(out, key=lambda x: (-x["max"], x["name"]))


def tiers(ents, category, by="overall", group=None, group_key=None):
    return tier_intelligence.rank_equipment(ents, category, by, group, group_key)


def answers(ents, pins, off, meta, *, include_legacy=True):
    c, f = meta["counts"], meta["facets"]
    gt, rs, ogm = "GTA Town", "Rockstar Games", "Open GTA 6 Map"

    def top(cat, stat):
        pool = [e for e in ents if e["category"] == cat and not e["spoiler"] and e["stats"].get(stat) is not None]
        return max(pool, key=lambda e: e["stats"][stat]) if pool else None
    cheats = [e for e in ents if e["category"] == "cheats"]
    coded = sum(1 for e in cheats if e.get("extra", {}).get("inputs") or e.get("extra", {}).get("phone"))
    mt, tg = f.get("missions", {}).get("type", {}), f.get("trophies", {}).get("grade", {})
    fast, hard = top("vehicles", "speed"), top("weapons", "damage")
    qa = [("When did Grand Theft Auto VI come out?", f"Rockstar lists a release date of {off['home']['release']} for {' and '.join(off['home']['platforms'])}.", "/news", rs, "official"),
          ("Is Grand Theft Auto VI on PC?", "Rockstar lists PS5 and Xbox Series X|S. Remote Play or cloud streaming can use other screens but does not confirm a native PC release.", "/guides/pc-version", rs, "official"),
          ("Who are the protagonists?", "Jason Duval and Lucia Caminos.", "/more/characters", rs, "official"),
          ("What regions make up Leonida?", ", ".join(x["name"] for x in off["regions"]) + ".", "/locations/region", rs, "official"),
          ("What does the Vehicles catalogue count include?", f"ViceOS lists {c.get('vehicles', 0)} catalogue entries, including named builds, membership content, mission appearances and special items. That is not a count of base models eligible for in-game progress.", "/garage/vehicles", gt, "community"),
          ("How many weapons are in the game?", f"The database lists {c.get('weapons', 0)} weapons in {len(f.get('weapons', {}).get('class', {}))} classes.", "/garage/weapons", gt, "community"),
          ("How many missions are there?", f"{mt.get('Story mission', 0)} story missions, {mt.get('Story task', 0)} story tasks and {mt.get('Side mission', 0)} side missions are tracked.", "/track/missions", gt, "community"),
          ("How many chapters does the story have?", f"{sum(1 for k in f.get('missions', {}).get('chapter', {}) if k.startswith('Chapter'))} chapters.", "/story/chapters", gt, "community"),
          ("How many trophies are there?", f"{c.get('trophies', 0)}: " + ", ".join(f"{v} {k}" for k, v in tg.items()) + ".", "/track/trophies", gt, "community"),
          ("How many cheats have a published code?", f"{coded} of {len(cheats)}. The rest are listed as unknown until a code is published.", "/cheats", gt, "community"),
          ("Are cheat codes the same on PS5 and Xbox?", "The D-pad sequence is identical. Only the two shoulder buttons you hold have different names: L1 and R1 on PS5, LB and RB on Xbox.", "/cheats", gt, "community"),
          ("Do cheats disable trophies?", f"{sum(1 for e in cheats if ['Disables trophies', 'Yes'] in e['fields'])} of {len(cheats)} cheats disable trophies for the session.", "/guides/how-cheats-work", gt, "community"),
          ("How many pins are on the map?", f"{len(pins):,} pins in {len(meta['kinds'])} layers.", "/map", ogm, "community"),
          ("How many robbery targets have a known take?", f"{len(heists(pins, meta['kinds']))} mapped targets list a take value.", "/robberies/heists", ogm, "community"),
          ("Which radio stations has Rockstar featured?", ", ".join(x["name"] for x in off["radio"]) + ".", "/more/radio", rs, "official"),
          ("How many tracks are on the official album?", f"{len(off['album']['tracks'])} tracks are listed for {off['album']['title']}.", "/music/songs", rs, "official"),
          ("What does the Ultimate Edition include?", f"{len(off['editions']['ultimate']['items'])} listed bonuses, from vehicles and weapons to exclusive businesses.", "/editions", rs, "official"),
          ("Is there a GTA Online for Grand Theft Auto VI?", "The official pages tracked here do not describe an online mode yet.", "/online", rs, "unknown")]
    if fast:
        qa.append(("Which vehicle has the highest speed stat?", f"{fast['name']}, with a speed bar of {fast['stats']['speed']} out of 10.", f"/garage/vehicles/{fast['slug']}", gt, "community"))
    if hard:
        qa.append(("Which weapon has the highest damage stat?", f"{hard['name']}, with a damage bar of {hard['stats']['damage']} out of 10.", f"/garage/weapons/{hard['slug']}", gt, "community"))
    return [{"q": q, "a": a, "to": to, "source": s, "status": st} for q, a, to, s, st in qa if include_legacy or s != gt]


def write_reports(reports):
    OUT.mkdir(exist_ok=True)
    for name, data in reports.items():
        (OUT / f"{name}.json").write_text(json.dumps(data, indent=1, ensure_ascii=False))


def sitemap_xml(manifest, ents, base):
    urls = [rt["path"] for rt in manifest["routes"]] + [p for p in (entity_path(e, manifest["routes"]) for e in ents if not e["spoiler"]) if p]
    body = "".join(f"<url><loc>{base}{u}</loc></url>" for u in dict.fromkeys(urls))
    return f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{body}</urlset>'
