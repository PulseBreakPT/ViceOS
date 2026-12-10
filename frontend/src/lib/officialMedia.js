import index from "./officialMedia.generated.json";

const base = (process.env.PUBLIC_URL || "").replace(/\/$/, "");
const root = base + "/static/official-gtavi/";
const marker = "viceos-official:";
export const officialRef = (key) => Object.prototype.hasOwnProperty.call(index, key) ? marker + key : null;
const aliases = {
  gtavi_official_cover_art_landscape: "official_cover_art_landscape",
};
function keyFor(src) {
  if (typeof src !== "string") return null;
  if (src.startsWith(marker)) return src.slice(marker.length);
  let u;
  try { u = new URL(src, "https://www.rockstargames.com"); } catch { return null; }
  if (!["www.rockstargames.com", "rockstargames.com", "media-rockstargames-com.akamaized.net"].includes(u.hostname)) return null;
  if (!/^\/VI\/(?:_next\/static\/media\/|downloads\/)/i.test(u.pathname)) return null;
  const key = u.pathname.split("/").pop().split(".")[0].toLowerCase();
  return /\.mp4$/i.test(u.pathname) ? key : aliases[key] || key;
}
export function localMedia(src, width = 1280) {
  const key = keyFor(src);
  const item = key && Object.prototype.hasOwnProperty.call(index, key) ? index[key] : null;
  if (!item) return null;
  if (item.video && typeof src === "string" && !src.startsWith(marker) && !/\.mp4(?:[?#]|$)/i.test(src)) return null;
  if (item.video) return root + item.video;
  const widths = Object.keys(item.variants).map(Number).sort((a,b) => a-b);
  const selected = widths.find(w => w >= width) || widths[widths.length-1];
  return selected ? root + item.variants[selected] : null;
}
export const officialAssets = Object.values(index);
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
export function entityOfficialGallery(entity) {
  if (!entity || entity.masked) return [];
  const group = entityGroups[entity.category]?.[keyName(entity.slug)] || entityGroups[entity.category]?.[keyName(entity.name)];
  const edition = editionGroups[entity.category]?.[entity.slug];
  if (!group && !edition) return [];
  return officialAssets.filter(a => group ? a.pack === "screenshots" && new RegExp("^" + group + "_[0-9]{2}$").test(a.key) : new RegExp("^" + edition + "_[0-9]{2}$").test(a.key))
    .map(a => ({src: officialRef(a.key), alt: edition ? entity.name + " — official edition configuration" : entity.name, mediaTitle: a.title, credit: edition ? "Rockstar Games — pictured edition configuration" : "Image © Rockstar Games"}));
}
export function mergeOfficialGallery(existing = [], added = []) {
  const seen = new Set();
  return [...existing, ...added].filter(image => {
    const src = typeof image === "string" ? image : image?.src;
    if (!src) return false;
    const k = index[keyFor(src)] ? keyFor(src) : src;
    if (seen.has(k)) return false;
    seen.add(k);
    return true;
  });
}
export function entityOfficialImage(entity) {
  if (!entity || entity.masked) return null;
  // Preserve the approved image; only fill genuine gaps with exact named subjects.
  return entity.image || entityOfficialGallery(entity)[0]?.src || null;
}
const sections = {
  map:"vice_city_01", progress:"jason_and_lucia_16", style:"ultimate_edition_vice_city_style_01",
  garage:"ultimate_edition_grotti_cheetah_01", guides:"jason_and_lucia_robbery_landscape",
  story:"jason_and_lucia_01_landscape", news:"official_cover_art_landscape",
  tools:"jason_and_lucia_02_landscape", play:"vice_city_02", creators:"official_cover_art_landscape",
  account:"leonida_keys_01", site:"official_cover_art_landscape"
};
export function routeOfficialArt(route) {
  if (!route || route.spoiler) return null;
  const path = route.path || "";
  const entity = route.entity;
  const location = Object.keys(entityGroups.locations).find(k => path.split("/").some(part => keyName(part) === k));
  if (location) return officialRef(location + "_01");
  const key = path === "/editions" ? "ultimate_edition_01"
    : entity === "weapons" || path === "/garage/compare/weapons" ? "ultimate_edition_hawk_and_little_morgan_revolvers_01"
    : entity === "outfits" ? "ultimate_edition_vice_city_style_01"
    : entity === "characters" ? "jason_and_lucia_02_landscape"
    : entity === "wildlife" || path === "/guides/wildlife-fieldwork" ? "jason_and_lucia_16"
    : path === "/style/stores" ? "ultimate_edition_stock_305_01"
    : path === "/appearance/hairstyles" || path === "/appearance/makeup" ? "ultimate_edition_saras_salon_01"
    : path === "/appearance/tattoos" ? "ultimate_edition_electric_fang_01"
    : path === "/music" || path.startsWith("/music/") || entity === "radio" ? "the_album_cover_art_landscape"
    : path === "/robberies" || path.startsWith("/robberies/") || path.startsWith("/money") ? "jason_and_lucia_robbery_landscape"
    : sections[route.section];
  return officialRef(key);
}
