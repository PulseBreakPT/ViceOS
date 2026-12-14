import registry from "@/lib/ifruitAvatars.json";

export function hasIFruitAvatar(entity) {
  return Boolean(entity?.category === "characters" && !entity.masked &&
    Object.prototype.hasOwnProperty.call(registry.assets, entity.slug) &&
    registry.assets[entity.slug].status === "approved" &&
    registry.assets[entity.slug].file === entity.slug + ".webp");
}

export function IFruitAvatar({ entity, size = 48 }) {
  if (!hasIFruitAvatar(entity)) return null;
  const base = (process.env.PUBLIC_URL || "").replace(/\/$/, "");
  return <img src={base + "/static/ifruit-avatars/" + registry.assets[entity.slug].file}
    width={size} height={size} alt="" aria-hidden="true" loading="lazy"
    decoding="async" style={{ width: size, height: size, borderRadius: "50%", objectFit: "contain", flexShrink: 0 }}
    onError={event => { event.currentTarget.hidden = true; }} data-testid={"ifruit-avatar-" + entity.slug} />;
}

export function IFruitCredit() {
  return <a className="credit" href={registry.source} target="_blank" rel="noopener noreferrer">iFruit avatar source · {registry.sourceCredit}</a>;
}
