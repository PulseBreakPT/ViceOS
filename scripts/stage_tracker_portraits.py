"""Append visual matches from GTA 6 Tracker using Rockstar originals, not mirror files."""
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
def apply(stage):
 def read(f):return json.loads((stage/f).read_text())
 def write(f,v):(stage/f).write_text(json.dumps(v,ensure_ascii=False,separators=(',',':'))+'\n')
 if read('meta.json').get('catalogueDistribution')!='gtatown-display-only-v1':raise ValueError('not an independent export')
 chars=read('catalog/characters.json')
 records=read('records.json')
 def key(src):return src.split('?')[0].rsplit('/',1)[-1]
 existing={key(img['src']) for c in chars for img in c.get('extra',{}).get('images',[]) if img.get('src')}
 for slug,images in ITEMS.items():
  c=next(row for row in chars if row['slug']==slug)
  dst=c.setdefault('extra',{}).setdefault('images',[])
  if c.get('spoiler'):raise ValueError(slug)
  for filename,alt in images:
   if filename in existing:continue
   dst.append({'src':PREFIX+filename,'alt':alt,'credit':'Image © Rockstar Games'})
   existing.add(filename)
  r=records['characters/'+slug]
  refs=r.setdefault('sources',[])
  if not any(x.get('url')==GALLERY for x in refs):
   refs.append({'name':'Rockstar Games: official character screenshots','url':GALLERY})
 write('catalog/characters.json',chars);write('records.json',records)
if __name__=='__main__':apply(Path(sys.argv[1]))
