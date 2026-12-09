"""Apply a fresh, reviewed widget audit to an independent staging export.

Usage: python scripts/stage_reviewed_vehicle_widgets.py STAGING_DATA REVIEW_NDJSON [LOCAL_LIVE_VEHICLES_JSON]
Input audits remain local and should not be deployed. This writes source links, never photos.
"""
from pathlib import Path
import json,re,unicodedata,sys
folder=Path(sys.argv[1])
p=folder/'records.json'
r=json.loads(p.read_text())
live = {}
if len(sys.argv) > 3:
 snapshot=json.loads(Path(sys.argv[3]).read_text())
 assert snapshot['count']==len(snapshot['entries'])
 live={row['slug']:row for row in snapshot['entries']}
meta=json.loads((folder/'meta.json').read_text())
assert meta['catalogueDistribution']=='gtatown-display-only-v1'
def norm(v):return unicodedata.normalize("NFKC",v).casefold().replace("’","'").replace("−","-").replace("‑","-").strip()
approved=set()
for line in Path(sys.argv[2]).read_text().splitlines():
 if not line.strip():continue
 for slug,row in json.loads(line).items():
  if not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,179}",slug):
   continue
  if row["status"]=="verified" and row.get("url")=="https://gtatown.com/embed/w/vehicle/"+slug:approved.add(slug)
  elif row.get('alt') and row.get('expected'):
   for alt,path in zip(row['alt'],row['images']):
    if norm(alt).removesuffix(' in gta 6')==norm(row['expected']) and re.fullmatch(re.escape(slug)+r'(?:-[0-9]+)?\.(?:webp|avif|png|jpe?g)',path.split('/')[-1],re.I):approved.add(slug)
native={e['slug'] for e in json.loads((folder/'catalog/vehicles.json').read_text()) if e.get('image')}
added=[]; promoted=[]; media_only=[]
for slug in sorted(approved-native):
 key='vehicles/'+slug
 if live and (slug not in live or live[slug].get('spoiler') is not False):continue
 if key not in r:
  if not live:continue
  # The live catalogue already supplies the identity, name and fields.
  # This is just an image reference, not a second vehicle or an article.
  r[key]={"key":"vehicles","slug":slug,"media_only":True,"status":"community","sections":[],"metrics":[],"sources":[]}
  media_only.append(slug)
 if r[key].get('gallery'):continue
 url='https://gtatown.com/embed/w/vehicle/'+slug
 sources=r[key].setdefault('sources',[])
 if any(s.get('url')==url and s.get('name')=='Vehicle photo on GTA Town' for s in sources):continue
 if any(s.get('url')==url and s.get('name')=='GTA Town vehicle reference' for s in sources):promoted.append(slug)
 r[key]['sources']=[s for s in sources if s.get('url')!=url]+[{'name':'Vehicle photo on GTA Town','url':url}]
 added.append(slug)
after={d['slug'] for key,d in r.items() if key.startswith('vehicles/') and any(s['name']=='Vehicle photo on GTA Town' for s in d.get('sources',[]))}
assert not native & after
p.write_text(json.dumps(r,ensure_ascii=False,separators=(',',':'),allow_nan=False))
print(json.dumps({'added':len(added),'promoted':len(promoted),'after':len(after),'native':len(native),'slug_sample':added[:8],'media_only_sample':media_only[:8],'media_only':len(media_only)}))

