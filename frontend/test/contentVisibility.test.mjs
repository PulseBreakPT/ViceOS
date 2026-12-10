import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";

const source = path => readFileSync(new URL("../src/" + path, import.meta.url), "utf8");
const css = source("index.css");
const effects = source("lib/fx.js");
const app = source("App.css");
const layout = source("components/layout/Layout.jsx");
const theme = source("leonida.css");

test("pending scroll reveals remain fully visible without an observer callback", () => {
  const pending = css.match(/^\[data-rv\]\s*\{([^}]+)\}/m)?.[1];
  assert.ok(pending);
  assert.match(pending, /opacity:\s*1\s*;/);
  assert.doesNotMatch(pending, /(?:visibility:\s*hidden|display:\s*none|scale:|translate:)/);
  assert.doesNotMatch(effects, /dataset\.rv\s*=\s*["']{2}/);
  assert.match(effects, /typeof IntersectionObserver !== "function"/);
});
test("editorial and heading animations do not fade or mask readable text", () => {
  for (const name of ["rise", "title-in", "readable-enter"]) {
    const animation = css.match(new RegExp("@keyframes " + name + " \\{[^\\n]+"))?.[0];
    assert.ok(animation);
    assert.doesNotMatch(animation, /opacity|blur|visibility/);
  }
  assert.doesNotMatch(app, /head > h1\.split\s*\{\s*animation-name:\s*fade-in/);
  assert.doesNotMatch(layout, /(?:initial|exit)=\{\{\s*opacity:\s*0\b/);
});
test("slug headers do not paint decorative veils across editorial content", () => {
  assert.match(theme, /\.head\.page-head:not\(\.official-media-head\)::before\s*\{\s*content:\s*none/);
  assert.match(theme, /#main \.body\.soft, #main \.prose p, #main \[data-testid="detail-lead"\]\s*\{\s*color:\s*var\(--t-100\)/);
  assert.match(theme, /#main \.sec-head h2\s*\{\s*color:\s*var\(--t-100\)/);
});
