const PICKUP = "clothing-071";
const LEGACY_KIND = "shop";
const PICKUP_KIND = "x-clothing-pickups";
const SHOP = "clothing-070";
const LICENSE = "https://creativecommons.org/licenses/by/4.0/";
const TIMEOUT = 15000;

// Called only after audit_release_pages has routed this isolated context to the
// built candidate files. The temporary page has its own synthetic save state.
export async function auditClothingPickupLinks(context, base, index) {
  if (!index?.pins || !index?.kinds) return {};
  const suspects = Array.from({length:14},(_,i) => `clothing-0${i + 71}`);
  const layer = id => index.kinds[index.pins.find(row => row[0] === id)?.[1]]?.key;
  if (suspects.every(id => layer(id) === LEGACY_KIND)) return {};
  if (!suspects.every(id => layer(id) === PICKUP_KIND) || layer(SHOP) !== LEGACY_KIND) {
    throw Error("Clothing pickup layer has a partial migration or a shop was moved");
  }
  const oldKey = `pin:shop:${PICKUP}`, unrelated = `pin:shop:${SHOP}`;
  const shop = index.kinds.find(x=>x.key===LEGACY_KIND);
  const pickup = index.kinds.find(x=>x.key===PICKUP_KIND);
  const page = await context.newPage();
  const press = async (id, value) => page.locator(`[data-testid="${id}"][aria-pressed="${value}"]`)
    .waitFor({state:"visible",timeout:TIMEOUT});
  const found = "map-pin-found-toggle";
  const setLayers = async open => {
    const button = page.getByTestId("map-layers-button");
    if (await button.getAttribute("aria-expanded") !== String(open)) await button.click();
    await page.getByTestId("map-layers-panel").waitFor({state:open?"visible":"hidden",timeout:TIMEOUT});
  };
  async function checkDrawer(mode, checked) {
    await page.locator(`[data-testid="map-page"][data-mode="${mode}"]`).waitFor({state:"visible",timeout:TIMEOUT});
    const drawer = page.getByTestId("map-pin-info");
    await drawer.getByRole("heading",{name:"Scuba Gear",exact:true}).waitFor({state:"visible",timeout:TIMEOUT});
    await drawer.getByText("Clothing Pickups",{exact:true}).waitFor({state:"visible",timeout:TIMEOUT});
    const credit = drawer.getByRole("link",{name:"License",exact:true});
    await credit.waitFor({state:"visible",timeout:TIMEOUT});
    if (await credit.getAttribute("href") !== LICENSE) throw Error("Pickup lost its source licence");
    await press(found,checked);
  }
  try {
    await page.addInitScript(({prefix, oldKey, unrelated}) => {
      if (!location.href.startsWith(prefix) || sessionStorage.getItem("vi.qa.pickup.seed")) return;
      sessionStorage.setItem("vi.qa.pickup.seed",JSON.stringify(localStorage.getItem("vi.progress")));
      localStorage.setItem("vi.progress",JSON.stringify({[oldKey]:true,[unrelated]:true}));
    }, {prefix:base,oldKey,unrelated});

    // Bookmarks from the old shop-only view still open the same details.
    await page.goto(base+`#/map?pin=${PICKUP}&layers=shop`,{waitUntil:"domcontentloaded"});
    await checkDrawer("2d",true);
    await setLayers(true);
    await press("map-layer-shop",true);
    await press(`map-layer-${PICKUP_KIND}`,false);
    for(const kind of [shop,pickup]){
      const button = page.getByTestId(`map-layer-${kind.key}`);
      await button.getByText(`1/${kind.count}`,{exact:true}).waitFor({state:"visible",timeout:TIMEOUT});
    }
    await setLayers(false);
    await page.getByTestId("map-mode-link").click();
    await checkDrawer("3d",true);

    await page.getByTestId(found).click();
    await press(found,false);
    await page.reload({waitUntil:"domcontentloaded"});
    await checkDrawer("3d",false);
    const after = await page.evaluate(()=>JSON.parse(localStorage.getItem("vi.progress")||"{}"));
    if (oldKey in after || `pin:${PICKUP_KIND}:${PICKUP}` in after || after[unrelated] !== true) {
      throw Error("Unmarking resurrected or lost unrelated progress");
    }
    await page.getByTestId(found).click();
    await press(found,true);
    const marked = await page.evaluate(()=>JSON.parse(localStorage.getItem("vi.progress")||"{}"));
    if (marked[oldKey] !== true || `pin:${PICKUP_KIND}:${PICKUP}` in marked || marked[unrelated] !== true) {
      throw Error("Re-marking created a duplicate progress key");
    }
    await page.goto(base+`#/map?pin=${PICKUP}&layers=${PICKUP_KIND}`,{waitUntil:"domcontentloaded"});
    await checkDrawer("2d",true);
    await setLayers(true);
    await press(`map-layer-${PICKUP_KIND}`,true);
    await press("map-layer-shop",false);
    return {mapClothingPickupProgress:true};
  } finally {
    await page.evaluate(() => {
      const saved = sessionStorage.getItem("vi.qa.pickup.seed");
      if (saved === null) return;
      const previous = JSON.parse(saved);
      if (previous === null) localStorage.removeItem("vi.progress");
      else localStorage.setItem("vi.progress",previous);
      sessionStorage.removeItem("vi.qa.pickup.seed");
    }).catch(() => {});
    await page.close();
  }
}
