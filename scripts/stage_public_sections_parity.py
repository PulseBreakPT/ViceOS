"""Rebuild previously populated public paths without copying the old GTA Town rows."""
import json,sys
from pathlib import Path
CWS='https://www.powerpyx.com/gta-6-full-world-map-revealed/'
BANKS='https://www.powerpyx.com/gta-6-all-bank-jobs-locations-bank-vaults/'
EDITION='https://www.rockstargames.com/VI/add-ons/ultimate-edition'
REGIONS='https://www.rockstargames.com/VI/only-in-leonida'
def source(name,url):return dict(name=name,url=url)
PAGES={
 '/locations/counties':('Leonida’s counties and Rockstar’s regional names.',[
 ('The five county labels','The in-game map identifies Mariana, Vice-Dale, Kelly, Leonard and Lummox as counties. These administrative labels are distinct from the places and regions in the official Only in Leonida guide.'),
 ('Vice-Dale and Vice City','Vice City is an urban area; Vice-Dale is the county label used on the game map. Do not treat either name as a synonym for all of Leonida.')],[source('PowerPyx: labels on the released game map',CWS),source('Rockstar Games: Only in Leonida',REGIONS)]),
 '/style/accessories':('Pick accessories in the in-game clothing catalogue without confusing them with full outfits.',[
 ('The 1 Hole Ski Mask','The in-game name is 1 Hole Ski Mask. Suburban’s Masks list includes it for Jason and Lucia, according to a guide that checked the item on PS5. Colours and availability can differ by shop.'),
 ('Stock 305 is a separate shop','Rockstar lists Stock 305 as an Ultimate Edition shop. Its edition-only stock is not evidence that every mask or accessory needs the upgrade.')],[source('How To Video Game: tested accessory listing','https://howtovideogame.com/gta-6-ski-mask/'),source('Rockstar Games: Ultimate Edition listings',EDITION)]),
 '/style/creators':('How ViceOS credits community lookbooks and builds.',[
 ('Creator credit and an original link','An outfit belongs to its creator. ViceOS keeps a submitted look separate from its shared wardrobe components and only shows creator images that can be used here.'),
 ('Recognising the same outfit','Variants of an outfit should keep the original credit. Individual garments, shop stock and edition requirements are separate things; see the Clothing Stores and Outfit pages for those.')],[source('ViceOS outfit directory','#/style/outfits')]),
 '/factions':('Companies, community groups and crews that shape Leonida.',[
 ('Allied Crystal in Ambrosia','Rockstar identifies the Allied Crystal sugar refinery as a major local employer in Ambrosia. The same region profile describes a local biker gang separately; the company and the gang are not interchangeable.'),
 ('Only Raw Records','Rockstar connects Boobie Ike and Dre’Quan Priest through Only Raw Records. Its role as a label is established by the character profiles; that does not make it the name of a gang.')],[source('Rockstar Games: Ambrosia','https://www.rockstargames.com/VI/only-in-leonida/ambrosia'),source('Rockstar Games: characters',REGIONS)]),
 '/news/rumours':('Separate official platform information from reports without confirmation.',[
 ('What is confirmed','Rockstar lists the released game on PlayStation 5 and Xbox Series X|S. Take-Two’s release materials describe the same console launch. A rumour about a build or platform is not an announcement.'),
 ('Where to check before sharing a claim','Use Rockstar Newswire for announcements and Rockstar Support for releases and compatibility. ViceOS does not link to purported leaked builds or treat them as patch notes.')],[source('Rockstar Games: GTA VI','https://www.rockstargames.com/VI'),source('Rockstar Support: platform and edition details','https://support.rockstargames.com/articles/4QfG4FmZCf5W1gS8jy4UVT/grand-theft-auto-vi-platform-editions-and-versions')]),
}
ROWS=[
 ('guides','bank-vault-jobs','Bank Vault Jobs','Story Mode progress','The bank vault activities in GTA VI Story Mode are separate from the small bank jobs. PowerPyx documents the late-story optional mission That’s Where the Money Is… as the introduction to vault jobs. Check the game’s Progress menu rather than counting a story vault automatically.',BANKS),
 ('secrets','alien-lab-bunker-keypad','Alien Lab Bunker Keypad','In-game puzzle','PC Gamer’s playthrough identifies the alien lab door as a symbol puzzle in GTA VI. The marks above the in-game keypad are clues, not a random code or an inventory item. The source guide is the place to check the precise route.', 'https://www.pcgamer.com/games/grand-theft-auto-6/gta-6-alien-ufo-location/'),
 ('secrets','arthur-morgan-s-hat-at-a-yard-sale','Arthur Morgan’s Hat at a Yard Sale','Red Dead Redemption 2 reference','A yard sale in southern Port Gellhorn offers a wearable Genuine Cowboy Hat. It resembles Arthur Morgan’s hat in Red Dead Redemption 2; the item is a visual reference, not a confirmed story crossover.', 'https://www.gamesradar.com/games/grand-theft-auto/gta-6-arthur-morgans-hat/'),
 ('secrets','ghost-ship-at-st-lucia-lighthouse','Ghost Ship at St. Lucia Lighthouse','Paranormal encounter','The lighthouse encounter is connected to the cursed-knife storyline. Gameplay documentation describes a sequence involving the lighthouse and the water nearby. The apparition is an in-game encounter, not a repeatable world spawn confirmed at every hour.', 'https://gtaculture.com/guides/gta-6-ghosts-paranormal'),
 ('secrets','paul-walker-car-green-eclipse-tribute-maibatsu-97-penumbra-ff','Green Eclipse Tribute','Vehicle Easter egg','The green Maibatsu Penumbra FF resembles the Mitsubishi Eclipse from the original Fast & Furious film. GamesRadar documents the in-game car and its appearance. The film resemblance is an editorial comparison, not a licensing or performance claim.', 'https://www.gamesradar.com/games/grand-theft-auto/gta-6-paul-walker-fast-and-furious-car/'),
 ('secrets','vice-city-2002-portal-lifeispassingmeby','Vice City 2002 Portal','Classic Vice City reference','A documented Easter egg uses the old Vice City phrase LIFEISPASSINGMEBY as a clue in GTA VI. The throwback is unlocked through a puzzle in the new game; entering the old cheat alone is not the trigger.', 'https://beebom.com/gta-6-old-vice-city-portal-easter-egg/'),
]
def apply(stage):
 def read(f):return json.loads((stage/f).read_text())
 def save(f,v):(stage/f).write_text(json.dumps(v,ensure_ascii=False,separators=(',',':'))+'\n')
 meta=read('meta.json')
 if meta.get('catalogueDistribution')!='gtatown-display-only-v1':raise ValueError('not an independent export')
 pages=read('pages.json');routes=read('routes.json');search=read('search-index.json');records=read('records.json')
 tab={kind:read(f'catalog/{kind}.json') for kind in ('guides','secrets')}
 for path,(summary,sections,refs) in PAGES.items():
  status='official' if path in ('/factions','/news/rumours') else 'community'
  pages[path].update(summary=summary,status=status,updated='2026-12-09',sections=[dict(heading=h,status=status,body=[t]) for h,t in sections],sources=refs)
  next(r for r in routes['routes'] if r['path']==path)['status']='editorial'
 for kind,slug,name,subtitle,summary,url in ROWS:
  key=kind+'/'+slug
  src=source('Independent gameplay documentation',url)
  if not any(i['slug']==slug for i in tab[kind]):
   e={'category':kind,'slug':slug,'name':name,'subtitle':subtitle,'summary':summary,'status':'community','record':True,'spoiler':kind=='secrets','image':None,'tags':[],'facets':{},'stats':{},'fields':[],'source':src,'order':75,'pin':0,'search':f'{name} {subtitle}'.lower()}
   if kind=='secrets':e['facets']['collection']='Guides & other secrets'
   tab[kind].append(e)
   search.append({k:v for k,v in e.items() if k!='fields'})
  records.setdefault(key,{'key':kind,'slug':slug,'name':name,'summary':summary,'status':'community','spoiler':kind=='secrets','checked':'2026-12-09','source':src,'sources':[src],'metrics':[],'sections':[{'title':'Game context','blocks':[{'t':'p','text':summary}]}]})
 for kind,items in tab.items():
  meta['counts'][kind]=len(items)
  if kind=='secrets':
   from collections import Counter
   meta['facets'][kind]['collection']=dict(Counter(i['facets']['collection'] for i in items))
  for route in routes['routes']:
   if route.get('entity')==kind and route.get('path')==f'/{kind}':route['count']=len(items)
  save(f'catalog/{kind}.json',items)
 for file,value in [('pages.json',pages),('records.json',records),('search-index.json',search),('meta.json',meta),('routes.json',routes)]:
  save(file,value)
if __name__=='__main__':apply(Path(sys.argv[1]))
