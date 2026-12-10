"""Install individually matched first-party GTA VI screenshots; no mirrored assets."""
import json,re,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1] / "backend"))
CREDIT='Image © Rockstar Games'
GALLERY='https://www.rockstargames.com/VI/media/screenshots'
EDITION='https://www.rockstargames.com/VI/add-ons/ultimate-edition'
COMPLETION='https://www.powerpyx.com/gta-6-100-completion-checklist-guide/'
WYMAN='https://www.powerpyx.com/gta-6-find-cars-for-wyman-walkthrough-all-wyman-car-locations'
PREFIX='/VI/_next/static/media/'
GALLERIES={
 'shops/electric-fang-tattoo-tattoo-001':[('ULTIMATE_EDITION_ELECTRIC_FANG_02.0a0h59s0zvhgc.jpg','Lucia sits in the Electric Fang tattoo chair.'),('ULTIMATE_EDITION_ELECTRIC_FANG_03.0wd4urd9xwy5..jpg','Jason sits beneath the Electric Fang signage.')],
 'shops/one-eyed-willie-s-auto-shop-vehicle-mod-shop-015':[('ULTIMATE_EDITION_ONE_EYED_WILLIE_01.0n7-__or5f.b6.jpg','The green custom Canis showcased for One-Eyed Willie’s.')],
 'shops/rideout-customs-vehicle-mod-shop-001':[('ULTIMATE_EDITION_RIDEOUT_CUSTOMS_02.0u9jg4xxbm_yd.jpg','A red interior in the custom car showcased by Rideout Customs.')],
 'shops/sara-s-unisex-salon-haircut-001':[('ULTIMATE_EDITION_SARAS_SALON_02.170lw.lgxdghm.jpg','A close-up of Jason’s hairstyle inside Sara’s.'),('ULTIMATE_EDITION_SARAS_SALON_03.0w1t10_u0yv~b.jpg','Lucia having her nails done at Sara’s.')],
 'clothing/stock-305-clothing-001':[('ULTIMATE_EDITION_STOCK_305_02.0va5ldrhsejht.jpg','Jason beside a wall of spray cans at Stock 305.'),('ULTIMATE_EDITION_STOCK_305_04.0ipze9~3u6eok.jpg','Lucia leaning on the Stock 305 shop counter.')],
 'vehicles/grotti-cheetah-95':[('ULTIMATE_EDITION_GROTTI_CHEETAH_03.0v3_dryhtjarc.jpg','Rear lights and livery on the Ultimate Edition Grotti Cheetah.'),('ULTIMATE_EDITION_GROTTI_CHEETAH_04.0caq_y0_f1rvt.jpg','The Cheetah’s red interior with its driver’s door open.')],
 'vehicles/shitzu-squalo':[('ULTIMATE_EDITION_SQUALO_02.09qplkj.rjnk7.jpg','The Squalo badge on the side of the boat.')],
 'vehicles/vapid-dominator-buggy-67':[('ULTIMATE_EDITION_VAPID_BUGGY_02.0tf15jp~61bkj.jpg','A muddy close-up of the Dominator Buggy’s front.'),('ULTIMATE_EDITION_VAPID_BUGGY_03.0s2rbkg98-0ac.jpg','The Dominator Buggy’s steering wheel and instrument cluster.'),('ULTIMATE_EDITION_VAPID_BUGGY_04.0_29d.bgfvon7.jpg','The Dominator Buggy outside a garage.')],
 'vehicles/vapid-stanier-55':[('VINTAGE_VICE_CITY_PACK_VAPID_STANIER_02.0s2wun4_vzld2.jpg','Jason and Lucia through the Stanier’s windscreen.'),('VINTAGE_VICE_CITY_PACK_VAPID_STANIER_04.0n002i9p87b~q.jpg','The Stanier’s rear fins and lights.')],
}
DOSSIERS={
 'shops/ptt-youngins-illegal-goods-store':('PTT Youngin$ Illegal Goods Store','Ultimate Edition shop','Rockstar lists the PTT Youngin$ shop among the Ultimate Edition bonuses. Its gallery shows the storefront with a gathering outside. The image does not establish when the shop opens or what the player can buy.',[(GALLERY,'Rockstar Games: storefront screenshot'),(EDITION,'Rockstar Games: Ultimate Edition listings')],[('ULTIMATE_EDITION_PTT_STORE_01.0seuocb~7b1-q.jpg','A crowd outside the PTT Youngin$ store in the official Ultimate Edition gallery.')]),
 'activities/classic-car-collection':('Wyman’s Classic Car Collection','Ultimate Edition commission','Wyman’s commission involves locating donor vehicles and helping rebuild a set of classics. The restoration list and the separate Ganado Retro Build are different Ultimate Edition benefits.',[(EDITION,'Rockstar Games: Classic Car Collection'),(WYMAN,'PowerPyx: the restoration walkthrough')],[('ULTIMATE_EDITION_WYMAN_CAR_COLLECTION_01.0swhrm__iu~6b.jpg','Wyman standing in his salvage yard among cars from the restoration collection.')]),
 'activities/arcade':('Video games, pool and mini golf','Leisure activities','Arcade games, pool and mini golf are separate activities in the completion checklist. Rockstar’s official images show Jason and Cal at a pool table and Cal on a mini-golf course.',[(GALLERY,'Rockstar Games: Cal Hampton screenshots'),(COMPLETION,'PowerPyx: completion guide')],[('Cal_Hampton_02.05r2t_mck65fe.jpg','Jason and Cal at a pool table.'),('Cal_Hampton_01.0xlil231_osh4.jpg','Cal Hampton on a mini-golf course.')]),
}

