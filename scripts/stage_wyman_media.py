"""Apply reviewed first-party picture references to the independent ViceOS stage."""
import json
import sys
from pathlib import Path

GALLERY = "https://www.rockstargames.com/VI/media/screenshots"
CREDITS = "https://www.rockstargames.com/VI/credits"
EDITION = "https://www.rockstargames.com/VI/add-ons/ultimate-edition"
GUIDE = "https://www.powerpyx.com/gta-6-find-cars-for-wyman-walkthrough-all-wyman-car-locations"
BASE = "/VI/_next/static/media/ULTIMATE_EDITION_WYMAN_CAR_COLLECTION_"
CREDIT = "Image © Rockstar Games"
W = "Wyman"
CARS = [
    ('axanthic-transgressor', 'Axanthic Transgressor', '02.0_biiqjqkpg2b', 'The turquoise Axanthic Transgressor, with dark side stripes and a tall rear wing.', 'The restored Sirius has dark stripes that follow the shoulder line and a prominent rear wing. This is Wyman’s turquoise restoration, not the unrestored Transgressor that supplies its parts.', 'https://www.gamesradar.com/games/grand-theft-auto/gta-6-transgressor-locations-wyman/'),
    ('survivor-riata', 'Survivor Riata', '03.0~0maq32u-4ai', 'A cream Survivor Riata with orange and red side stripes and mud on its tyres.', 'A cream body, warm side stripes and chunky tyres distinguish this restored ’70 Riata from the other Riata listings. Rockstar’s image shows the truck with mud along its lower doors.', 'https://www.gamesradar.com/games/grand-theft-auto/gta-6-riata-locations-wyman/'),
    ('endurance-mamba-gt', 'Endurance Mamba GT', '04.05ku1csui.4h6', 'The red Endurance Mamba GT with a white racing roundel and the number 36 on its door.', 'The red Endurance build carries a white racing stripe and the number 36. It is the restored Mamba GT from Wyman’s commission, rather than a stock Mamba GT.', 'https://www.gamesradar.com/games/grand-theft-auto/gta-6-mamba-gt-locations-wyman/'),
    ('revival-kit-car', 'Revival Kit Car', '05.0e5.kdb~mrdih', 'The pale green nose, round headlamp and wire wheel of the Revival Kit Car.', 'The Revival is Wyman’s pale-green Reynolds restoration. The gallery close-up shows the round headlamp, wire wheel and badge rather than a whole-car view.', 'https://www.gamesradar.com/games/grand-theft-auto/gta-6-reynolds-locations-wyman/'),
    ('born-free-deviant', 'Born Free Deviant', '06.0ikq3r8wnrayv', 'A close-up of the Born Free Deviant’s stars-and-stripes paint and Deviant badge.', 'Star graphics and broad red-and-white stripes identify the Born Free build. The gallery close-up shows the Deviant script on the side behind the front wheel.', 'https://www.gamesradar.com/games/grand-theft-auto/gta-6-wymans-cars/'),
]

