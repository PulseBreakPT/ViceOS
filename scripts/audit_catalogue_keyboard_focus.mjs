export async function auditCatalogueKeyboardFocus(page) {
  const root=page.locator('[data-resolved-path="/locations/landmarks"]');
  const status=root.getByTestId("catalog-result-count");
  const firstCard=root.getByTestId("catalog-grid").locator(":scope > *").first();
  for (const [control,key,expected] of [
    ["pager-next","Enter",2],
    ["pager-jump","ArrowDown",3],
  ]) {
    await root.getByTestId(control).press(key,{timeout:10000});
    await page.waitForFunction(expected=>{
      const params=new URLSearchParams(location.hash.split("?")[1]);
      return params.get("page")===String(expected) && params.get("sort")==="name"
        && document.querySelector('[data-testid="pager-jump"]')?.value===String(expected);
    },expected,{timeout:16000});
    if(!(await status.evaluate(node=>document.activeElement===node))) {
      throw Error(`Catalogue keyboard focus was lost after ${control}`);
    }
    if(!new RegExp(`Page ${expected} of `).test(await status.textContent())) {
      throw Error(`Catalogue result status does not identify page ${expected}`);
    }
    await page.keyboard.press("Tab");
    if(!(await firstCard.evaluate(node=>node.contains(document.activeElement)))) {
      throw Error(`Keyboard Tab did not reach the first result after ${control}`);
    }
  }
  return {largeCatalogueKeyboardFocus:true};
}
