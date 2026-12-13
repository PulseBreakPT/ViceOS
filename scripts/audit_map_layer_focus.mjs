export async function auditMapLayerFocus(page, base) {
  await page.goto(base+"#/map?layers=card", {waitUntil:"domcontentloaded",timeout:20000});
  const map=page.locator('[data-testid="map-page"][data-mode="2d"]');
  const button=map.getByTestId("map-layers-button");
  const panel=map.getByTestId("map-layers-panel");
  await map.getByTestId("map-canvas").waitFor({state:"visible",timeout:20000});
  await map.getByTestId("map-loading").waitFor({state:"detached",timeout:20000});
  if(!(await panel.isVisible())) await button.press("Enter");
  await panel.waitFor({state:"visible",timeout:10000});
  if(await button.getAttribute("aria-expanded")!=="true" ||
    await button.getAttribute("aria-controls")!==await panel.getAttribute("id") ||
    await map.getByTestId("map-layer-card").getAttribute("aria-pressed")!=="true") {
    throw Error("The Layers button does not describe the open panel and selected layer");
  }
  await panel.getByTestId("map-layers-close").press("Enter");
  await panel.waitFor({state:"detached",timeout:10000});
  if(!(await button.evaluate(node=>document.activeElement===node))) {
    throw Error("Closing Map Layers did not return keyboard focus to Layers");
  }
  if(await button.getAttribute("aria-expanded")!=="false" ||
    await button.getAttribute("aria-controls")!==null) {
    throw Error("The collapsed Layers button references a missing panel");
  }
  await page.keyboard.press("Enter");
  await panel.waitFor({state:"visible",timeout:10000});
  if(await map.getByTestId("map-layer-card").getAttribute("aria-pressed")!=="true" ||
    !page.url().endsWith("#/map?layers=card")) {
    throw Error("Reopening Map Layers changed the selected layer");
  }
  return {mapLayersKeyboardFocus:true};
}
