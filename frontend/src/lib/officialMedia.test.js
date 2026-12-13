import { entityOfficialGallery, entityOfficialImage, entityCardImage, entityDisplayGallery, localMedia, mergeOfficialGallery, officialRef, routeOfficialArt, routeBannerArt } from "./officialMedia";

jest.mock("./officialMedia.generated.json", () => {
  const shot = (key, pack = "screenshots") => ({key, pack, title: key, variants: {"480": key + "-480.webp", "960": key + "-960.webp"}});
  return {
    ultimate_edition_weapon_variants_01: shot("ultimate_edition_weapon_variants_01", "ultimate-edition"),
    ultimate_edition_safehouse_vehicles_02: shot("ultimate_edition_safehouse_vehicles_02", "ultimate-edition"),
    jason_and_lucia_20: shot("jason_and_lucia_20"),
    leonida_map_poster: shot("leonida_map_poster", "artwork-wallpapers"),
    jason_and_lucia_03: shot("jason_and_lucia_03"),
    vice_city_27: shot("vice_city_27"),
    jason_duval_03: {...shot("jason_duval_03"), cardMedia: true, bannerRoute: "/another-route"},
    cal_hampton_portrait: {...shot("cal_hampton_portrait", "artwork-wallpapers"), cardMedia: true},
    jason_duval_01: shot("jason_duval_01"),
    jason_duval_02: shot("jason_duval_02"),
    vice_city_01: shot("vice_city_01"),
    ultimate_edition_grotti_cheetah_01: shot("ultimate_edition_grotti_cheetah_01", "ultimate-edition"),
    official_cover_art_landscape: shot("official_cover_art_landscape", "artwork-wallpapers"),
    gtavi_official_cover_art_landscape: {key:"gtavi_official_cover_art_landscape", pack:"videos", video:"gtavi_official_cover_art_landscape.mp4"}
  };
});

test("maps only exact official image names to responsive local variants", () => {
  const original = "/VI/_next/static/media/Jason_Duval_01.abc.123.jpg";
  expect(localMedia(original, 360)).toMatch(/jason_duval_01-480\.webp$/);
  expect(localMedia(original, 720)).toMatch(/jason_duval_01-960\.webp$/);
  expect(localMedia("https://example.com/VI/_next/static/media/Jason_Duval_01.jpg")).toBeNull();
  expect(localMedia("/VI/_next/static/media/Jason_Duval_03.jpg")).toBeNull();
});
test("distinguishes official cover artwork and video sharing the same stem", () => {
  expect(localMedia("/VI/_next/static/media/GTAVI_Official_Cover_Art_Landscape.abc.jpg")).toMatch(/official_cover_art_landscape-960\.webp$/);
  expect(localMedia("https://media-rockstargames-com.akamaized.net/VI/downloads/videos/GTAVI_Official_Cover_Art_Landscape.mp4")).toMatch(/gtavi_official_cover_art_landscape\.mp4$/);
});
test("uses only the subject's own named gallery and preserves verified existing media", () => {
  const entity = {category:"characters",slug:"jason-duval",name:"Jason Duval"};
  expect(entityOfficialGallery(entity)).toHaveLength(2);
  expect(entityOfficialGallery({...entity,masked:true})).toHaveLength(0);
  expect(entityOfficialImage({...entity,image:"/VI/_next/static/media/Jason_Duval_02.jpg"})).toBe("/VI/_next/static/media/Jason_Duval_02.jpg");
  expect(entityOfficialGallery({...entity,category:"vehicles"})).toHaveLength(0);
  expect(entityOfficialGallery({category:"vehicles",slug:"grotti-cheetah-95",name:"Cheetah"})).toHaveLength(1);
  expect(entityOfficialGallery({category:"vehicles",slug:"grotti-cheetah",name:"Cheetah"})).toHaveLength(0);
});
test("deduplicates equivalent official URLs without losing existing caption", () => {
  const a = {src:"/VI/_next/static/media/Jason_Duval_01.hash.jpg",caption:"Verified caption"};
  const b = {src:officialRef("jason_duval_01")};
  expect(mergeOfficialGallery([a],[b])).toEqual([a]);
});
test("avoids spoiler backdrops and selects the named region", () => {
  expect(routeOfficialArt({path:"/locations",section:"map"})).toBe(officialRef("vice_city_27"));
  expect(routeOfficialArt({path:"/locations/vice-city",section:"map",spoiler:true})).toBeNull();
});

test("registered routes always receive safe artwork and use the original vehicle banner", () => {
  expect(routeBannerArt({path:"/garage/vehicles",section:"garage",entity:"vehicles"})).toBe(officialRef("jason_and_lucia_20"));
  expect(routeBannerArt({path:"/map",section:"map"})).toBe(officialRef("leonida_map_poster"));
  expect(routeBannerArt({path:"/story/endings",section:"story",spoiler:true})).toBe(officialRef("jason_and_lucia_03"));
  expect(routeBannerArt({path:"/unknown-registered-page",section:"new"})).toBeNull();
});
test("verified vehicles and paired weapon variants use only identified images", () => {
  expect(entityOfficialImage({category:"vehicles",slug:"dinka-enduro-72"})).toBe(officialRef("ultimate_edition_safehouse_vehicles_02"));
  expect(entityOfficialGallery({category:"weapons",slug:"duval-signature-es9"})[0].alt).toMatch(/variants/);
  expect(entityOfficialGallery({category:"weapons",slug:"unrelated"})).toEqual([]);
  expect(entityOfficialGallery({category:"weapons",slug:"duval-signature-es9",masked:true})).toEqual([]);
});


test("reuses exact prepared card art on its own dossier when old sources are unavailable", () => {
  const entity = {category:"characters",slug:"cal-hampton",name:"Cal Hampton",image:"/VI/_next/static/media/Cal_Hampton_99.jpg"};
  expect(entityCardImage(entity)).toBe("viceos-card:cal_hampton_portrait");
  expect(entityOfficialImage(entity)).toBe(entityCardImage(entity));
  expect(entityDisplayGallery(entity,[{src:entity.image}])).toEqual([{src:entityCardImage(entity),alt:"Cal Hampton"}]);
  expect(entityDisplayGallery({...entity,masked:true})).toEqual([]);
  expect(entityOfficialImage({category:"radio",slug:"unknown",image:"https://example.com/image.jpg"})).toBeNull();
});
test("filters unavailable gallery images before selecting the lead", () => {
  const entity = {category:"characters",slug:"jason-duval",name:"Jason Duval"};
  const gallery = entityDisplayGallery(entity,[{src:"https://example.com/missing.jpg"},{src:"/VI/_next/static/media/Jason_Duval_02.jpg",alt:"Verified lead"}]);
  expect(gallery[0].alt).toBe("Verified lead");
  expect(gallery).toHaveLength(2);
});