def apply(data):
    def read(file):
        return json.loads((data / file).read_text())
    def save(file, value):
        (data / file).write_text(json.dumps(value, ensure_ascii=False, separators=(',', ':')) + '\n')
    def img(key, alt):
        return {"src": BASE + key + ".jpg", "alt": alt, "credit": CREDIT}
    def source(name, url):
        return {"name": name, "url": url}
    def section(title, text):
        return {"title": title, "blocks":[{"t":"p","text":text}]}
    def append_sources(record, items):
        dest=record.setdefault('sources',[])
        for item in items:
            if not any(x.get('url') == item['url'] for x in dest):
                dest.append(item)
    met = read('meta.json')
    if met.get('catalogueDistribution') != 'gtatown-display-only-v1':
        raise ValueError('This overlay requires the independent display-only staging export.')
    records=read('records.json')
    chars=read('catalog/characters.json')
    vehicles=read('catalog/vehicles.json')
    search=read('search-index.json')
    routes=read('routes.json')
    official=source('Rockstar Games', GALLERY)
    entries = [
        ('characters','wyman',W,img('01.0swhrm__iu~6b','Wyman adjusting his glasses in front of his salvage workshop.'), 'The owner of Wyman’s World Auto Salvage brings Jason and Lucia into Leonida’s classic-car scene. The Ultimate Edition adds a restoration commission built around his yard.', 'Auto salvage and restoration', [section('Biography', 'Wyman is a mechanic and collector associated with Wyman’s World Auto Salvage Co. Rockstar’s screenshot shows him in the yard, with two of his classic cars in the background.'), section('The Classic Car Collection', 'The Ultimate Edition adds a separate restoration commission: find donor cars, send their locations to Wyman and return to the yard for the rebuilt cars. His appearance in the story is not exclusive to the Ultimate Edition.'), section('Cast credit', 'Rockstar credits David Stishan as Wyman.')], [source('Rockstar Games cast credits',CREDITS),source('Rockstar Games: Ultimate Edition content',EDITION),source('PowerPyx: the restoration commission',GUIDE)]),
    ]
    for slug,name,asset,alt,summary,evidence in CARS:
        entries.append(('vehicles',slug,name,img(asset,alt),summary,'Wyman’s Classic Car Collection',[section('An edition-specific restoration',summary)], [source('Rockstar Games: Ultimate Edition content',EDITION),source('GamesRadar+: in-game vehicle identification',evidence),source('PowerPyx: the restoration commission',GUIDE)]))
    for category,slug,name,image,summary,subtitle,sections,sources in entries:
        local=chars if category=='characters' else vehicles
        found=next((x for x in local if x['slug']==slug), None)
        if found is None:
            found={"category":category,"slug":slug,"name":name,"status":"official","record":True,"spoiler":False,"order":0,"source":official,"summary":summary,"subtitle":subtitle,"facets":{},"search": name.lower()+" wyman classic car collection","tags":[],"fields":[],"stats":{},"pin":0}
            if category=='characters':
                found.update(facets={"role":"Main cast","region":"Port Gellhorn"},search="wyman david stishan salvage classic car collection")
            local.append(found)
        if not found.get('image'):
            found.update(image=image['src'],image_caption=CREDIT)
        if category=='characters' and found['image']==image['src']:
            found.setdefault('extra',{}).update(actor='David Stishan',images=[image],portrait_status='sourced',portrait_source=official)
        idx=next((x for x in search if x['category']==category and x['slug']==slug), None)
        if idx is None:
            search.append({k:v for k,v in found.items() if k not in ('fields','extra')})
        elif not idx.get('image'):
            idx.update(image=found['image'],image_caption=CREDIT)
        rec=records.setdefault(f'{category}/{slug}',{'key':category,'slug':slug,'metrics':[],'sections':[],'sources':[]})
        if rec.get('media_only') or 'summary' not in rec:
            rec.pop('media_only',None)
            rec.update(name=name,summary=summary,status='official',checked='2026-12-09',source=official,sections=sections)
        if not rec.get('gallery'):
            rec['gallery']=[image]
        append_sources(rec,[official]+sources)
    met['counts']['characters']=len(chars)
    met['counts']['vehicles']=len(vehicles) # runtime adds the live catalogue without duplicate slugs
    for facet in ('role','region'):
        tally={}
        for item in chars:
            value=item.get('facets',{}).get(facet)
            if value:
                tally[value]=tally.get(value,0)+1
        met['facets']['characters'][facet]=tally
    for route in routes['routes']:
        if route.get('path')=='/more/characters':
            route['count']=len(chars)
    for file,value in [('records.json',records),('catalog/characters.json',chars),('catalog/vehicles.json',vehicles),('search-index.json',search),('meta.json',met),('routes.json',routes)]:
        save(file,value)
if __name__=='__main__':
    apply(Path(sys.argv[1]))
