const remote = "https://gtatown.com/embed/w/vehicle/";
export function reviewedPhotoWidget(entity, record) {
  if (entity?.category !== "vehicles" || entity.masked || entity.spoiler || entity.image || record?.gallery?.length
    || typeof entity.slug !== "string" || !/^[a-z0-9][a-z0-9-]{0,179}$/.test(entity.slug)) return null;
  if (record?.key !== "vehicles" || record.slug !== entity.slug || !Array.isArray(record.sources)) return null;
  const exact = remote + entity.slug;
  return record.sources.some(s=>s?.name==="Vehicle photo on GTA Town" && s.url===exact) ? exact : null;
}
