// Real browser traversal: enumerate the visible links in every menu topic,
// then independently verify the complete page index against the release manifest.
import assert from "node:assert/strict";
export async function auditNavigation(page,base,routes){
  const expected=routes.map(r=>r.path).sort();
  const found=new Set();
  const visiblePaths=async (root,attribute)=>{
    return root.locator("a["+attribute+"]").evaluateAll((links,attribute)=>links.filter(a=>a.getClientRects().length&&getComputedStyle(a).visibility!=="hidden").map(a=>({
      path:a.getAttribute(attribute),href:a.getAttribute("href")
    })),attribute);
  };
  const capture=async (root,attribute,seen)=>{
    for(const {path,href} of await visiblePaths(root,attribute)){
      assert.ok(path&&href,"Missing real link destination");
      assert.ok(href.endsWith("#"+path)||href===path,"Incorrect link destination: "+path+" → "+href);
      seen.add(path);
    }
  };
  await page.goto(base+"#/",{waitUntil:"domcontentloaded",timeout:20000});
  await page.locator('#main > [data-resolved-path="/"] h1').first().waitFor({state:"visible",timeout:20000});
  await page.getByTestId("header-menu-button").click();
  const menu=page.getByTestId("site-menu"),panel=page.getByTestId("menu-panel");
  await menu.waitFor({state:"visible"});
  await menu.getByTestId("menu-link-home").waitFor({state:"visible"});
  await capture(menu,"data-nav-path",found);
  const groups=await menu.locator('[data-testid^="menu-group-"]').evaluateAll(els=>els.map(el=>el.getAttribute("data-testid")));
  assert.deepEqual(groups,["map","garage","story","economy","guides","progress","news","site"].map(id=>"menu-group-"+id));
  for(const id of [...groups,"menu-account-help"]){
    await menu.getByTestId(id).click();
    await menu.getByTestId("nav-back").waitFor({state:"visible"});
    await menu.getByTestId("menu-sitemap-link").waitFor({state:"visible"});
    const defaultSizes=await panel.locator('.nav3-topic').evaluateAll(nodes=>nodes.map(topic=>topic.querySelectorAll('a[data-nav-path]').length));
    assert.ok(defaultSizes.every(n=>n>0&&n<=2),"Menu topics should start with no more than two links");
    await capture(panel,"data-nav-path",found);
    const topics=await panel.locator('[data-testid^="nav-topic-"]').evaluateAll(els=>els.map(el=>el.getAttribute("data-testid")));
    for(const topic of topics){
      const button=panel.getByTestId(topic);
      if(await button.getAttribute("aria-expanded")!=="true")await button.click();
      await capture(panel,"data-nav-path",found);
    }
    await menu.getByTestId("nav-back").click();
    await menu.getByTestId("menu-link-home").waitFor({state:"visible"});
  }
  assert.deepEqual([...found].sort(),expected,"Registered pages missing from actual menu");
  // A real navigation click, rather than a synthetic hash change.
  await menu.getByTestId("menu-group-garage").click();
  await panel.getByTestId("menu-link-garage-weapons").click();
  await page.locator('#main > [data-resolved-path="/garage/weapons"] h1').first().waitFor({state:"visible",timeout:20000});
  await menu.waitFor({state:"hidden",timeout:10000});
  await page.evaluate(()=>window.scrollTo(0,0));
  await page.getByTestId("header-menu-button").click();
  await menu.getByTestId("menu-sitemap-link").click();
  const index=page.getByTestId("navigation-index");
  await index.waitFor({state:"visible",timeout:20000});
  const indexed=new Set();
  await capture(index,"data-sitemap-path",indexed);
  assert.deepEqual([...indexed].sort(),expected,"Registered pages missing from actual full index");
  const count=await index.locator("a[data-sitemap-path]").count();
  assert.equal(count,expected.length,"Duplicate index links");
  const portugueseRoutes=[
    ["comparar carros","/garage/compare"],
    ["quero comparar carros","/garage/compare"],
    ["plantas dos interiores","/guides/enterable-buildings"],
    ["onde encontrar plantas dos interiores","/guides/enterable-buildings"],
    ["edifícios onde posso entrar","/guides/enterable-buildings"],
    ["mapa em 3D","/3d"],
    ["códigos de batota","/cheats"],
    ["quero completar o jogo a 100%","/track"],
  ];
  for(const [query,target] of portugueseRoutes){
    await index.getByTestId("sitemap-search").fill(query);
    await page.waitForFunction(value=>new URLSearchParams(location.hash.split("?")[1]).get("q")===value,query,{timeout:10000});
    // Wait for the rendered filter as well as the URL, even when the target is already visible.
    await page.waitForFunction(path=>{
      const links=[...document.querySelectorAll('[data-testid="navigation-index"] a[data-sitemap-path]')]
        .filter(a=>a.getClientRects().length&&getComputedStyle(a).visibility!=="hidden");
      return links.length===1&&links[0].getAttribute("data-sitemap-path")===path;
    },target,{timeout:10000});
    const portugueseHits=new Set();
    await capture(index,"data-sitemap-path",portugueseHits);
    assert.deepEqual([...portugueseHits],[target],"Portuguese page search: "+query);
  }
  await index.getByRole("button",{name:"Clear search",exact:true}).click();
  await index.getByRole("button",{name:"Clear search",exact:true}).waitFor({state:"hidden",timeout:10000});
  await page.waitForFunction(size=>!new URLSearchParams(location.hash.split("?")[1]).has("q")&&
    document.querySelectorAll('[data-testid="navigation-index"] a[data-sitemap-path]').length===size,expected.length,{timeout:10000});
  const restored=new Set();
  await capture(index,"data-sitemap-path",restored);
  assert.deepEqual([...restored].sort(),expected,"Clear search must restore every registered page");
  const databasePaths=new Set();
  await capture(index.getByTestId("sitemap-section-garage"),"data-sitemap-path",databasePaths);
  assert.ok(databasePaths.size>0&&databasePaths.size<expected.length,"Database category must be a nonempty subset of the full index");
  await index.getByRole("button",{name:"Database",exact:true}).click();
  await index.getByRole("button",{name:"Database",exact:true,pressed:true}).waitFor({state:"visible"});
  const narrowed=new Set();
  await capture(index,"data-sitemap-path",narrowed);
  assert.deepEqual([...narrowed].sort(),[...databasePaths].sort(),"Directory filter must show exactly the Database links");
  await index.getByRole("button",{name:"All categories",exact:true}).click();
  await index.getByRole("button",{name:"All categories",exact:true,pressed:true}).waitFor({state:"visible"});
  assert.equal(await index.locator("a[data-sitemap-path]").count(),expected.length,"Clearing the category must restore the full index");
  await index.getByTestId("sitemap-search").fill("weapons");
  const clear=index.getByRole("button",{name:"Clear search",exact:true});
  await clear.waitFor({state:"visible"});
  await index.getByTestId("sitemap-link-garage-weapons").waitFor({state:"visible"});
  const hits=await index.locator("a[data-sitemap-path]").count();
  assert.ok(hits>0&&hits<expected.length,"Directory search must narrow results");
  await clear.click();
  await clear.waitFor({state:"hidden"});
  assert.equal(await index.locator("a[data-sitemap-path]").count(),expected.length,"Clearing search must restore the full index");
  return {menuLinks:found.size,indexLinks:indexed.size,registered:expected.length};
}
