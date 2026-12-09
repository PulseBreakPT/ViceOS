"""Add original profiles for reviewed cast entries absent from the ViceOS stage."""
import json,re,sys,unicodedata
from pathlib import Path
CREDITS = "https://www.rockstargames.com/VI/credits"
CONTACTS = "https://www.powerpyx.com/gta-6-all-contacts/"
LOOK = "https://www.rockstargames.com/VI/an-extended-look"
# Canonical title, aliases, confirmed casting, spoiler flag, and independently reviewed gameplay context.
CAST = [
 ("lori-heder","Lori Heder",("Lori",),"Orlagh Cassidy",False,"Leonida Keys","Lori and Brian Heder run their operation out of the family boatyard in the Keys.","Rockstar introduces Lori through Brian’s profile, where she is identified as his wife and as part of the boatyard operation. The game also gives her a named meeting with Brian in the story.","https://www.rockstargames.com/VI/only-in-leonida/brian","https://www.powerpyx.com/gta-6-meet-the-heders-walkthrough/"),
 ("donnie-carter","Donnie Carter",("Donnie",),"Brad Carter",False,"Leonida Keys","Donnie is a seaplane pilot in Jason’s early circle.","Donnie appears early in Gone Fishing. The in-game contacts list gives his surname as Carter; Rockstar’s cast roll shortens the role to Donnie.","https://www.powerpyx.com/gta-6-donnie-carter-character/",CONTACTS),
 ("kenton-rees","Kenton Rees",("Kenton",),"Machel Montano",False,"Leonida Keys","Kenton connects the story to a series of shipwreck dives.","Island Dreams introduces Kenton. His diving requests come in sets: returning to him after a completed set opens further targets. The shipwreck requirements belong to the completion checklist, not the main story.","https://www.powerpyx.com/gta-6-kenton-rees-character/",CONTACTS),
 ("moses-watkins","Moses Watkins",("Moses","Mo Watkins","Moses Mo Watkins"),"Aaron Morton",False,"Port Gellhorn","Moses is a Port Gellhorn automotive contact.","The story introduces Moses through a vehicle delivery in Chapter 2. His shop anchors a recurring set of vehicle-related jobs in Port Gellhorn.","https://www.powerpyx.com/gta-6-all-contacts/","https://www.powerpyx.com/gta-6-full-walkthrough-all-missions"),
 ("pete-wozniak","Pete Wozniak",("Pilot Pete",),"Carl Palmer",False,"","Pete Wozniak is the pilot called Pilot Pete in Rockstar’s credits.","Pete’s early appearances tie him to flying in Leonida, and he later has his own Strangers and Freaks missions. The credits list Pilot Pete; his full name is documented in the released game.","https://www.powerpyx.com/gta-6-pete-wozniak-pilot-pete-character/",CONTACTS),
 ("yago-jimenez","Yago Jiménez",("Yago",),"Victor Almanzar",False,"","Yago is a street racer who asks Jason for help improving his driving.","Yago appears in Chapter 3’s optional racing storyline. The race leads to Bumper to Bumper, where Jason takes him along as part of a driving lesson.","https://www.powerpyx.com/gta-6-yago-character/","https://www.powerpyx.com/gta-6-full-walkthrough-all-missions"),
 ("mattia-tauro","Mattia Tauro",("Mattia",),"Massi Pregoni",True,"Leonida Keys","Mattia enters Jason and Lucia’s story through a meeting in the Leonida Keys.","Mattia first appears at the Rusty Anchor with Kat. Day Release brings the two of them back into the story. The credited spelling is Tauro.","https://www.powerpyx.com/gta-6-mattia-tauro-character/","https://www.powerpyx.com/gta-6-full-walkthrough-all-missions"),
 ("randy-kozlov","Randy Kozlov",("Randy",),"Serge Didenko",True,"","Randy is an automotive contact introduced through Raul Bautista.","Lucia first meets Randy during Car Service, a job for Raul. Randy later offers his own series of optional vehicle jobs; the in-game contact list identifies him by his full name.","https://www.powerpyx.com/gta-6-randy-kozlov-character/","https://www.powerpyx.com/gta-6-full-walkthrough-all-missions"),
 ("petra-navarro","Petra Navarro",("Petra",),"Elaine Del Valle",True,"","Petra Navarro appears in the Megamundo storyline.","Rockstar introduces Petra in An Extended Look, and the released game places her in Party Hard. The credits identify her as Petra Navarro. This profile leaves later revelations out.","https://www.powerpyx.com/gta-6-petra-character/",LOOK),
 ("valentina","Valentina",(),"Josephine Phoenix",True,"","Valentina handles money for Raul’s crew in the story.","The in-game introduction is during Credit Check. Valentina later gives Jason and Lucia a job of her own. Rockstar credits her by her first name only.","https://www.powerpyx.com/gta-6-valentina-character/","https://www.powerpyx.com/gta-6-full-walkthrough-all-missions"),
]

