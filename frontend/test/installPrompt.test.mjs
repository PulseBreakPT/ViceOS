import test from "node:test";
import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import { createInstallController, isAppleMobile, promotionMode } from "../src/lib/installPrompt.mjs";

const surface = ({ userAgent = "Chrome", secure = true, embedded = false, standalone = false } = {}) => {
  const events = new Map(), mq = { matches: standalone, addEventListener(_, cb) { this.change = cb; } };
  const host = { isSecureContext: secure, navigator: { userAgent },
    addEventListener(type, cb) { events.set(type, cb); }, matchMedia: () => mq };
  host.top = embedded ? {} : host;
  const controller = createInstallController(host);
  return { controller, emit: (name, event) => events.get(name)?.(event), mq };
};
const prompt = (outcome) => {
  const event = { preventDefault() { this.prevented = true; }, async prompt() { this.calls = (this.calls || 0) + 1; return { outcome }; } };
  return event;
};

test("a real native prompt is captured and invoked once per event", async () => {
  const { controller, emit } = surface();
  const native = prompt("accepted");
  assert.equal(controller.snapshot().native, false);
  assert.equal(await controller.install(), "unavailable");
  emit("beforeinstallprompt", native);
  assert.equal(native.prevented, true);
  assert.equal(controller.snapshot().native, true);
  assert.equal(await controller.install(), "accepted");
  assert.equal(await controller.install(), "unavailable");
  assert.equal(native.calls, 1);
  assert.equal(controller.snapshot().standalone, true);
});

test("dismissing the native prompt does not retry and keeps the browser in control", async () => {
  const { controller, emit } = surface();
  const native = prompt("dismissed");
  native.prompt = async () => undefined;
  native.userChoice = Promise.resolve({ outcome: "dismissed" });
  emit("beforeinstallprompt", native);
  assert.equal(await controller.install(), "dismissed");
  assert.equal(controller.snapshot().standalone, false);
  assert.equal(controller.snapshot().native, false);
  assert.equal(await controller.install(), "unavailable");
  emit("appinstalled");
  assert.equal(controller.snapshot().standalone, true);
});

test("a concurrent press is ignored and standalone mode responds to display changes", async () => {
  const { controller, emit, mq } = surface();
  let resolve;
  emit("beforeinstallprompt", { preventDefault() {}, prompt: () => new Promise(callback => { resolve = callback; }) });
  const result = controller.install();
  assert.equal(controller.snapshot().prompting, true);
  assert.equal(await controller.install(), "unavailable");
  resolve({ outcome: "dismissed" });
  assert.equal(await result, "dismissed");
  mq.matches = true; mq.change();
  assert.equal(controller.snapshot().standalone, true);
});

test("Apple mobile gets help, but embedded, insecure and installed surfaces do not", () => {
  for (const opts of [{}, { embedded: true }, { secure: false }, { standalone: true }]) {
    const { controller } = surface({ userAgent: "iPhone", ...opts });
    assert.equal(controller.snapshot().native, false);
    assert.equal(controller.snapshot().manual, !Object.values(opts).includes(true) && opts.secure !== false);
  }
  assert.equal(isAppleMobile({ platform: "MacIntel", maxTouchPoints: 5 }), true);
  assert.equal(isAppleMobile({ platform: "MacIntel", maxTouchPoints: 0 }), false);
  assert.equal(promotionMode("minimized"), "minimized");
  assert.equal(promotionMode("dismissed"), "dismissed");
  assert.equal(promotionMode("bad"), "expanded");
});

test("manifest has stable ViceOS identity and real install-sized icons", async () => {
  const base = new URL("../public/static/pwa/", import.meta.url);
  const manifest = JSON.parse(await readFile(new URL("manifest.webmanifest", base), "utf8"));
  assert.equal(manifest.id, "/ViceOS/");
  assert.equal(manifest.start_url, "/ViceOS/");
  assert.equal(manifest.scope, "/ViceOS/");
  assert.equal(manifest.display, "standalone");
  assert.deepEqual(manifest.icons.map(i => i.purpose), ["any", "any", "maskable"]);
  for (const entry of manifest.icons) {
    const png = await readFile(new URL(entry.src, base));
    assert.deepEqual([png.readUInt32BE(16), png.readUInt32BE(20)].join("x"), entry.sizes);
  }
  const apple = await readFile(new URL("apple-touch-icon.png", base));
  assert.deepEqual([apple.readUInt32BE(16), apple.readUInt32BE(20)], [180, 180]);
});
