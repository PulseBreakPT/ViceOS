"""Original, separately sourced reading and minigame editorial for display-only."""
BOOKS = "https://www.powerpyx.com/gta-6-all-magazines-books-comics-locations/"
SWAPS = "https://www.powerpyx.com/gta-6-all-book-swap-locations/"
GAMES = "https://www.powerpyx.com/gta-6-all-video-game-locations/"
POOL = "https://www.powerpyx.com/gta-6-all-pool-opponent-locations/"
GOLF = "https://www.powerpyx.com/gta-6-all-golf-course-locations/"
CREDITS = "https://www.rockstargames.com/VI/credits"
STYLE = "https://www.powerpyx.com/gta-6-all-magazine-tattoos-locations/"


def evidence(url, label, locus, status="reported"):
    return {"name": label, "url": url, "locus": locus,
            "checked": "2026-12-10", "status": status}


def para(text, src):
    return {"t": "p", "text": text, "claim_source": src}


def section(title, *blocks):
    return {"title": title, "blocks": list(blocks)}


READS = evidence(BOOKS, "PowerPyx · Reading pickups", "Magazines, Books & Comics")
BOXES = evidence(SWAPS, "PowerPyx · Little Libraries", "Book Swaps")
STYLE_SOURCE = evidence(STYLE, "PowerPyx · Tattoo magazines", "Magazine Tattoos")
VIDEO = evidence(GAMES, "PowerPyx · Playing the four games", "JoySystem and arcade games")
BILLIARDS = evidence(POOL, "PowerPyx · Pool opponents", "Pool Opponents")
MINI_GOLF = evidence(GOLF, "PowerPyx · Golf locations", "Mini Golf Courses")
OFFICIAL = evidence(CREDITS, "Rockstar Games · Video game credits", "VIDEO GAMES", "official")


def reading_records(dossiers, base):
    base_ids = {(e["category"], e["slug"]): e for e in base}
    entries = {
        "magazine": (
            "Magazines, Books and Comics",
            "Find a copy of each title, not every copy on the map. The reading target also counts the books found in Little Libraries.",
            [["27", "regular reading titles"], ["30", "unique reads for completion"]],
            [
                section("Read the title once",
                    para("Find a publication and examine it to open the reading view. Another copy of a title you have already read does not advance the count. The in-game counter is under Progress › Collections › Exploration › Magazines, Books & Comics; consult the map notes for the individual copies.", READS)),
                section("Build an efficient reading route",
                    para("Start at a shop with multiple titles on the same rack. In Key Lento, one 24/7 rack holds both RX Men and Off the Hook. The Hamlet 24/7 is another useful stop, with Bombazo, Special Friends Force and Body Copy together.", READS),
                    para("A title that appears in a building used by the story can have another copy elsewhere. Use an ordinary shop or publicly accessible spot when possible rather than relying on access to a story interior.", READS)),
                section("Separate reading from style unlocks",
                    para("The reading goal combines 27 regular titles and seven Little Library books. It asks for 30 unique reads, so you can leave up to four of the combined set uncollected.", BOXES),
                    para("Magazines that unlock tattoos are tracked separately: the tattoo studio's Magazine Styles list helps check those styles. Don't use that list to tally this reading requirement.", STYLE_SOURCE),
                    {"t":"list","track":False,"items":[{"title":"Book Swaps","text":"Locations and the separate in-game counter","ref":["collectibles","bookswap"]}]}),
            ],
            [READS, BOXES, STYLE_SOURCE],
        ),
        "bookswap": (
            "Book Swaps",
            "Check the Little Libraries outside houses. The books have their own progress entry but also count toward the overall reading requirement.",
            [["7", "unique Little Library titles"]],
            [
                section("Recognise a Little Library",
                    para("Look for a small bookcase built into a roadside ornament or mounted on a post. The collectible is the title inside the box. In Progress › Collections › Exploration, Book Swaps has its own counter, but it doesn't show a checklist of individual titles.", BOXES)),
                section("Seven stops, not eight books",
                    para("The PowerPyx walkthrough finds the seven titles across Watson Bay, Key Lento, Southside, Vespucci Island, Waning Sands, Ambrosia and Capri. On the ViceOS map, start with the cabinet notes rather than treating every reference marker as a different book.", BOXES),
                    para("In Ambrosia, the library contains Humanity vs Space. Capri is the stop for Badlands Revenge: Ride Like Hell, while Outback Gas Junkie belongs to the Waning Sands stop. The names matter more than numbering: different guides order the same stops differently.", BOXES)),
                section("Combine the two reading counters",
                    para("Every distinct swap title can help meet the reading objective. If you have five swaps, for example, 25 of the 27 regular titles would complete the combined target of 30.", BOXES),
                    {"t":"list","track":False,"items":[{"title":"Magazines, Books and Comics","text":"Regular titles and how to recognise duplicate copies","ref":["collectibles","magazine"]}]}),
            ],
            [BOXES, READS],
        ),
    }
    for slug, (name, summary, metrics, sections, sources) in entries.items():
        key = ("collectibles", slug)
        if key not in base_ids:
            raise ValueError(f"Unknown existing reading identity: {key}")
        dossiers.setdefault(key, {
            "key": key[0], "slug": slug, "name": name, "summary": summary,
            "status": "community", "checked": "2026-12-10", "source": sources[0],
            "metrics": metrics, "sections": sections, "sources": sources,
        })


def expand_arcade(record):
    if (record.get("key"), record.get("slug")) != ("activities", "arcade"):
        raise ValueError("Expected the existing arcade and leisure guide")
    new_sections = [
        section("Three home games and one cabinet game",
            para("Use the controller by the TV at home for Tenebrae Lux, Street Trash 3: Dezombifier and Time Jackers Rewind. If the home setup is unavailable in Chapter 2, the guide verifies the console again from Chapter 3, including in free roam after the story.", VIDEO),
            para("Bang For Your Buck is the exception: find a cabinet in the world. The machine outside Bargain World in Port Gellhorn is one confirmed example. Some cabinets play Street Trash instead, so check the marquee before interacting.", VIDEO)),
        section("Playing all four is not the same as beating one",
            para("For the four-game completion counter, launch every title once; you can leave each after it starts. Check Progress › Activities › Games. Stick Fiddler is a different target: finish all levels in one of the four titles.", VIDEO)),
        section("What Rockstar credits",
            para("Rockstar separately credits Steven T. Kearney as Oil Baron in Bang For Your Buck and Vanessa Benoit as Zoe in Street Trash 3: Dezombifier. Bobby Krlic is listed as composer for Tenebrae Lux. The credits title Time Jackers covers roles such as Kala, credited to Ana Isabel Dow.", OFFICIAL)),
        section("Which pool tables count",
            para("Win against five distinct opponents from the seven eligible. A table without a challenger is not a win opportunity, even if it is marked on the map. Start with venues such as Skeeter's, Jacob's Tavern or The Thirsty Wolf, then check Sports › Pool in the Activities menu.", BILLIARDS)),
        section("Mini golf is a separate line",
            para("Play two different mini-golf venues from King Gator Adventure Golf, Frontier Adventure Golf and Dino Golf Challenge. Leaf Links and Mount Hailes are full golf courses; playing them does not advance this mini-golf target.", MINI_GOLF)),
    ]
    titles = {s["title"] for s in record["sections"]}
    record["sections"].extend(s for s in new_sections if s["title"] not in titles)
    urls = {s["url"] for s in record["sources"]}
    record["sources"].extend(s for s in (VIDEO, OFFICIAL, BILLIARDS, MINI_GOLF) if s["url"] not in urls)
