import test from "node:test";
import assert from "node:assert/strict";
import { categoryKeys, orderCategoryRecord, isTechnicalSection } from "../src/lib/categoryDetail.mjs";

const record = (...titles) => ({key:"test", sections:titles.map(title => ({title, blocks:[{t:"p", text:title}]}))});
const titles = (r) => r.sections.map(s=>s.title);
test("all catalogue and sheet record groups have a profile", () => {
  for (const key of ["characters","weapons","brands","animals","gangs","locations","landmarks","properties","businesses","shops","clothing","outfits","missions","activities","collectibles","secrets","robberies","cheats","trophies","challenges","guides","radio","news","clothes","accessories","hairstyles","tattoos","makeup","labels","creators","builds","organizations","factions","locations-counties","guides-controls","guides-gear","guides-phone-apps","guides-nightclubs","story-relationships","story-endings","story-epilogues","updates","patches","bugs","fixes","news-rumours","news-community","reviews","sales","records"]) assert.ok(categoryKeys.includes(key), key);
});
test("weapon hierarchy keeps performance visible before acquisition and technical details", () => {
  const r=record("Sources","Specifications","Attachments","How to obtain","Performance","Overview");
  assert.deepEqual(titles(orderCategoryRecord(r,"weapons")),["Overview","Performance","How to obtain","Attachments","Specifications","Sources"]);
  assert.ok(isTechnicalSection(r.sections[1]));
  assert.equal(isTechnicalSection(r.sections[4]),false);
});
test("characters prioritize biography then story before connections", () => {
  const r=record("Documented character connections","Story role","Biography","Sources");
  assert.deepEqual(titles(orderCategoryRecord(r,"characters")),["Biography","Story role","Documented character connections","Sources"]);
});
test("properties prioritize location, acquisition and price", () => {
  const r=record("History","Price","How to buy","Location","Overview");
  assert.deepEqual(titles(orderCategoryRecord(r,"properties")),["Overview","Location","How to buy","Price","History"]);
});
test("patch records prioritize version, fixes and preserve unknown sections", () => {
  const r=record("Other material","Sources","Bug fixes","Release date","Unclassified");
  assert.deepEqual(titles(orderCategoryRecord(r,"patches")),["Release date","Bug fixes","Other material","Unclassified","Sources"]);
});
test("ordering preserves source data, block order and identity, without mutating input", () => {
  const r=record("Unknown one","Overview","Unknown two","References");
  const original=JSON.stringify(r);
  const out=orderCategoryRecord(r,"future-category");
  assert.equal(JSON.stringify(r),original);
  assert.deepEqual(titles(out),["Overview","Unknown one","Unknown two","References"]);
  assert.equal(out.sections[0],r.sections[1]);
  assert.equal(orderCategoryRecord(r,"vehicles"),r);
  assert.equal(orderCategoryRecord(null,"weapons"),null);
});