def norm(s):
    return re.sub(r"[^a-z0-9]", "", unicodedata.normalize("NFKD", s).encode("ascii","ignore").decode().lower())

def apply(stage):
    def read(f): return json.loads((stage/f).read_text())
    def save(f,v): (stage/f).write_text(json.dumps(v,ensure_ascii=False,separators=(',',':'))+'\n')
    m=read("meta.json")
    if m.get("catalogueDistribution")!="gtatown-display-only-v1":
        raise ValueError("This overlay expects the independent export.")
    chars=read("catalog/characters.json"); search=read("search-index.json")
    records=read("records.json"); routes=read("routes.json")
    def names(row):
        return {norm(row["name"]),norm(row["slug"]),*(norm(v) for v in row.get("extra",{}).get("aliases",[]))}
    used=set().union(*(names(row) for row in chars))
    searchkeys={(row['category'],row['slug']) for row in search}
    added=[]
    for slug,name,aliases,actor,spoiler,region,summary,body,evidence,context in CAST:
        expected={norm(slug),norm(name),*(norm(a) for a in aliases)}
        key=f"characters/{slug}"
        if expected&used or key in records or ('characters',slug) in searchkeys:
            continue
        official={'name':'Rockstar Games cast credits','url':CREDITS}
        src=[official,{'name':'Biography and role evidence','url':evidence}]
        if context!=evidence: src.append({'name':'Additional story context','url':context})
        entity={'category':'characters','slug':slug,'name':name,'subtitle':'Main cast','summary':summary,'status':'official','spoiler':spoiler,'image':None,'tags':[],'facets':{'role':'Main cast',**({'region':region} if region else {})},'fields':[],'stats':{},'source':official,'order':30,'extra':{'actor':actor,'aliases':list(aliases),'portrait_status':'pending'},'record':True,'pin':0,'search':f'{name} {" ".join(aliases)} {actor}'.lower()}
        chars.append(entity)
        search.append({k:v for k,v in entity.items() if k not in ('fields','extra')})
        records[key]={'key':'characters','slug':slug,'name':name,'status':'official','spoiler':spoiler,'checked':'2026-12-09','summary':summary,'source':official,'sources':src,'metrics':[],'sections':[{'title':'Biography','blocks':[{'t':'p','text':body}]},{'title':'Cast credit','blocks':[{'t':'p','text':f'Rockstar credits {actor} in this role.'}]}]}
        used|=expected
        added.append(slug)
    if not added:return added
    m['counts']['characters']=len(chars)
    for facet in ('role','region'):
        total={}
        for row in chars:
            value=row.get('facets',{}).get(facet)
            if value:total[value]=total.get(value,0)+1
        m['facets']['characters'][facet]=total
    for route in routes['routes']:
        if route['path']=='/more/characters':route['count']=len(chars)
    for f,v in [('records.json',records),('catalog/characters.json',chars),('search-index.json',search),('meta.json',m),('routes.json',routes)]:
        save(f,v)
    return added

if __name__=="__main__":
    print(json.dumps(apply(Path(sys.argv[1]))))