def media(file,alt):return {'src':PREFIX+file,'alt':alt,'credit':CREDIT}
def media_key(s):return s.split('?')[0].rsplit('/',1)[-1]
def add_images(r,items):
    dst=r.setdefault('gallery',[])
    old={media_key(i['src']) for i in dst}
    for path,alt in items:
        if path not in old:dst.append(media(path,alt));old.add(path)
    sources=r.setdefault('sources',[])
    if not any(i.get('url')==GALLERY for i in sources):
        sources.append({'name':'Rockstar Games: official gallery','url':GALLERY})

def apply(stage):
    def read(f):return json.loads((stage/f).read_text())
    def save(f,v):(stage/f).write_text(json.dumps(v,ensure_ascii=False,separators=(',',':'))+'\n')
    m=read('meta.json')
    if m.get('catalogueDistribution')!='gtatown-display-only-v1':raise ValueError('not an independent export')
    records=read('records.json'); search=read('search-index.json'); routes=read('routes.json')
    table={kind:read(f'catalog/{kind}.json') for kind in ('activities','shops')}
    for key,items in GALLERIES.items():
        add_images(records[key],items)
    for key,(title,subtitle,summary,sources,imgs) in DOSSIERS.items():
        kind,slug=key.split('/')
        refs=[{'name':name,'url':url} for url,name in sources]
        status='community' if slug=='arcade' else 'official'
        r=records.setdefault(key,{'key':kind,'slug':slug,'name':title,'summary':summary,'status':status,'checked':'2026-12-09','source':refs[0],'sources':refs,'metrics':[],'sections':[{'title':'Overview','blocks':[{'t':'p','text':summary}]}]})
        add_images(r,imgs)
        row=next((x for x in table[kind] if x['slug']==slug),None)
        if row is None:
            row={'category':kind,'slug':slug,'name':title,'status':status,'spoiler':False,'subtitle':subtitle,'summary':summary,'source':refs[0],'order':50,'facets':{},'pin':0,'tags':[],'fields':[],'stats':{},'search':f'{title} {subtitle}'.lower()}
            table[kind].append(row)
        row['record']=True
        if not row.get('image'):row.update(image=media(*imgs[0])['src'],image_caption=CREDIT)
        idx=next((x for x in search if x['category']==kind and x['slug']==slug),None)
        if idx is None: search.append({k:v for k,v in row.items() if k not in ('fields','extra')})
        else: idx.update(record=True,image=row['image'],image_caption=CREDIT)
    from leisure_guides import expand_arcade
    expand_arcade(records["activities/arcade"])
    for kind,items in table.items():
        m['counts'][kind]=len(items)
        for route in routes['routes']:
            if route.get('entity')==kind and route['path']==f'/{kind}':route['count']=len(items)
        save(f'catalog/{kind}.json',items)
    for name,val in [('records.json',records),('search-index.json',search),('meta.json',m),('routes.json',routes)]:
        save(name,val)

if __name__=='__main__':apply(Path(sys.argv[1]))
