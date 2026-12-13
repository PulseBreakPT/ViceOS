import { imageIdentity } from "./sssIntelligence.mjs";
import assignments from "./pageBannerAssignments.json";
import cards from "./cardMediaAssignments.json";
import index from "./officialMedia.generated.json";

const base = (process.env.PUBLIC_URL || "").replace(/\/$/, "");
const root = base + "/static/official-gtavi/";
const marker = "viceos-official:";
const bannerMarker = "viceos-banner:";
const cardMarker = "viceos-card:";
const hasItem = key => Object.prototype.hasOwnProperty.call(index, key);
export const officialRef = (key) => hasItem(key) && !index[key].bannerRoute && !index[key].cardMedia ? marker + key : null;
const cardRef = key => hasItem(key) && index[key].cardMedia ? cardMarker + key : null;
export const homeCardArt = slot => cardRef(cards.home[slot]);
const aliases = {
  gtavi_official_cover_art_landscape: "official_cover_art_landscape",
};
function keyFor(src) {
  if (typeof src !== "string") return null;
  if (src.startsWith(marker)) return src.slice(marker.length);
  if (src.startsWith(bannerMarker)) return src.slice(bannerMarker.length);
  if (src.startsWith(cardMarker)) return src.slice(cardMarker.length);
  let u;
  try { u = new URL(src, "https://www.rockstargames.com"); } catch { return null; }
  if (!["www.rockstargames.com", "rockstargames.com", "media-rockstargames-com.akamaized.net"].includes(u.hostname)) return null;
  if (!/^\/VI\/(?:_next\/static\/media\/|downloads\/)/i.test(u.pathname)) return null;
  const key = u.pathname.split("/").pop().split(".")[0].toLowerCase();
  return /\.mp4$/i.test(u.pathname) ? key : aliases[key] || key;
}
function validPlacement(item, src) {
  if (src.startsWith(cardMarker)) return Boolean(item.cardMedia);
  if (src.startsWith(bannerMarker)) return Boolean(item.bannerRoute);
  return !item.bannerRoute && !item.cardMedia;
}
export function localMedia(src, width = 1280) {
  const key = keyFor(src);
  const item = key && Object.prototype.hasOwnProperty.call(index, key) ? index[key] : null;
  if (!item || !validPlacement(item, src)) return null;
  if (item.video && typeof src === "string" && !src.startsWith(marker) && !/\.mp4(?:[?#]|$)/i.test(src)) return null;
  if (item.video) return root + item.video;
  const widths = widthsByKey.get(key) || [];
  const selected = widths.find(w => w >= width) || widths[widths.length-1];
  return selected ? root + item.variants[selected] : null;
}
export const officialAssets = Object.values(index).filter(item => !item.bannerRoute && !item.cardMedia);
const widthsByKey = new Map(Object.values(index).map(item=>[item.key,Object.keys(item.variants||{}).map(Number).sort((a,b)=>a-b)]));
const keyName = (s) => String(s || "").toLowerCase().replace(/[^a-z0-9]+/g, "_").replace(/^_|_$/g, "");
const entityGroups = {
  characters: {jason_duval:"jason_duval", lucia_caminos:"lucia_caminos", cal_hampton:"cal_hampton",
    brian_heder:"brian_heder", boobie_ike:"boobie_ike", drequan_priest:"drequan_priest", raul_bautista:"raul_bautista", real_dimez:"real_dimez"},
  locations: {vice_city:"vice_city", leonida_keys:"leonida_keys", grassrivers:"grassrivers",
    ambrosia:"ambrosia", port_gellhorn:"port_gellhorn", mount_kalaga_national_park:"mount_kalaga_national_park"},
};
const editionGroups = {
  vehicles: {"grotti-cheetah-95":"ultimate_edition_grotti_cheetah", "vapid-dominator-buggy-67":"ultimate_edition_vapid_buggy", "vapid-stanier-55":"vintage_vice_city_pack_vapid_stanier"},
  shops: {"rideout-customs-vehicle-mod-shop-001":"ultimate_edition_rideout_customs", "sara-s-unisex-salon-haircut-001":"ultimate_edition_saras_salon", "electric-fang-tattoo-tattoo-001":"ultimate_edition_electric_fang"},
  clothing: {"stock-305-clothing-001":"ultimate_edition_stock_305"}
};
// Exact names verified against the Rockstar edition descriptions and supplied screenshots.
const reviewedSubjects = {
  vehicles: {
    "dinka-enduro-72": ["ultimate_edition_safehouse_vehicles_02"],
    "crest-kayak": ["ultimate_edition_safehouse_vehicles_03"],
    "shitzu-squalo": ["ultimate_edition_squalo_01","ultimate_edition_squalo_02","ultimate_edition_squalo_03","ultimate_edition_squalo_04"],
    "vapid-ganado-70": ["ultimate_edition_vapid_ganado_retro_build_01"]
  },
  weapons: {
    "jasons-hawk-and-little-morgan": ["ultimate_edition_hawk_and_little_morgan_revolvers_01","ultimate_edition_hawk_and_little_morgan_revolvers_02"],
    "lucias-hawk-and-little-morgan": ["ultimate_edition_hawk_and_little_morgan_revolvers_02"],
    "hawk-and-little-morgan": ["ultimate_edition_hawk_and_little_morgan_revolvers_02"],
    "duval-signature-es9": ["ultimate_edition_weapon_variants_01"],
    "caminos-signature-k17": ["ultimate_edition_weapon_variants_01"],
    "girardi-es9": ["ultimate_edition_weapon_variants_01"],
    "klose-k17": ["ultimate_edition_weapon_variants_01"]
  }
};
export function entityOfficialGallery(entity) {
  if (!entity || entity.masked) return [];
  const group = entityGroups[entity.category]?.[keyName(entity.slug)] || entityGroups[entity.category]?.[keyName(entity.name)];
  const edition = editionGroups[entity.category]?.[entity.slug];
  const reviewed = reviewedSubjects[entity.category]?.[entity.slug];
  if (reviewed) return reviewed.filter(key => officialRef(key)).map(key => ({src: officialRef(key), alt: entity.category === "weapons" ? "Official Ultimate Edition weapon variants; paired image where applicable" : entity.name + " — pictured Ultimate Edition configuration", mediaTitle: entity.category === "weapons" ? "Official edition weapon imagery" : entity.name, credit: "Rockstar Games — pictured edition configuration, not a generic model render"}));
  if (!group && !edition) return [];
  return officialAssets.filter(a => group ? a.pack === "screenshots" && new RegExp("^" + group + "_[0-9]{2}$").test(a.key) : new RegExp("^" + edition + "_[0-9]{2}$").test(a.key))
    .map(a => ({src: officialRef(a.key), alt: edition ? entity.name + " — official edition configuration" : entity.name, mediaTitle: a.title, credit: edition ? "Rockstar Games — pictured edition configuration" : "Image © Rockstar Games"}));
}
export function mergeOfficialGallery(existing = [], added = []) {
  const seen = new Set();
  return [...existing, ...added].filter(image => {
    const src = typeof image === "string" ? image : image?.src;
    if (!src) return false;
    const key = keyFor(src);
    const k = key&&Object.prototype.hasOwnProperty.call(index,key) ? key : imageIdentity(src);
    if (!k || seen.has(k)) return false;
    seen.add(k);
    return true;
  });
}
export function displayableEntityImage(src) {
  return typeof src === "string" && Boolean(localMedia(src, 720) || /^\/?static\/illustrations\/(?:gtadb|gtatown|hq)\/[a-z0-9-]+\.(?:svg|webp)$/.test(src));
}
export function entityCardImage(entity) {
  if (!entity || entity.masked) return null;
  const original = entity.image;
  if (displayableEntityImage(original)) return original;
  const group = cards.entities[entity.category];
  const slug = keyName(entity.slug).replace(/_/g, "-");
  const name = keyName(entity.name).replace(/_/g, "-");
  return cardRef(group?.[slug] || (["characters", "locations"].includes(entity.category) ? group?.[name] : null)) || entityOfficialGallery(entity)[0]?.src || null;
}
export function entityOfficialImage(entity) {
  if (!entity || entity.masked) return null;
  // The card mapping identifies an exact entity, never a generic category.
  // Reuse the same prepared image on that entity's dossier if its original is unavailable.
  return entityCardImage(entity);
}
export function entityDisplayGallery(entity, existing = []) {
  if (!entity || entity.masked) return [];
  const visible = mergeOfficialGallery(existing, entityOfficialGallery(entity))
    .filter(im => displayableEntityImage(typeof im === "string" ? im : im?.src));
  if (visible.length) return visible;
  const src = entityOfficialImage(entity);
  return src ? [{src, alt: entity.name}] : [];
}
// Every registered page has its own editorially selected image, including spoiler-safe pages.
export function routeOfficialArt(route) {
  if (!route || route.spoiler) return null;
  return Object.prototype.hasOwnProperty.call(assignments, route.path) ? officialRef(assignments[route.path]) : null;
}
export function routeBannerArt(route) {
  if (!route || !Object.prototype.hasOwnProperty.call(assignments, route.path)) return null;
  const key = assignments[route.path];
  if (hasItem(key) && index[key].bannerRoute === route.path) return bannerMarker + key;
  return officialRef(key);
}
export function officialSrcSet(src) {
  const key = keyFor(src);
  const item = key && Object.prototype.hasOwnProperty.call(index,key) ? index[key] : null;
  return item?.variants && validPlacement(item, src) ? Object.entries(item.variants).map(([width, file]) => root + file + " " + width + "w").join(", ") : "";
}
