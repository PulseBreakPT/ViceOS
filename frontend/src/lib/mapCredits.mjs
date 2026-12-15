export function mapCreditMetadata(pin) {
  const mapLicense = pin?.attribution?.licence_url || pin?.source?.licence_url;
  const referenceLicense = pin?.reference_source?.licence_url;
  const distinct = Boolean(mapLicense && referenceLicense && mapLicense !== referenceLicense);
  const links = [];
  if (mapLicense) links.push({ url: mapLicense, label: distinct ? "Map data license" : "License" });
  if (referenceLicense && referenceLicense !== mapLicense) {
    links.push({ url: referenceLicense, label: distinct ? "Reference license" : "License" });
  }
  const adaptation = [
    pin?.attribution?.adaptation || pin?.source?.adaptation,
    pin?.reference_source?.adaptation,
  ].filter(Boolean);
  return { links, adaptation: [...new Set(adaptation)] };
}
