"""Add reviewed Rockstar-hosted media to existing independent ViceOS dossiers."""
import json
import sys
from pathlib import Path

GALLERY = "https://www.rockstargames.com/VI/media/screenshots"
CREDIT = "Image © Rockstar Games"
EVIDENCE = {
    'edition': "https://www.rockstargames.com/VI/add-ons/ultimate-edition",
    'port': "https://www.rockstargames.com/VI/only-in-leonida/port-gellhorn",
    'keys': "https://www.rockstargames.com/VI/only-in-leonida/leonida-keys",
}
ROWS = [
    ('shops', 'rideout-customs-vehicle-mod-shop-001', '/VI/_next/static/media/ULTIMATE_EDITION_RIDEOUT_CUSTOMS_03.0_n4oqh5f_ar4.jpg', 'A yellow custom car raised on a jack inside Rideout Customs.', 'edition'),
    ('shops', 'one-eyed-willie-s-auto-shop-vehicle-mod-shop-015', '/VI/_next/static/media/ULTIMATE_EDITION_ONE_EYED_WILLIE_03.0mhil16bnp3m2.jpg', 'Mechanics work on a green Canis inside One-Eyed Willie’s Mod Shop.', 'edition'),
    ('shops', 'sara-s-unisex-salon-haircut-001', '/VI/_next/static/media/ULTIMATE_EDITION_SARAS_SALON_01.0gn7dwlvcgz17.jpg', 'Jason and Lucia outside Sara’s Unisex Salon.', 'edition'),
    ('shops', 'electric-fang-tattoo-tattoo-001', '/VI/_next/static/media/ULTIMATE_EDITION_ELECTRIC_FANG_01.04tsytu7qp2b-.jpg', 'The red neon Electric Fang Tattoo storefront.', 'edition'),
    ('clothing', 'stock-305-clothing-001', '/VI/_next/static/media/ULTIMATE_EDITION_STOCK_305_03.00wltke54q_n0.jpg', 'The Stock 305 sign above a multicoloured storefront.', 'edition'),
    ('properties', 'jason-s-house-safehouse-001', '/VI/_next/static/media/ULTIMATE_EDITION_SAFEHOUSE_VEHICLES_01.0wv6pw3t-mky3.jpg', 'Jason’s waterfront stilt house with vehicles parked underneath.', 'edition'),
    ('properties', 'starlet-motel-safehouse-003', '/VI/_next/static/media/Port_Gellhorn_01.0fmisvza-5-cq.jpg', 'The Starlet Motel and its illuminated roadside sign at dusk.', 'port'),
    ('businesses', 'the-rusty-anchor-food-and-drink-002', '/VI/_next/static/media/Leonida_Keys_03.0v_3~-9ceyixc.jpg', 'The Rusty Anchor’s veranda and outdoor tables in the Leonida Keys.', 'keys'),
    ('businesses', 'delights-nightclub-002', '/VI/_next/static/media/Port_Gellhorn_04.0hd-7kzfi51q..jpg', 'The pink Delights Cabaret sign and entrance after dark.', 'port'),
    ('animals', 'green-iguana', '/VI/_next/static/media/Leonida_Keys_06.0eapr3hbeyewx.jpg', 'A green iguana on a rock beside the water.', 'keys'),
    ('animals', 'red-lionfish-fish', '/VI/_next/static/media/Leonida_Keys_07.0z9tb69ssp4rq.jpg', 'A red lionfish with fan-like fins in the foreground of an underwater scene.', 'keys'),
]

def apply(data):
    def read(name):
        return json.loads((data / name).read_text())
    def save(name, value):
        (data / name).write_text(json.dumps(value, ensure_ascii=False, separators=(",", ":")) + "\n")
    if read('meta.json').get('catalogueDistribution') != 'gtatown-display-only-v1':
        raise ValueError('This overlay requires the independent display-only staging export.')
    records=read('records.json')
    search=read('search-index.json')
    cats={kind:read(f'catalog/{kind}.json') for kind in sorted({row[0] for row in ROWS})}
    indexes={(row['category'],row['slug']):row for row in search}
    for kind,slug,src,alt,evidence in ROWS:
        matched=[item for item in cats[kind] if item['slug']==slug]
        if len(matched)!=1:
            raise ValueError(f'Expected exactly one {kind}/{slug}; found {len(matched)}')
        card=matched[0]
        if card.get('spoiler'):
            raise ValueError(f'Spoiler review required for {kind}/{slug}')
        if not card.get('image'):
            card.update(image=src,image_caption=CREDIT)
        key=f'{kind}/{slug}'
        if key not in records:
            if slug!='electric-fang-tattoo-tattoo-001':
                raise ValueError(f'Expected an existing dossier for {key}')
            records[key]={'key':kind,'slug':slug,'name':card['name'],'status':'official','checked':'2026-12-09','summary':'Electric Fang is a tattoo parlour listed among the Ultimate Edition additions. Its neon storefront is pictured in Rockstar’s official gallery.','source':{'name':'Rockstar Games','url':EVIDENCE[evidence]},'metrics':[],'sections':[],'sources':[]}
        card['record']=True
        if key in records:
            record=records[key]
            if not record.get('gallery'):
                record['gallery']=[{'src':src,'alt':alt,'credit':CREDIT}]
            for name,url in [('Rockstar Games: official screenshot gallery',GALLERY),('Rockstar Games: context',EVIDENCE[evidence])]:
                sources=record.setdefault('sources',[])
                if not any(item.get('url')==url for item in sources):
                    sources.append({'name':name,'url':url})
        idx=indexes.get((kind,slug))
        if idx is not None:
            idx['record']=True
            if not idx.get('image'):
                idx.update(image=card['image'],image_caption=CREDIT)
    for kind,items in cats.items():
        save(f'catalog/{kind}.json',items)
    save('records.json', records)
    save('search-index.json', search)

if __name__=='__main__':
    apply(Path(sys.argv[1]))
