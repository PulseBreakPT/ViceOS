"""Reconcile character and regional gallery leads against Rockstar originals only."""
import json,sys
from pathlib import Path
GALLERY="https://www.rockstargames.com/VI/media/screenshots"
PREFIX="/VI/_next/static/media/"
ITEMS={
 'jason-duval':[
  ('Jason_Duval_07.0ca326xbl~oyh.jpg','Jason looking through a chain-link fence with emergency lights behind him.'),
  ('Jason_Duval_11.019l5gj6~0~0v.jpg','Jason leaning forward on a dark motorcycle at night.'),
  ('Jason_Duval_15.0oze53sounjp2.jpg','Jason raising a barbell on a weight bench.')],
 'lucia-caminos':[
  ('Lucia_Caminos_07.0.c7un8ro7_p2.jpg','Lucia inside a car under green light.'),
  ('Lucia_Caminos_11.0j617-ylicowx.jpg','Lucia in blue and violet light.'),
  ('Lucia_Caminos_12.0saq9ns-~xj03.jpg','Lucia in the front seat of an open-top car.'),
  ('Lucia_Caminos_13.08dd3_zn0g59u.jpg','A close-up of Lucia looking straight ahead.'),
  ('Lucia_Caminos_14.0.6_io7qeozm6.jpg','Lucia under city lights at night.')],
}
# These official screenshots already have a dedicated subject in the cast.
# Keep the unique photograph in that dossier rather than repeating it in a duo
# or another character's gallery.
OWNERS = {
 'Brian_Heder_04.0z3o0t88jw54l.jpg': 'lori-heder',
 'Real_Dimez_01.0djwwboo8-glx.jpg': 'bae-luxe',
 'Real_Dimez_03.02o2si7.op.ye.jpg': 'roxy-rashad',
}
REGIONS = {
 'vice-city': 'Vice City',
 'leonida-keys': 'Leonida Keys',
 'grassrivers': 'Grassrivers',
 'port-gellhorn': 'Port Gellhorn',
 'ambrosia': 'Ambrosia',
 'mount-kalaga': 'Mount Kalaga National Park',
}
CREDIT = 'Image © Rockstar Games'

def key(src):
 return src.split('?')[0].rsplit('/',1)[-1]

def merge_images(images, candidates):
 seen=set()
 result=[]
 for image in [*images,*candidates]:
  src=image.get('src')
  if not src or key(src) in seen:continue
  seen.add(key(src))
  result.append(image)
 return result

def add_reference(record):
 refs=record.setdefault('sources',[])
 if not any(x.get('url')==GALLERY for x in refs):
  refs.append({'name':'Rockstar Games: official screenshots','url':GALLERY})

def apply(stage):
 def read(f):return json.loads((stage/f).read_text())
 def write(f,v):(stage/f).write_text(json.dumps(v,ensure_ascii=False,separators=(',',':'))+'\n')
 if read('meta.json').get('catalogueDistribution')!='gtatown-display-only-v1':raise ValueError('not an independent export')
 chars=read('catalog/characters.json')
 locations=read('catalog/locations.json')
 records=read('records.json')
 search=read('search-index.json')
 official=read('official.json')
 by_slug={c['slug']:c for c in chars}
 # Use the publisher's character gallery, not unverified filenames or resized mirrors.
 candidates={}
 for c in official['characters']:
  candidates[c['slug']]=list(c['images'])
 for slug,images in ITEMS.items():
  candidates.setdefault(slug,[]).extend({'src':PREFIX+filename,'alt':alt,'credit':CREDIT} for filename,alt in images)
 # The source gallery also contains uniquely titled additional official screenshots.
 for img in official['gallery']:
  title=img.get('mediaTitle','')
  for c in official['characters']:
   if title.startswith(c['name']+' ') and title[len(c['name'])+1:].isdigit():
    candidates[c['slug']].append({'src':img['src'],'alt':img.get('alt') or c['name'],'credit':CREDIT})
 for filename,slug in OWNERS.items():
  original=next((x for x in official['gallery'] if key(x['src'])==filename),None)
  if original and slug in by_slug:
   candidates.setdefault(slug,[]).append({'src':original['src'],'alt':original.get('alt') or by_slug[slug]['name'],'credit':CREDIT})
 indexes={(i['category'],i['slug']):i for i in search}
 # Preserve the existing cover order and normalize aliases to the same asset filename.
 for slug,c in by_slug.items():
  if slug not in candidates or c.get('spoiler'):continue
  extra=c.setdefault('extra',{})
  old=extra.get('images',[])
  if c.get('image') and not old:old=[{'src':c['image'],'alt':c['name']}]
  merged=merge_images(old,candidates[slug])
  merged=[x for x in merged if OWNERS.get(key(x['src']),slug)==slug or OWNERS[key(x['src'])] not in by_slug or by_slug[OWNERS[key(x['src'])]].get('spoiler')]
  if not merged:continue
  extra['images']=merged
  extra['portrait_status']='sourced'
  c['image']=merged[0]['src']
  idx=indexes.get(('characters',slug))
  if idx is not None:idx['image']=c['image']
  if 'characters/'+slug in records:add_reference(records['characters/'+slug])
 # Region labels from the two packs resolve to the original first-party gallery.
 for row in locations:
  slug=row['slug']
  if slug not in REGIONS or row.get('spoiler'):continue
  extra=row.setdefault('extra',{})
  prefix=REGIONS[slug]+' '
  imgs=[{'src':x['src'],'alt':x.get('alt') or REGIONS[slug],'credit':CREDIT}
        for x in official['gallery'] if x.get('mediaTitle','').startswith(prefix)
        and x['mediaTitle'][len(prefix):].isdigit()]
  extra['images']=merge_images(extra.get('images',[]),imgs)
  if 'locations/'+slug in records:add_reference(records['locations/'+slug])
 write('catalog/characters.json',chars)
 write('catalog/locations.json',locations)
 write('search-index.json',search)
 write('records.json',records)

if __name__=='__main__':apply(Path(sys.argv[1]))
