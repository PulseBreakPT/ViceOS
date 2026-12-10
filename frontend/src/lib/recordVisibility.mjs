/** View preference only; these editorial sections are still present in static data. */
export function visibleRecordSections(record, showSpoilers = false) {
  const sections = record?.sections || [];
  return showSpoilers === true ? sections : sections.filter(section => !section.spoiler);
}

export function recordForSpoilerPreference(record, showSpoilers = false) {
  if (!Array.isArray(record?.sections) || showSpoilers === true) return record;
  return { ...record, sections: visibleRecordSections(record, false) };
}
