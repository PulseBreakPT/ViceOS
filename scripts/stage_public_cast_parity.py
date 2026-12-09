"""Re-establish existing public character slugs using Rockstar's cast roll."""
import json,sys
from pathlib import Path
CREDITS='https://www.rockstargames.com/VI/credits'
LEADS={
 'abe-gonzalez':('Abraham “Abe” Gonzalez','Nick Pupo','Main cast',True,'Abraham Gonzalez','Abe is the short form of the credited name Abraham Gonzalez.'),
 'aldo-mendez':('Aldo Méndez','Chris McKinney','Law enforcement',True,'Captain Aldo Méndez','The cast roll gives Méndez the rank of captain.'),
 'arnold':('Arnold','Caesar Samayoa','Supporting cast',False,'Arnold','The credited role is Arnold; Rockstar’s cast roll does not give him a surname.'),
 'dunk-porter':('Dunk Porter','Brad Fleischer','Main cast',True,'Dunk','Dunk enters the story during Chapter 2. Rockstar credits him as Dunk; the contact entry in the released game uses Dunk Porter.'),
 'dwnply':('DWNPLY','Denzel Curry','Main cast',False,'DWNPLY','DWNPLY is a credited character and appears as a performer in the game’s music credits. The actor credit is Denzel Curry.'),
 'francisco-delgado':('Francisco “Cisco” Delgado',"Mario D’Leon",'Main cast',True,'Francisco Cisco Delgado','The nickname Cisco in the cast roll belongs to Francisco Delgado; these names refer to the same character.'),
 'giorgio-gallo':('Giorgio Gallo','Sergio Castellitto','Main cast',True,'Giorgio Gallo','Giorgio is credited as a member of the main cast. This page leaves later story context hidden.'),
 'karim':('Karim','Rafi Silver','Main cast',True,'Karim','Rockstar lists Karim by one name in the cast roll.'),
 'kevin-kueh':('Kevin Kueh','Abraham Lim','Main cast',True,'Kevin Kueh','Abraham Lim is credited for Kevin Kueh. The character is listed separately from the other main cast roles.'),
 'kirk':('Kirk','Jim Burke','Supporting cast',False,'Kirk','Rockstar lists Kirk in the full cast, with Jim Burke credited for the performance.'),
 'kordell-grant':('Kordell Grant','Michael Jai White','Main cast',True,'Kordell Grant','Kordell Grant is credited as a main cast character, portrayed by Michael Jai White.'),
 'liz-jackson':('Liz Jackson','Tifané Williams','Main cast',True,'Liz Jackson','Liz Jackson is credited to Tifané Williams in the main cast roll.'),
 'mandy':('Mandy','Lexie Shoaibi','Supporting cast',False,'Mandy','Mandy appears in the full cast credits under one name.'),
 'mia-caminos':('Mia Caminos','Roselyn Sanchez','Main cast',True,'Mia Caminos','Rockstar credits Mia Caminos as a separate role from Lucia Caminos. The listing identifies the performance without disclosing story details.'),
 'nate-bozer':('Nathan “Nate” Bozer','Brendan Sagalow','Main cast',True,'Nathan Nate Bozer','The full name in the credits is Nathan Bozer; Nate is his nickname.'),
 'nicole-park':('Nicole Park','Sierra Katow','Main cast',True,'Nicole Park','Nicole Park appears in the main cast list, separate from the performer’s other credits.'),
 'papa-audacity':('Papa Audacity','Brian Furey','Main cast',True,'Papa Audacity','Papa Audacity is the name Rockstar uses for this role in its main cast credits.'),
 'rafa-de-leon-navarro':('Rafa de León Navarro','Sebastian Montañez','Main cast',True,'Rafa de León Navarro','Rockstar spells the character’s full name Rafa de León Navarro. This entry does not disclose later story relationships.'),
 'sexyy-red':('Sexyy Red','Sexyy Red','Celebrity appearance',False,'Sexyy Red','Rockstar credits Sexyy Red as herself in the full cast. Her music credits are separate from that appearance.'),
 'shirley':('Shirley Baker','Carolee Carmello','Supporting cast',False,'Shirley Baker','Shirley’s surname is given in the full cast as Baker.'),
 'stefanie-gates':('Stefanie Gates','Kimberly S. Fairbanks','Supporting cast',False,'Counselor Stefanie Gates','The cast roll identifies the role as Counselor Stefanie Gates.'),
 'tyrone-russo':('Tyrone Russo','Taylor Novak','Main cast',True,'Tyrone Russo','Tyrone Russo is credited in the main cast, performed by Taylor Novak.'),
 'vicki':('Vicki','Taryn Manning','Main cast',True,'Vicki','Vicki is listed by first name in the main cast; Rockstar credits Taryn Manning.'),
 'yasmani-cabrera':('Yasmani Cabrera','Hiram Delgado','Main cast',True,'Yasmani Cabrera','Yasmani Cabrera is a credited main-cast role played by Hiram Delgado.'),
}
CONTACTS='https://www.powerpyx.com/gta-6-all-contacts/'
JOSE='https://www.gtabase.com/es/gta-6/personajes/jose-bermudez'
def apply(stage):
 def read(f): return json.loads((stage/f).read_text())
 def save(f,v): (stage/f).write_text(json.dumps(v,ensure_ascii=False,separators=(',',':'))+'\n')
 meta=read('meta.json')
 if meta.get('catalogueDistribution')!='gtatown-display-only-v1':raise ValueError('not an independent export')
 chars=read('catalog/characters.json');records=read('records.json');search=read('search-index.json');routes=read('routes.json')
 keys={x['slug'] for x in chars}
 # Restore the public URL; there is one catalogue and dossier entry for Pete.
 if 'pete-wozniak' in keys and 'pilot-pete' not in keys:
  for rows in (chars,search):
   for i in rows:
    if i['category']=='characters' and i['slug']=='pete-wozniak':i.update(slug='pilot-pete',spoiler=True)
  prior=records.pop('characters/pete-wozniak')
  prior.update(slug='pilot-pete',spoiler=True)
  records['characters/pilot-pete']=prior
 entries=[(slug,*data) for slug,data in LEADS.items()]
 entries.append(('jose-bermudez','José Bermúdez',None,'Strangers & Freaks',False,'José Bermúdez','An independently listed Strangers & Freaks character. An official actor credit has not been verified for this role.'))
 for slug,name,actor,role,spoiler,credited,body in entries:
  if slug in keys:continue
  key=f'characters/{slug}'
  status='official' if actor else 'community'
  source={'name':'Rockstar Games cast credits','url':CREDITS} if actor else {'name':'GTABase character entry','url':JOSE}
  sources=[source]
  if slug=='dunk-porter':sources.append({'name':'PowerPyx: game contacts','url':CONTACTS})
  extra={'portrait_status':'pending','aliases':[credited] if credited!=name else []}
  if actor:extra['actor']=actor
  e={'category':'characters','slug':slug,'name':name,'subtitle':role,'summary':body,'status':status,'spoiler':spoiler,'image':None,'tags':[],'facets':{'role':role},'stats':{},'fields':[],'source':source,'extra':extra,'order':30,'pin':0,'record':True,'search':f'{name} {credited} {actor or ""}'.lower()}
  chars.append(e)
  search.append({k:v for k,v in e.items() if k not in ('fields','extra')})
  records[key]={'key':'characters','slug':slug,'name':name,'status':status,'spoiler':spoiler,'checked':'2026-12-09','summary':body,'source':source,'sources':sources,'metrics':[],'sections':[{'title':'Cast credit' if actor else 'Character overview','blocks':[{'t':'p','text':f'{credited} is credited to {actor}.' if actor and slug!='sexyy-red' else ('Rockstar credits Sexyy Red as herself.' if actor else body)}]}]}
 meta['counts']['characters']=len(chars)
 for facet in ('role','region'):
  count={}
  for i in chars:
   val=i.get('facets',{}).get(facet)
   if val:count[val]=count.get(val,0)+1
  meta['facets']['characters'][facet]=count
 for i in routes['routes']:
  if i['path']=='/more/characters':i['count']=len(chars)
 for path,v in [('records.json',records),('catalog/characters.json',chars),('search-index.json',search),('meta.json',meta),('routes.json',routes)]:
  save(path,v)

if __name__=='__main__':apply(Path(sys.argv[1]))
