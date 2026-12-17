"""Regression tests for the discoverable, sourced Leonida Field Manual."""
import json
from pathlib import Path
import re
import sys
import unittest
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))
from sitemap import ROUTES, PAGES

PREFIX = "/guides/"
ALLOWED = {"www.powerpyx.com", "www.playstation.com", "status.playstation.com", "support.rockstargames.com"}


def load(path):
    return json.loads((PAGES / (path.strip("/").replace("/", "-") + ".json")).read_text(encoding="utf-8"))


class TestFieldManual(unittest.TestCase):
    def setUp(self):
        self.index = load(PREFIX + "field-manual")
        self.paths = [target for section in self.index["sections"] for _, target in section["links"]]
        self.pages = [load(path) for path in self.paths]

    def test_ps5_audio_focus_is_not_a_game_audio_setting(self):
        page = load(PREFIX + "best-settings")
        tip = next(t for t in page["sections"] if t["heading"] == "Adjust sound and narration")
        self.assertEqual(len(tip["body"]), 3)
        text = tip["body"][1]
        for detail in ("headphones connected", "Settings > Sound > Volume > Audio Focus",
                       "Boost Voices", "start at Weak", "Audio Preview", "Dialogue slider", "TV speakers"):
            self.assertIn(detail, text)
        url = "https://www.playstation.com/en-gb/support/hardware/audio-focus-ps5/"
        self.assertIn(url, {target for _, target in tip["links"]})
        self.assertIn(url, {source["url"] for source in page["sources"]})

    def test_ps5_headphone_mono_is_not_audio_focus(self):
        page = load(PREFIX + "best-settings")
        tip = next(t for t in page["sections"] if t["heading"] == "Adjust sound and narration")
        text = tip["body"][2]
        for detail in ("GTA VI’s Mono setting", "other apps", "Mono Audio for Headphones",
                       "left/right sound cues", "not the same as Audio Focus"):
            self.assertIn(detail, text)
        mono = "https://www.playstation.com/pt-pt/support/hardware/ps5-accessibility-settings/"
        self.assertIn(mono, {target for _, target in tip["links"]})
        self.assertIn(mono, {source["url"] for source in page["sources"]})

    def test_ps5_controller_speaker_is_separate_from_game_dialogue(self):
        page = load(PREFIX + "best-settings")
        tip = next(t for t in page["sections"] if t["heading"] == "Find controller options")
        text = " ".join(tip["body"])
        for detail in ("Settings > Accessories > Controller (General)",
                       "Volume (Speaker for Controller)", "not the dialogue slider or the TV volume"):
            self.assertIn(detail, text)
        self.assertIn("https://www.playstation.com/pt-pt/support/hardware/adjust-general-controller-settings/",
                      {target for _, target in tip["links"]})

    def test_ps5_console_mute_is_not_a_licensed_radio_setting(self):
        page = load(PREFIX + "best-settings")
        tip = next(t for t in page["sections"] if t["heading"] == "Check why in-game radio music is silent")
        self.assertEqual(len(tip["body"]), 2)
        text = tip["body"][0]
        for detail in ("Gone Fishing", "Mute Licensed Music", "dialogue and effects",
                       "mute button is blinking", "console audio and the microphone", "before resuming voice chat"):
            self.assertIn(detail, text)
        url = "https://www.playstation.com/en-gb/support/hardware/ps5-change-audio-output/"
        self.assertIn(url, {target for _, target in tip["links"]})
        self.assertIn(url, {source["url"] for source in page["sources"]})

    def test_ps5_swim_and_stunt_controls_have_distinct_inputs(self):
        guide = load(PREFIX + "controls")
        swim = next(tip for tip in guide["sections"] if tip["heading"] == "Read the PS5 swim prompts before correcting your course")
        self.assertEqual(len(swim["body"]), 2)
        for label in ("R1 for Dive", "Cross for Surface", "hold L2", "sideways or backwards"):
            self.assertIn(label, swim["body"][0])
        self.assertIn("underwater camera inversion is a separate setting", swim["body"][1])
        jump = next(tip for tip in guide["sections"] if tip["heading"] == "Keep the landing in view during a stunt jump")
        self.assertEqual(len(jump["body"]), 2)
        for label in ("left stick steers", "right stick changes the speed of the stunt camera", "press R3"):
            self.assertIn(label, jump["body"][0])
        self.assertIn("clearing a boat", jump["body"][1])
        self.assertIn("distance and height records are separate", jump["body"][1])
        self.assertEqual({url for _, url in jump["links"] if url.startswith("/")}, {"/map?pin=stunt-jump-119"})
        rows = json.loads((ROOT / "backend/data/ogm_locations.json").read_text(encoding="utf-8"))
        pin, = [row for row in rows if row["id"] == "stunt-jump-119"]
        self.assertIn("Anderson Murphy Construction", pin["name"])
        for tip in (swim, jump):
            self.assertTrue({url for _, url in tip["links"] if url.startswith("https://")} <=
                            {source["url"] for source in guide["sources"]})

    def test_native_routes_and_links(self):
        self.assertEqual(len(set(self.paths)), len(self.paths))
        self.assertEqual(len(self.paths), 9)
        for path in [self.index["path"], *self.paths]:
            matching = [route for route in ROUTES if route["path"] == path]
            self.assertEqual(len(matching), 1)
            self.assertEqual(matching[0]["template"], "sheet")
            self.assertEqual(load(path)["title"], matching[0]["title"])
        self.assertIn('route.path === "/guides" ? <GuidesIndex', (ROOT / "frontend/src/pages/Catalog.jsx").read_text())
        self.assertIn('item.path === "/guides/field-manual" ? "guides-field-manual-link"', (ROOT / "frontend/src/pages/GuidesIndex.jsx").read_text())
        self.assertIn('"/guides/field-manual"', (ROOT / "frontend/src/lib/catalogueBrowse.mjs").read_text())

    def test_distinct_actionable_sourced_tips(self):
        tips = [section for page in self.pages for section in page["sections"]]
        self.assertEqual(len(tips), 63)
        kalaga_heading = "Find three landmark scans around Mount Kalaga"
        kalaga = next(tip for tip in tips if tip["heading"] == kalaga_heading)
        self.assertIn("painted rock", kalaga["body"][0])
        self.assertIn("stacked stones", kalaga["body"][0])
        self.assertIn("central structure from the seating", kalaga["body"][1])
        kalaga_video = "https://www.youtube.com/watch?v=m3aQJ_0szJU&t=292s"
        self.assertIn(kalaga_video, {url for _, url in kalaga["links"]})
        scuba_heading = "Separate missing scuba gear from losing oxygen while wearing it"
        scuba_tip = next(tip for tip in tips if tip["heading"] == scuba_heading)
        self.assertEqual(scuba_tip["status"], "official")
        self.assertIn("while scuba gear was already equipped", scuba_tip["body"][0])
        self.assertIn("do not identify a missing gear pickup", scuba_tip["body"][0])
        self.assertIn("A missing pickup or equip prompt is a different symptom", scuba_tip["body"][1])
        self.assertEqual({url for _, url in scuba_tip["links"]}, {
            "/fixes",
            "https://support.rockstargames.com/articles/2Xfk96a8GyQSMKFrogTzNL/gtavi-title-update-930-087-001-notes-ps5-xbox-series-x-or-s",
        })
        handover = next(tip for tip in tips if tip["heading"] == "Separate a missing loot bag from a missing partner command")
        self.assertIn("partner could fail to hand over the bag", handover["body"][0])
        self.assertIn("A missing Fence Goods command is a separate check", handover["body"][1])
        self.assertEqual({url for _, url in handover["links"]}, {
            "https://support.rockstargames.com/articles/sN5pEdFYZdlvijKXd6xpJ/grand-theft-auto-vi-launch-updates-ps5-xbox-series-x-or-s",
            "https://www.powerpyx.com/gta-6-all-fence-locations-how-to-fence-stolen-goods/",
        })
        visual = next(tip for tip in tips if tip["heading"] == "Heat haze and scenery pop-in are different symptoms")
        self.assertEqual(visual["status"], "official")
        self.assertIn("December 8", visual["body"][0])
        self.assertIn("disappearing or falling through the road", visual["body"][1])
        self.assertIn("notes do not identify a garage or save-related cause", visual["body"][1])
        self.assertIn("fixed spot", visual["body"][2])
        self.assertIn("do not say", visual["body"][2])
        self.assertIn("blurry road textures and shadow artefacts", visual["body"][3])
        prompt_heading = "Separate a missing prompt from a blocked character switch"
        prompt = next(tip for tip in tips if tip["heading"] == prompt_heading)
        self.assertEqual(prompt["status"], "official")
        self.assertIn("button prompt", prompt["body"][0])
        self.assertIn("blocked or unwanted swaps separately", prompt["body"][0])
        self.assertIn("do not identify a universal workaround", prompt["body"][1])
        self.assertEqual({url for _, url in prompt["links"]}, {
            "https://support.rockstargames.com/articles/2Xfk96a8GyQSMKFrogTzNL/gtavi-title-update-930-087-001-notes-ps5-xbox-series-x-or-s",
        })
        manual_route = next(route for route in ROUTES if route["path"] == self.index["path"])
        self.assertEqual(manual_route["blurb"], self.index["summary"])
        marker = next(tip for tip in tips if tip["heading"] == "Separate a missing mission marker from an objective that will not advance")
        self.assertEqual(marker["status"], "official")
        self.assertIn("November 30", marker["body"][0])
        self.assertIn("December 8", marker["body"][1])
        mission = next(tip for tip in tips if tip["heading"] == "A mission objective will not advance")
        self.assertEqual(mission["status"], "official")
        self.assertIn("December 8", mission["body"][0])
        autosave = next(tip for tip in tips if tip["heading"] == "An autosave warning is not the same as lost progress")
        autosave_guide_links = {"/guides/saving", "/guides/ps5-cloud-save-check"}
        self.assertEqual(autosave["status"], "official")
        self.assertIn("November 30", autosave["body"][0])
        self.assertIn("December 8", autosave["body"][0])
        self.assertEqual({url for _, url in autosave["links"] if url.startswith("/")}, autosave_guide_links)
        self.assertIn(f"{len(tips)} practical tips", self.index["summary"])
        debug_targets = {
            "Keep the title update separate from the console update": {"/patches"},
            "Separate written route, turn sound and absent line": {"/guides/hud"},
            "Preserve the scene for a useful bug report": {"/bugs", "/guides/best-settings"},
            scuba_heading: {"/fixes"},
            "Move closer to an aquatic subject": {"/guides/controls"},
        }
        for heading, targets in debug_targets.items():
            block = next(tip for tip in tips if tip["heading"] == heading)
            self.assertEqual({url for _, url in block["links"] if url.startswith("/")}, targets)
        normalized = lambda text: re.sub(r"[^a-z0-9 ]", "", text.casefold())
        self.assertEqual(len({normalized(tip["heading"]) for tip in tips}), len(tips))
        self.assertEqual(len({normalized(tip["body"][0]) for tip in tips}), len(tips))
        resume_heading = "Check a stale Xbox frame rate after a full restart"
        resume_source = "https://news.xbox.com/en-us/2026/04/30/april-xbox-update-2026/"
        resume_tip = next(tip for tip in tips if tip["heading"] == resume_heading)
        self.assertIn("Save first", resume_tip["body"][0])
        self.assertIn("Quick Resume settings", resume_tip["body"][0])
        self.assertEqual(sum(url == resume_source for _, url in resume_tip["links"]), 1)
        self.assertIn(resume_source, {source["url"] for source in load(PREFIX + "patch-symptom-checks")["sources"]})
        waink_pins = {
            "Pair two different scans in Ambrosia": {"waink-landmark-011", "waink-curiosity-014", "waink-curiosity-012"},
            "Treat Bobcat Key as its own stop": {"waink-landmark-026"},
            kalaga_heading: {"waink-landmark-004", "waink-landmark-005", "waink-landmark-006"},
            "Scan the outdoor piece at the Vice Museum of Art": {"waink-sculpture-011"},
            "Keep the Vice City Sign separate from downtown stops": {"waink-landmark-022"},
        }
        waink_ambrosia = "Pair two different scans in Ambrosia"
        map_rows = json.loads((ROOT / "backend/data/ogm_locations.json").read_text(encoding="utf-8"))
        locations = {row["id"]: row for row in map_rows if row["kind"] == "waink"}
        self.assertEqual(
            {pin: locations[pin]["name"] for pin in waink_pins[kalaga_heading]},
            {"waink-landmark-004": "Tallaloko Amphitheater", "waink-landmark-005": "Kalaga Lookout",
             "waink-landmark-006": "Grayson Cairns"},
        )
        self.assertEqual(
            {url for _, url in kalaga["links"] if url.startswith("/map?pin=")},
            {"/map?pin=" + pin for pin in waink_pins[kalaga_heading]},
        )
        key_lento_heading = "Keep the house, boat and dog separate in Key Lento"
        key_lento = next(tip for tip in tips if tip["heading"] == key_lento_heading)
        key_lento_targets = {
            "waink-curiosity-031": ("waink", "Christmas House"),
            "standout-vehicle-083": ("vehicle", "Nagasaki Rudolph Tao"),
            "random-event-297": ("event", "Festive Poodle"),
        }
        key_lento_map_links = {"/map?pin=" + pin for pin in key_lento_targets}
        key_lento_dossier = "/garage/vehicles/rudolph-tao"
        key_lento_source = "https://games.gg/grand-theft-auto-vi/guides/where-to-find-christmas-house-in-gta-6/"
        self.assertEqual({url for _, url in key_lento["links"] if url.startswith("/")},
                         key_lento_map_links | {key_lento_dossier})
        self.assertEqual(sum(url == key_lento_source for _, url in key_lento["links"]), 1)
        map_by_id = {row["id"]: row for row in map_rows}
        ambrosia = next(tip for tip in tips if tip["heading"] == waink_ambrosia)
        card_pin = "card-legends-of-ratface-018"
        card_link = "/map?pin=" + card_pin
        ambrosia_sources = {"https://www.odetoleonida.com/wiki/spaceship-house/", "https://www.youtube.com/watch?v=C7G-apzZM04"}
        self.assertEqual((map_by_id[card_pin]["kind"], map_by_id[card_pin]["name"]),
                         ("card", "Legends of Ratface card: Disastrous Duo"))
        self.assertEqual(locations["waink-curiosity-012"]["name"], "Spaceship House")
        self.assertIn("separate pickup", ambrosia["body"][2])
        self.assertEqual({url for _, url in ambrosia["links"] if url.startswith("/map?pin=")},
                         {"/map?pin=" + pin for pin in waink_pins[waink_ambrosia]} | {card_link})
        self.assertTrue(ambrosia_sources <= {url for _, url in ambrosia["links"]})
        self.assertTrue(ambrosia_sources <= {source["url"] for source in load(PREFIX + "waink-field-routes")["sources"]})
        self.assertEqual({pin: (map_by_id[pin]["kind"], map_by_id[pin]["name"])
                          for pin in key_lento_targets}, key_lento_targets)
        self.assertTrue(any(route["path"] == "/garage/vehicles" and route.get("entity") == "vehicles"
                            for route in ROUTES))
        self.assertIn("Curiosities", key_lento["body"][0])
        self.assertIn("Standout Vehicles", key_lento["body"][1])
        self.assertIn("animal Study prompt", key_lento["body"][1])
        self.assertIn("Animals > Other", key_lento["body"][1])
        trophy_rows = json.loads((ROOT / "backend/data/gtatown_trophies.json").read_text(encoding="utf-8"))
        trophy_ids = {row["slug"] for rows in trophy_rows.values() if isinstance(rows, list)
                      for row in rows if isinstance(row, dict) and "slug" in row}
        weather_heading = "Separate a frozen clock from rapidly changing weather"
        report_heading = "Preserve the scene for a useful bug report"
        weather_source = "https://vicemanual.com/gta-6-how-to/use-the-phone"
        weather = next(tip for tip in tips if tip["heading"] == weather_heading)
        self.assertIn("separate the current conditions from the hourly forecast", weather["body"][2])
        self.assertEqual(sum(url == weather_source for _, url in weather["links"]), 1)
        report = next(tip for tip in tips if tip["heading"] == report_heading)
        self.assertIn("An incorrect display is not proof of a different charge", report["body"][2])
        firmware_heading = "Keep the title update separate from the console update"
        underwater_source = "https://howtovideogame.com/gta-6-study-animals/"
        underwater_clues = {
            "Move closer to an aquatic subject": ("hold R1 until its ring fills", "A quick tap can dive instead"),
            "Keep fish and aquarium-style sightings in their proper lists": ("Great Barracuda", "does not mean you caught it"),
        }
        for heading, clues in underwater_clues.items():
            underwater = next(tip for tip in tips if tip["heading"] == heading)
            self.assertTrue(all(clue in underwater["body"][0] for clue in clues))
            self.assertEqual(sum(url == underwater_source for _, url in underwater["links"]), 1)
        self.assertIn(underwater_source, {source["url"] for source in load(PREFIX + "wildlife-fieldwork")["sources"]})
        wildlife_heading = "Diagnose a missing animal with the right filter"
        firmware = next(tip for tip in tips if tip["heading"] == firmware_heading)
        self.assertIn("do not list CE-108255-1 as fixed", firmware["body"][2])
        wildlife = next(tip for tip in tips if tip["heading"] == wildlife_heading)
        self.assertIn("a target that never appears is a different symptom", wildlife["body"][2])
        self.assertIn("already owned that is missing from the wardrobe", report["body"][3])
        self.assertIn("temporary outfit that remains on the character", report["body"][3])
        self.assertIn("Ultimate Edition item absent from a shop is a third case", report["body"][3])
        self.assertIn("dialogue and effects still work but only songs are silent", report["body"][4])
        self.assertIn("a Store tile opens the wrong page", report["body"][5])
        self.assertIn("not evidence that you lost ownership", report["body"][5])
        self.assertIn("flash in WAiNK separately from Progress Menu entries", report["body"][6])
        portal_heading = "Play on Portal without connecting to your PS5"
        portal = next(tip for tip in tips if tip["heading"] == portal_heading)
        self.assertEqual(portal["status"], "official")
        for threshold in ("5 Mbps to start", "7 Mbps for 720p", "13 Mbps for 1080p", "both directions", "separate from the Remote Play"):
            self.assertIn(threshold, portal["body"][2])
        self.assertIn(
            "https://www.playstation.com/en-gb/support/subscriptions/psportal-cloud-game-streaming/",
            {url for _, url in portal["links"]},
        )
        birds_heading = "Audit birds independently from mammals"
        perched_source = "https://www.gtaviceguides.com/guides/gta-6-fishing-and-animals/"
        birds = next(tip for tip in tips if tip["heading"] == birds_heading)
        self.assertIn("try a perched one first", birds["body"][2])
        self.assertIn("not guaranteed spawns", birds["body"][2])
        self.assertEqual(sum(url == perched_source for _, url in birds["links"]), 1)
        mobile_heading = "Choose mobile data deliberately"
        mobile_tip = next(tip for tip in tips if tip["heading"] == mobile_heading)
        self.assertIn("permission and carrier support", mobile_tip["body"][1])
        self.assertIn("Settings > NAT Type", mobile_tip["body"][2])
        self.assertIn("Type 3 can prevent Remote Play", mobile_tip["body"][2])
        self.assertIn("not proof of the cause", mobile_tip["body"][3])
        mobile_source = "https://www.playstation.com/pt-pt/support/games/ps4-remote-play-connection-troubleshooting/"
        self.assertEqual(sum(url == mobile_source for _, url in mobile_tip["links"]), 1)
        self.assertIn(mobile_source, {source["url"] for source in load(PREFIX + "ps5-remote-play")["sources"]})
        capture_heading = "Start a deliberate recording before an activity"
        capture = next(tip for tip in tips if tip["heading"] == capture_heading)
        self.assertIn("Video Clip Format", capture["body"][2])
        self.assertIn("microphone audio and party voice chat separately", capture["body"][2])
        self.assertIn("ask the other players", capture["body"][2])
        self.assertIn("Play a short test in Media Gallery", capture["body"][2])
        capture_source = "https://www.playstation.com/pt-pt/support/games/capture-ps5-gameplay-screenshots/"
        self.assertIn(capture_source, {url for _, url in capture["links"]})
        self.assertIn(capture_source, {source["url"] for source in load(PREFIX + "ps5-gameplay-captures")["sources"]})

        bmx_heading = "Collect time before farming air in Hamlet"
        boone_heading = "Carry speed onto Boone’s second lap"
        kalaga_race_heading = "Restart the Kalaga descent after a costly fall"
        race_targets = {
            bmx_heading: ("race-050", "Hamlet - BMX Stunt Run"),
            boone_heading: ("race-051", "Boone Speedway - Speedway Trial"),
            kalaga_race_heading: ("race-001", "Mount Kalaga - Cycling Trial"),
        }
        race_transcripts = {
            bmx_heading: "https://everget.net/en/posts/gta-6-hamlet-bmx-stunt-run-start-and-gold-medal-guide/",
            kalaga_race_heading: "https://getvicekeys.com/guides/gta-6-mount-kalaga-cycling-trial",
        }
        for heading, (pin, name) in race_targets.items():
            row = map_by_id[pin]
            self.assertEqual((row["kind"], row["name"]), ("race", name))
            tip = next(tip for tip in tips if tip["heading"] == heading)
            self.assertEqual({url for _, url in tip["links"] if url.startswith("/")}, {"/map?pin=" + pin})
            if heading in race_transcripts:
                self.assertIn(race_transcripts[heading], {url for _, url in tip["links"]})
        bmx = next(tip for tip in tips if tip["heading"] == bmx_heading)
        self.assertIn("3,000 points before the timer expires", bmx["body"][2])
        self.assertIn("not the larger Boone Speedway", bmx["body"][2])
        kalaga_race = next(tip for tip in tips if tip["heading"] == kalaga_race_heading)
        self.assertIn("wide pink finish panel", kalaga_race["body"][2])
        self.assertIn("1:05.000 gold target", kalaga_race["body"][2])
        race_sources = {source["url"] for source in load(PREFIX + "race-medal-workshop")["sources"]}
        self.assertTrue(set(race_transcripts.values()).issubset(race_sources))

        salton_heading = "Budget for the entry screen, not just upgrades"
        salton_map = "/map?pin=race-045"
        salton_source = "https://allthings.how/gta-6-street-races/"
        salton_rentals = {
            "vapid-dominator": ("Vapid Dominator", "685"),
            "dinka-sugoi": ("Dinka Sugoi", "688"),
            "dinka-chavos-xs": ("Dinka Chavos XS", "717"),
        }
        salton_vehicle_links = {"/garage/vehicles/" + slug for slug in salton_rentals}
        salton_tip = next(tip for tip in tips if tip["heading"] == salton_heading)
        self.assertIn("road-rating band of 500 to 780", salton_tip["body"][0])
        self.assertIn("not the registration figure", salton_tip["body"][1])
        self.assertEqual({url for _, url in salton_tip["links"] if url.startswith("/")},
                         salton_vehicle_links | {salton_map})
        self.assertEqual(sum(url == salton_source for _, url in salton_tip["links"]), 1)
        self.assertIn(salton_source, {source["url"] for source in load(PREFIX + "race-meet-playbook")["sources"]})
        self.assertEqual((map_by_id["race-045"]["kind"], map_by_id["race-045"]["name"]),
                         ("race", "Hit 'N' Run VC - Shoreline"))
        for slug, (name, rating) in salton_rentals.items():
            vehicle = json.loads((ROOT / "backend/content/records/vehicles" / (slug + ".json")).read_text(encoding="utf-8"))
            self.assertEqual((vehicle["slug"], vehicle["name"]), (slug, name))
            rental = next(section for section in vehicle["sections"] if section["title"] == "Shoreline rental in Salton")
            self.assertIn(rating, rental["blocks"][0]["text"])
            self.assertEqual(rental["blocks"][0]["claim_source"]["url"], salton_source)
        settings = load(PREFIX + "best-settings")
        hdr = next(tip for tip in settings["sections"] if tip["heading"] == "Check what the Xbox detects before adjusting HDR")
        self.assertEqual(hdr["status"], "official")
        self.assertIn("4K TV details", hdr["body"][0])
        self.assertIn("If the console detects HDR", hdr["body"][1])
        self.assertIn("Calibrate HDR for Games", hdr["body"][1])
        self.assertTrue({url for _, url in hdr["links"]}.issubset({source["url"] for source in settings["sources"]}))

        extended = {
            capture_heading: 3,
            bmx_heading: 3,
            kalaga_race_heading: 3,
            mobile_heading: 4,
            birds_heading: 3,
            portal_heading: 3,
            weather_heading: 3, report_heading: 7, firmware_heading: 3,
            wildlife_heading: 3, "Heat haze and scenery pop-in are different symptoms": 4,
            waink_ambrosia: 3,
            key_lento_heading: 3,
        }
        for tip in tips:
            with self.subTest(tip=tip["heading"]):
                self.assertEqual(len(tip["body"]), extended.get(tip["heading"], 2))
                self.assertTrue(all(len(paragraph.split()) >= 8 for paragraph in tip["body"]))
                self.assertTrue(any(urlparse(url).hostname in ALLOWED for _, url in tip["links"]))
                for label, url in tip["links"]:
                    self.assertTrue(label)
                    if (tip is autosave and url in autosave_guide_links) or url in debug_targets.get(tip["heading"], set()):
                        self.assertTrue(any(route["path"] == url for route in ROUTES))
                        continue
                    if tip is ambrosia and url in ambrosia_sources | {card_link}:
                        continue
                    if tip["heading"] in waink_pins and url.startswith("/map?pin="):
                        pin = url.removeprefix("/map?pin=")
                        self.assertIn(pin, waink_pins[tip["heading"]])
                        self.assertIn(pin, locations)
                        continue
                    if tip["heading"] == waink_ambrosia and url == "/track/trophies/you-wainker":
                        self.assertIn("you-wainker", trophy_ids)
                        continue
                    if tip is key_lento and url in key_lento_map_links | {key_lento_dossier, key_lento_source}:
                        continue
                    if (tip["heading"], url) in {(resume_heading, resume_source), (weather_heading, weather_source), (kalaga_heading, kalaga_video), (birds_heading, perched_source)}:
                        continue
                    race = race_targets.get(tip["heading"])
                    if race and url == "/map?pin=" + race[0]:
                        continue
                    if url == race_transcripts.get(tip["heading"]):
                        continue
                    if tip["heading"] in underwater_clues and url == underwater_source:
                        continue
                    if tip is salton_tip and url in salton_vehicle_links | {salton_map, salton_source}:
                        continue
                    parsed = urlparse(url)
                    self.assertEqual(parsed.scheme, "https")
                    self.assertIn(parsed.hostname, ALLOWED)
