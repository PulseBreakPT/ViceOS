"""Attach reviewed Rockstar media to equivalent map and business records."""
import json
import sys
from pathlib import Path
CREDIT='Image © Rockstar Games'
BASE='/VI/_next/static/media/'
GALLERY='https://www.rockstargames.com/VI/media/screenshots'
KEYS='https://www.rockstargames.com/VI/only-in-leonida/leonida-keys'
PORT='https://www.rockstargames.com/VI/only-in-leonida/port-gellhorn'
CLUB='https://www.rockstargames.com/VI/only-in-leonida/boobie'
BOOBIE='Boobie_Ike_02.0sp9mtc.1cdzs.jpg'
RUSTY='Leonida_Keys_03.0v_3~-9ceyixc.jpg'
STARLET='Port_Gellhorn_01.0fmisvza-5-cq.jpg'
DELIGHTS='Port_Gellhorn_04.0hd-7kzfi51q..jpg'
HOTELS='album-background-desktop.0sxn7hogv.8xn.jpg'
MUSIC='https://www.rockstargames.com/VI/music'
ROWS=[
 ('landmarks','jack-of-hearts-l172',BOOBIE,'The Jack of Hearts sign above Boobie and Dre’Quan.',CLUB),
 ('businesses','jack-of-hearts-nightclub-003',BOOBIE,'Boobie and Dre’Quan outside the Jack of Hearts.',CLUB),
 ('landmarks','starlet-motel-l304',STARLET,'The Starlet Motel on the Port Gellhorn roadside at dusk.',PORT),
 ('landmarks','starlet-motel-sign-l307',STARLET,'The Starlet Motel’s illuminated roadside sign at dusk.',PORT),
 ('landmarks','the-rusty-anchor-l325',RUSTY,'The Rusty Anchor’s veranda and outdoor seating in the Keys.',KEYS),
 ('landmarks','delights-l629',DELIGHTS,'The illuminated Delights Cabaret road sign and storefront.',PORT),
 ('landmarks','ocean-view-hotel-l36',HOTELS,'The pink Ocean View Hotel sign across a rain-soaked Vice City street.',MUSIC),
 ('businesses','ocean-view-hotel-l36',HOTELS,'The pink Ocean View Hotel sign across a rain-soaked Vice City street.',MUSIC),
 ('landmarks','hotel-dixon-l32',HOTELS,'Hotel Dixon’s vertical blue sign on the right, behind the Ocean View Hotel.',MUSIC),
 ('businesses','hotel-dixon-l32',HOTELS,'Hotel Dixon’s vertical blue sign on the right, behind the Ocean View Hotel.',MUSIC),
 ('vehicles','mammoth-dodo','Leonida_Keys_01.0zgz7tveur6y8.jpg','A yellow-and-white Mammoth Dodo seaplane above the Leonida Keys causeway.',KEYS),
]
def apply(stage):
 def read(f):return json.loads((stage/f).read_text())
 def save(f,v):(stage/f).write_text(json.dumps(v,ensure_ascii=False,separators=(',',':'))+'\n')
 if read('meta.json').get('catalogueDistribution')!='gtatown-display-only-v1':raise ValueError('not an independent export')
 r=read('records.json'); search=read('search-index.json')
 cats={k:read(f'catalog/{k}.json') for k in sorted({p[0] for p in ROWS})}
 for kind,slug,url,alt,source in ROWS:
  rec=r[f'{kind}/{slug}']
  row=next((i for i in cats[kind] if i['slug']==slug),None)
  if row is None:
   if slug!='mammoth-dodo' or kind!='vehicles':raise ValueError(slug)
   row={'category':kind,'slug':slug,'name':rec['name'],'status':'community','record':True,'spoiler':False,'order':0,'source':{'name':'Rockstar Games: Leonida Keys screenshot','url':KEYS},'summary':rec.get('summary'),'facets':{},'search':'mammoth dodo seaplane','tags':[],'fields':[],'stats':{},'pin':0}
   cats[kind].append(row)
   search.append({k:v for k,v in row.items() if k!='fields'})
  if row.get('spoiler'):raise ValueError(slug)
  img={'src':BASE+url,'alt':alt,'credit':CREDIT}
  if not rec.get('gallery'):rec['gallery']=[img]
  if not row.get('image'):row.update(image=img['src'],image_caption=CREDIT)
  si=next((x for x in search if x['category']==kind and x['slug']==slug),None)
  if si and not si.get('image'):si.update(image=row['image'],image_caption=CREDIT)
  evidence=[('Rockstar Games: official gallery',GALLERY),('Rockstar Games: location context',source)]
  if slug=='mammoth-dodo':
   evidence.append(('Dodo identification and published comparison','https://thegta.wiki/wiki/dodo-hd-universe/'))
  for label,link in evidence:
   if not any(s.get('url')==link for s in rec.setdefault('sources',[])):rec['sources'].append({'name':label,'url':link})
 for kind,items in cats.items():save(f'catalog/{kind}.json',items)
 meta=read('meta.json');meta['counts']['vehicles']=len(cats['vehicles']);save('meta.json',meta)
 save('records.json',r);save('search-index.json',search)
if __name__=='__main__':apply(Path(sys.argv[1]))
