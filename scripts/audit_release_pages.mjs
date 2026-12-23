import { scoreAdaptive, observedMetrics } from "../frontend/src/lib/adaptiveScore.mjs";
import { auditMapDetailShards } from "./audit_map_detail_shards.mjs";
import { auditRecordShards } from "./audit_record_shards.mjs";
import { auditClothingPickupLinks } from "./audit_clothing_pickup_links.mjs";
import { auditNavigation } from "./audit_navigation2.mjs";
import { auditCatalogueKeyboardFocus } from "./audit_catalogue_keyboard_focus.mjs";
import { auditMapLayerFocus } from "./audit_map_layer_focus.mjs";
// Release gate: inspect every named route of the built site at three viewport
// sizes. It does not redistribute data, perform mutations or click game actions.
import { existsSync, statSync } from "node:fs";
import { mkdir, readFile, writeFile } from "node:fs/promises";
import { resolve, sep, dirname } from "node:path";
import { createRequire } from "node:module";
import { performance } from "node:perf_hooks";

const [buildArg, reportArg, playwrightModule, fourth, ...rest] = process.argv.slice(2);
if(!buildArg||!reportArg||!playwrightModule||rest.length)throw new Error("Usage: node audit_release_pages.mjs BUILD REPORT PLAYWRIGHT_MODULE [API_ORIGIN | --preview-shard=NAME]");
const previewShard=fourth?.startsWith("--preview-shard=")?fourth.slice("--preview-shard=".length):null;
if(fourth?.startsWith("--")&&previewShard===null)throw new Error("Unknown audit flag");
if(previewShard!==null&&process.env.VICEOS_COMPARE_PREVIEW_ONLY!=="1")throw new Error("Preview shard requires explicit preview-only environment");
const apiOrigin=previewShard===null?fourth:undefined;
const build=resolve(buildArg), report=resolve(reportArg);
const recordShardPreview=process.env.REACT_APP_RECORD_SHARDS ? JSON.parse(process.env.REACT_APP_RECORD_SHARDS) : null;
const {chromium}=createRequire(import.meta.url)(resolve(playwrightModule));
const manifest=JSON.parse(await readFile(resolve(build,"data/routes.json"),"utf8").catch(async e=>{
  if(!apiOrigin)throw e;
  const response=await fetch(apiOrigin.replace(/\/$/,"")+"/api/routes",{signal:AbortSignal.timeout(20000)});
  if(!response.ok)throw Error("Unable to read configured API routes: "+response.status);
  return response.text();
}));
const routes=manifest.routes;
const pinsFile=resolve(build,"data/map/pins.json");
const mapIndex=existsSync(pinsFile) ? JSON.parse(await readFile(pinsFile,"utf8")) : null;
if(!Array.isArray(routes)||!routes.length||new Set(routes.map(r=>r.path)).size!==routes.length)throw Error("Invalid release route manifest");
// Serve exactly the built files in an isolated browser context with the real
// Pages origin, so production CORS is checked without touching the live site.
const base="https://pulsebreakpt.github.io/ViceOS/";
const routeFiles=async context=>context.route(base+"**",async route=>{
  let path;
  try {path=decodeURIComponent(new URL(route.request().url()).pathname.slice("/ViceOS/".length));}
  catch {await route.fulfill({status:400,body:"Invalid path"});return;}
  const file=resolve(build,path||"index.html");
  if(!file.startsWith(build+sep)||!existsSync(file)||!statSync(file).isFile()){
    await route.fulfill({status:404,body:"Not found in candidate"});return;
  }
  await route.fulfill({path:file});
});
// Test real local, unmasked slug pages as well as all named routes. Do not
// persist provider records or enumerate private/hidden content in reports.
const slugSamples=[];
const sampled=new Set();
for(const route of routes){
  if(route.template!=="catalog"||!route.detail||!route.entity||sampled.has(route.entity)||route.preset?.length)continue;
  const file=resolve(build,"data/catalog",route.entity+".json");
  if(!file.startsWith(build+sep)||!existsSync(file))continue;
  const rows=JSON.parse(await readFile(file,"utf8"));
  const entry=Array.isArray(rows)&&rows.find(e=>e.category===route.entity&&!e.spoiler&&/^[a-z0-9][a-z0-9-]*$/.test(e.slug));
  if(!entry)continue;
  sampled.add(route.entity);
  slugSamples.push({path:route.path+"/"+entry.slug,template:"detail",sample:true});
}
// Sample authored sheet dossiers as well as local catalogue dossiers, without
// copying live provider data or exposing spoiler-only records.
const pagesFile=resolve(build,"data/pages.json");
if(existsSync(pagesFile)){
  const pages=JSON.parse(await readFile(pagesFile,"utf8"));
  for(const route of routes.filter(r=>r.template==="sheet"&&r.detail&&!r.spoiler)){
    const doc=pages[route.path];
    const record=doc?.records?.find(e=>!e.spoiler&&/^[a-z0-9][a-z0-9-]*$/.test(e.slug||""));
    if(record)slugSamples.push({path:route.path+"/"+record.slug,template:"detail",sample:true});
  }
}
async function auditCatalogueCategories(page, base) {
  await page.goto(base+"#/guides", {waitUntil:"domcontentloaded",timeout:20000});
  await page.getByTestId("guide-topic-start").waitFor({state:"visible",timeout:20000});
  const manual = page.getByTestId("guides-field-manual-link");
  await manual.waitFor({state:"visible",timeout:15000});
  if(!(await manual.getAttribute("href"))?.endsWith("#/guides/field-manual"))throw Error("Field Manual URL changed");
  await page.getByTestId("guide-browse-platform").click();
  await page.waitForFunction(() => {
    const [path,query]=window.location.hash.slice(1).split("?");
    return path==="/guides"&&new URLSearchParams(query).get("topic")==="platform";
  },{},{timeout:10000});
  await page.getByTestId("guide-topic-platform").waitFor({state:"visible",timeout:10000});
  await page.getByTestId("guide-topic-start").waitFor({state:"detached",timeout:10000});
  const scopedSearch=page.getByTestId("catalog-search-input");
  await scopedSearch.fill("plants-zz-no-such-topic");
  await page.getByRole("button",{name:"Search all guides",exact:true}).waitFor({state:"visible",timeout:10000});
  if(new URLSearchParams(new URL(page.url()).hash.split("?")[1]).get("topic")!=="platform")throw Error("Typing in guides cleared the selected topic");
  await scopedSearch.fill("Remote Play");
  await page.getByRole("link",{name:/GTA VI on PS Remote Play/}).click({timeout:10000});
  await page.waitForURL(/#\/guides\/ps5-remote-play$/,{timeout:10000});
  await page.goto(base+"#/guides", {waitUntil:"domcontentloaded",timeout:20000});
  await page.getByTestId("guide-browse-all").click();
  await page.getByTestId("guide-topic-platform").waitFor({state:"visible",timeout:10000});
  await page.getByRole("button",{name:"Back to topics"}).click();
  await page.getByTestId("guide-topic-start").waitFor({state:"visible",timeout:10000});
  for (const [path, filter, label] of [
    ["/locations/landmarks","type:Natural features",/^Natural features \(/],
    ["/locations/businesses","type:Hotel",/^Hotel \(/],
    ["/wildlife","type:Birds",/^Birds \(/],
    ["/more/characters","role:Protagonist",/^Protagonist \(/],
    ["/shops","type:Ammu-Nation",/^Ammu-Nation \(/],
    ["/style/stores","type:Shoe shop",/^Shoe shop \(/],
    ["/secrets","collection:Guides & other secrets",/^Guides & other secrets \(/],
  ]) {
    await page.goto(base+"#"+path, {waitUntil:"domcontentloaded",timeout:20000});
    const wrapper=page.locator(`[data-resolved-path="${path}"]`);
    await wrapper.getByTestId("catalog-category-select").waitFor({state:"visible",timeout:15000});
    await wrapper.getByTestId("catalog-category-select").click();
    await page.getByRole("option",{name:label}).click({timeout:10000});
    await page.waitForFunction(({path,filter})=>{
      const [route,query]=window.location.hash.slice(1).split("?");
      return route===path&&new URLSearchParams(query).getAll("f").includes(filter);
    },{path,filter},{timeout:10000});
    await wrapper.getByTestId("catalog-active-filters").waitFor({state:"visible",timeout:10000});
  }
  return {guidesByCategory:true,largeCataloguesByFacet:true};
}

async function waitForCatalogueSpoilerToggle(toggle, stage) {
  try {
    await toggle.waitFor({state:"visible",timeout:20000});
  } catch (error) {
    throw new Error(`${stage}: ${error.message}`,{cause:error});
  }
}

async function auditGameGoalsSpoilerScope(page, base) {
  await page.goto(base+"#/track", {waitUntil:"domcontentloaded",timeout:20000});
  const catalogueToggle=page.getByTestId("completion-spoilers-toggle");
  await waitForCatalogueSpoilerToggle(catalogueToggle,"initial catalogue entry");
  if(await catalogueToggle.getAttribute("aria-pressed")!=="false")throw Error("Spoilers must begin hidden in the fresh catalogue");
  const preferences=()=>page.evaluate(()=>localStorage.getItem("vi.prefs"));
  const before=await preferences();
  await page.getByRole("link",{name:"Game objectives",exact:true}).click();
  const goals=page.getByTestId("game-goal-tally");
  const reveal=page.getByTestId("game-goals-spoilers");
  await goals.waitFor({state:"visible",timeout:20000});
  if(!/of 33 visible objectives/.test(await goals.textContent()))throw Error("Named story objectives were not hidden");
  await reveal.click();
  if(!/of 35 visible objectives/.test(await goals.textContent()))throw Error("The local reveal did not unmask two objectives");
  if(await preferences()!==before)throw Error("Checklist reveal changed the site-wide preferences");
  await page.getByRole("link",{name:"Catalogue checklist",exact:true}).click();
  await waitForCatalogueSpoilerToggle(catalogueToggle,"return from Game objectives");
  if(await catalogueToggle.getAttribute("aria-pressed")!=="false")throw Error("The catalogue did not preserve its spoiler masking");
  await page.getByRole("link",{name:"Game objectives",exact:true}).click();
  await goals.waitFor({state:"visible",timeout:20000});
  if(!/of 33 visible objectives/.test(await goals.textContent()))throw Error("Checklist reveal leaked across views");
  await page.goto(base+"#/story/endings", {waitUntil:"domcontentloaded",timeout:20000});
  await page.getByTestId("sheet-reveal-spoilers").waitFor({state:"visible",timeout:20000});
  return {gameGoalsSpoilersIsolated:true,storySpoilersStillGated:true};
}

const visualDecisions=JSON.parse(await readFile(new URL("../docs/contextual-visual-decisions.json",import.meta.url),"utf8")).uses;
const contextual=new Map(visualDecisions.map(item=>[item.route,item]));
const bannerAssignments=JSON.parse(await readFile(new URL("../frontend/src/lib/pageBannerAssignments.json",import.meta.url),"utf8"));
const cardAssignments=JSON.parse(await readFile(new URL("../frontend/src/lib/cardMediaAssignments.json",import.meta.url),"utf8"));
const publishedContextualKeys=new Set([...Object.values(bannerAssignments),...Object.values(cardAssignments.home),...Object.values(cardAssignments.entities).flatMap(Object.values)]);
const targets=[...new Map([...routes,...slugSamples,...visualDecisions.map(item=>({path:item.route,template:"detail",sample:true}))].map(route=>[route.path,route])).values()];

async function auditContextualVisual(page,path){
  const figure=page.getByTestId("contextual-visual");
  const entry=contextual.get(path);
  if(!entry){
    if(await figure.count())throw Error("Contextual image leaked outside its reviewed placement");
    return;
  }
  if(await figure.count()!==1)throw Error("Expected one contextual analysis on this exact dossier");
  const link=figure.locator("figcaption a");
  if(await link.getAttribute("href")!==entry.source||
    !(await link.textContent()).includes("© Rockstar Games")||
    (await figure.locator("figcaption").textContent()).includes("Cropped from"))
    throw Error("Incorrect concise publisher credit");
  const image=figure.getByRole("img",{name:entry.alt,exact:true});
  if(!publishedContextualKeys.has(entry.original)){
    if(await image.count())throw Error("Unassigned original should be a publisher link only");
    return;
  }
  await verifyImageDecode(image, `Dossier ${path}`);
  const exact=await image.evaluate((node,key)=>{
    const path=new URL(node.currentSrc).pathname;
    const expected="/ViceOS/static/official-gtavi/"+key+"-";
    const style=getComputedStyle(node);
    return path.startsWith(expected)&&path.endsWith(".webp")&&style.objectFit==="contain"&&
      Math.abs(node.naturalWidth/node.naturalHeight-Number(node.width)/Number(node.height))<.015;
  },entry.original);
  if(!exact)throw Error("Expected full-frame publisher image");
}

// A lazy responsive image can switch requests immediately after scrolling it into
// view. Decode the currently selected candidate only after it has loaded, and
// require it to remain selected until decode completes. Broken files never pass.
async function decodedResponsiveImage(image) {
  const selected = image?.currentSrc;
  if (!selected || !image.complete || image.naturalWidth <= 0) return false;
  try {
    await image.decode();
  } catch {
    return false;
  }
  return image.isConnected && image.currentSrc === selected && image.complete && image.naturalWidth > 0;
}

async function verifyImageDecode(image, label) {
  await image.scrollIntoViewIfNeeded();
  const deadline = performance.now() + 8000;
  // Await the boolean returned by decode on every attempt. A promise is
  // truthy even when it eventually resolves to false in waitForFunction.
  while (performance.now() < deadline) {
    const timeout = Math.max(1, Math.ceil(deadline - performance.now()));
    if (await image.evaluate(decodedResponsiveImage, undefined, {timeout})) return;
    await new Promise(resolve => setTimeout(resolve, 100));
  }
  const state = await image.evaluate(node => ({
    src: node.currentSrc || node.src, complete: node.complete,
    naturalWidth: node.naturalWidth, loading: node.loading,
  }), undefined, {timeout: 1000}).catch(() => null);
  throw Error(`${label} ${JSON.stringify(state)}: no stable image decoded within 8000 ms`);
}

async function auditHomeVisuals(page) {
  const selectors = [
    '[data-testid="home-hero-art"] img',
    '.story-tiles a:nth-child(1) img',
    '.story-tiles a:nth-child(2) img',
    '.story-tiles a:nth-child(3) img',
    '[data-testid="home-synopsis-art"] img',
    '[data-testid="home-map-art"] img',
  ];
  for (const selector of selectors) {
    const image = page.locator(selector);
    await image.waitFor({state:"attached",timeout:10000});
    await verifyImageDecode(image, `Homepage image ${selector}`);
  }
}

const fullViewports=[
  {name:"mobile-small",width:320,height:640,hasTouch:true},
  {name:"mobile",width:390,height:844,hasTouch:true},
  {name:"mobile-landscape",width:844,height:390,hasTouch:true},
  {name:"tablet",width:820,height:1180,hasTouch:true},
  {name:"desktop",width:1440,height:900},
  {name:"tv-1080p",width:1920,height:1080,hasTouch:true,tv:true},
  {name:"tv-4k",width:3840,height:2160,hasTouch:true,tv:true}
];
const previewGroups={
  "tablet-desktop":["tablet","desktop"],"landscape-mobile":["mobile-landscape","mobile"],
  "tv-small":["tv-1080p","mobile-small"],"tv-4k":["tv-4k"],
};
if(previewShard!==null&&!Object.hasOwn(previewGroups,previewShard))throw new Error("Unknown preview shard");
const viewports=previewShard===null?fullViewports:fullViewports.filter(v=>previewGroups[previewShard].includes(v.name));
const compare4k=previewShard===null?process.env.VICEOS_COMPARE_4K_RENDERER==="1":previewShard==="tv-4k";
const previewRoutes=new Set(["/","/guides","/map","/garage/compare","/more/characters","/track"]);
// Only serialize preview capture; route and control assertions stay unchanged.
let previewQueue=Promise.resolve();
function captureResponsivePreview(page, viewport, path, output){
  const operation=previewQueue.then(async()=>{
    await page.evaluate(()=>window.scrollTo({top:0,behavior:"instant"}));
    if(viewport.name==="tv-4k"&&path==="/guides"){
      await page.waitForFunction(()=>{
        const head=document.querySelector('[data-testid="page-head"][data-banner]');
        const count=document.querySelector('[data-testid="catalog-result-count"]');
        return Boolean(head&&count&&/^[1-9][0-9,]* results?$/.test(count.textContent.trim())&&
          document.querySelector('[data-testid="guide-browse-platform"]')&&
          document.querySelector('[data-testid="guides-field-manual-link"]'));
      },null,{timeout:10000});
      await page.evaluate(async()=>{
        const head=document.querySelector('[data-testid="page-head"][data-banner]');
        const style=head.style.getPropertyValue("--scene").trim();
        const match=/^url\("([^"]+)"\)$/.exec(style);
        if(!match)throw Error("Guides 4K preview banner URL is missing");
        const url=new URL(match[1],location.href);
        if(url.origin!==location.origin)throw Error("Unexpected preview banner origin");
        const image=new Image();
        image.src=url.href;
        let timer;
        try {
          await Promise.race([
            (async()=>{
              await Promise.all([document.fonts.ready,image.decode()]);
              if(!image.naturalWidth)throw Error("Guides 4K preview banner did not decode");
              await new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)));
            })(),
            new Promise((_,reject)=>{timer=setTimeout(()=>reject(Error("Guides 4K preview paint timed out")),10000);})
          ]);
        } finally { clearTimeout(timer); }
      });
    }
    await page.screenshot({path:output,animations:"disabled",scale:"css"});
  });
  // A capture failure is reported by the caller without blocking other viewports.
  previewQueue=operation.catch(()=>{});
  return operation;
}
// Compare the previous Chromium shell capture with a fresh, isolated full
// Chromium headless process. No CSS or site setting differs between them.
let preview4k=null;
async function compareGuides4kRenderer(){
  const viewport=viewports.find(item=>item.name==="tv-4k");
  const independent=await chromium.launch({channel:"chromium",headless:true,args:["--disable-dev-shm-usage"]});
  try{
    const context=await independent.newContext({viewport:{width:viewport.width,height:viewport.height},serviceWorkers:"block",hasTouch:true});
    await routeFiles(context);
    const page=await context.newPage();
    const folder=resolve(dirname(report),"responsive-preview",viewport.name);
    await mkdir(folder,{recursive:true});
    await page.goto(base+"#/guides",{waitUntil:"domcontentloaded",timeout:20000});
    const output=resolve(folder,"guides-chromium-full.png");
    await captureResponsivePreview(page,viewport,"/guides",output);
    const observed=await page.evaluate(()=>{
      const selector='[data-testid="page-title"],[data-testid="catalog-search-input"],[data-testid="guide-browse-platform"],details.catalogue-nav__options > summary';
      const controls=[...document.querySelectorAll(selector)].map(node=>{
        const box=node.getBoundingClientRect();
        const hit=document.elementFromPoint(box.x+box.width/2,box.y+box.height/2);
        return {id:node.dataset.testid || 'guide-sort-summary',visible:box.width>0&&box.height>0&&box.left>=0&&box.top>=0&&box.right<=innerWidth&&box.bottom<=innerHeight&&Boolean(hit&&node.contains(hit))};
      });
      return {viewport:[innerWidth,innerHeight],touchMode:matchMedia("(min-width: 1800px) and (min-height: 900px) and (hover: none)").matches,controls};
    });
    const pass=observed.viewport[0]===3840&&observed.viewport[1]===2160&&observed.touchMode&&observed.controls.length===4&&observed.controls.every(item=>item.visible);
    return {passed:pass,renderer:"full-chromium-headless",screenshots:["guides.png","guides-chromium-full.png"],...observed};
  }finally{await independent.close();}
}
const results=[];
async function auditCataloguePageJump(page, base, viewport) {
  if (viewport.name !== "mobile" && viewport.name !== "desktop") return {};
  await page.goto(base+"#/locations/landmarks?sort=name",{waitUntil:"domcontentloaded",timeout:20000});
  const jump=page.getByTestId("pager-jump");
  await jump.waitFor({state:"visible",timeout:16000});
  const end=await jump.locator("option").count();
  if (end < 20 || end > 200 || (await jump.inputValue()) !== "1") {
    throw Error("Landmarks page jump does not start on the first page");
  }
  await jump.selectOption(String(end));
  await page.waitForFunction(({target,end})=>{
    const params=new URLSearchParams(location.hash.split("?")[1]);
    return params.get("page")===String(target) && params.get("sort")==="name"
      && document.querySelector('[data-testid="pager-status"]')?.textContent===`Page ${target} of ${end}`
      && document.querySelector('[data-testid="pager-jump"]')?.value===String(target);
  },{target:end,end},{timeout:16000});
  if (!(await page.getByTestId("pager-next").isDisabled())) throw Error("Landmarks next page is enabled on the last page");
  await jump.selectOption("1");
  await page.waitForFunction(()=>{
    const params=new URLSearchParams(location.hash.split("?")[1]);
    return !params.has("page") && params.get("sort")==="name"
      && document.querySelector('[data-testid="pager-jump"]')?.value==="1"
      && document.querySelector('[data-testid="pager-prev"]')?.disabled;
  },null,{timeout:16000});
  return {largeCataloguePageJump:true,...(viewport.name==="desktop"?await auditCatalogueKeyboardFocus(page):{})};
}

const recordsPath=resolve(build,"data/records.json");
const hasAholDossier=existsSync(recordsPath)&&Boolean(
  JSON.parse(await readFile(recordsPath,"utf8"))["vehicles/ahol-blista"]);

async function auditAholSpoilerScope(page, base) {
  await page.goto(base+"#/garage/vehicles/ahol-blista",{waitUntil:"domcontentloaded",timeout:20000});
  const dossier=page.getByTestId("detail-page");
  await dossier.getByRole("heading",{name:/Design inspiration/i}).waitFor({state:"visible",timeout:20000});
  const detail=dossier.getByRole("heading",{name:"Collection requirement and pickup",exact:true});
  const mapLink=dossier.getByTestId("record-map-pin-standout-vehicle-307");
  async function checkHidden() {
    if(await detail.count()||await mapLink.count()||
      /Diablo Roofing Garage|scanning its 112 pieces/i.test(await dossier.textContent())){
      throw Error("Ahol Blista collection or pickup details leaked with spoilers hidden");
    }
  }
  async function setSpoilers(visible) {
    // The desktop header hides while scrolling down; return to the top as a reader would.
    await page.evaluate(() => window.scrollTo({top:0,behavior:"instant"}));
    await page.waitForFunction(() => {
      const header = document.querySelector('[data-testid="site-header"]');
      const menu = document.querySelector('[data-testid="header-menu-button"]');
      const box = menu?.getBoundingClientRect();
      return header?.getAttribute("data-scroll-hidden") === "false"
        && Boolean(box && box.width > 0 && box.height > 0
          && box.top >= 0 && box.left >= 0 && box.bottom <= innerHeight && box.right <= innerWidth);
    }, null, {timeout:10000});
    await page.getByTestId("header-menu-button").click({timeout:10000});
    const toggle=page.getByTestId("pref-spoilers-toggle");
    await toggle.waitFor({state:"visible",timeout:10000});
    if((await toggle.getAttribute("aria-pressed"))!==String(visible))await toggle.click();
    await page.getByTestId("menu-close-button").click();
  }
  await setSpoilers(false);
  await checkHidden();
  await setSpoilers(true);
  await detail.waitFor({state:"visible",timeout:10000});
  if(!(await mapLink.isVisible())||
    !(await mapLink.getAttribute("href"))?.endsWith("#/map?pin=standout-vehicle-307")||
    !/Diablo Roofing Garage/i.test(await dossier.textContent())){
    throw Error("Ahol Blista reveal did not show the expected vehicle pickup and link");
  }
  await setSpoilers(false);
  await checkHidden();
  return {aholBlistaPickupSpoilerGated:true};
}

async function auditPublishedEditorialViews(page, base) {
  const options={waitUntil:"domcontentloaded",timeout:20000};
  await page.goto(base+"#/editions",options);
  const edition=page.getByTestId("edition-buyer-guide");
  await edition.getByText(/A missing Ultimate item has a separate patch entry/i).waitFor({state:"visible",timeout:16000});
  if(!(await edition.getByText(/December 8 patch fixed in-game Store tiles/i).isVisible())){
    throw Error("Edition buyer guide does not distinguish the November and December fixes");
  }
  const xboxLaunchOffer=edition.getByRole("article").filter({has:page.getByRole("heading",{name:"GTA+ launch month on Xbox",exact:true})});
  if(!(await xboxLaunchOffer.getByText(/one redemption per platform account.*does not grant another included month/i).isVisible())){
    throw Error("Edition buyer guide is missing the one-time GTA+ redemption and refund rule");
  }
  await page.goto(base+"#/music",options);
  const stations=page.getByTestId("music-station-tracks");
  const fold=stations.getByText("Browse the seven stations",{exact:true});
  await fold.waitFor({state:"visible",timeout:16000});
  await fold.click();
  await stations.getByText(/offers a 5:33 Extended Mix on Bandcamp/i).waitFor({state:"visible",timeout:10000});
  for(const [label,url] of [[/Apple Music US.*Larry Latenight/i,"https://music.apple.com/us/album/addicted-single/6836401558"],[/Bandcamp.*listing/i,"https://circolocorecords.bandcamp.com/album/addicted-extended-mix-1"]]){
    const source=stations.getByRole("link",{name:label});
    await source.waitFor({state:"visible",timeout:10000});
    if(await source.getAttribute("href")!==url)throw Error("Wrong CircoLoco release source");
  }
  return {publishedEditorialViews:true};
}

async function auditPlayerHelpLinks(page, base) {
  const options={waitUntil:"domcontentloaded",timeout:20000};
  await page.goto(base+"#/online",options);
  const confirmed=page.getByTestId("online-confirmed");
  const which=confirmed.getByTestId("online-which-game");
  const claimed=confirmed.getByTestId("online-claimed-vs-ongoing");
  await claimed.waitFor({state:"visible",timeout:16000});
  const terms=page.getByRole("link",{name:/GTA\+ subscription terms/});
  await terms.waitFor({state:"visible",timeout:10000});
  if(!/Vinewood Car Club in GTA Online/.test(await which.textContent())||
     !/Unclaimed rewards are lost/.test(await claimed.textContent())||
     await terms.getAttribute("href")!=="https://www.rockstargames.com/gta-plus/legal"){
    throw Error("GTA+ account benefits and GTA Online offer guidance is missing");
  }
  await page.getByTestId("online-open-questions").getByRole("heading",{name:"Not confirmed"}).waitFor({state:"visible",timeout:10000});
  await page.goto(base+"#/guides/console-setup",options);
  const vouchers=page.getByTestId("sheet-section-a-boxed-copy-is-a-voucher-not-a-disc");
  for(const [label,href] of [
    ["Microsoft Support: redeem an Xbox download code","https://support.microsoft.com/en-us/accounts-billing/redeem-a-gift-card-or-code-to-your-microsoft-account"],
    ["Microsoft Support: check the owning account’s order history","https://support.microsoft.com/en-us/accounts-billing/view-your-microsoft-store-order-history"],
    ["PlayStation: voucher steps and restrictions","https://www.playstation.com/en-us/support/store/redeem-ps-store-voucher-code/"],
  ]){
    const link=vouchers.getByRole("link",{name:label,exact:true});
    await link.waitFor({state:"visible",timeout:16000});
    if(await link.getAttribute("href")!==href)throw Error("Console Setup has the wrong voucher link: "+label);
  }
  if(!(await vouchers.getByText(/Redeemed or Completed entry/).isVisible())){
    throw Error("Console Setup does not distinguish Xbox redemption from PS5 vouchers");
  }
  await page.goto(base+"#/guides/waink-field-routes",options);
  const stop=page.getByRole("link",{name:"Old Goliath · landmark",exact:true});
  await stop.waitFor({state:"visible",timeout:16000});
  if(!(await page.getByText(/target of 100 distinct WAiNK locations/).first().isVisible())||
     !(await stop.getAttribute("href"))?.endsWith("#/map?pin=waink-landmark-011")){
    throw Error("WAiNK checklist cue or map link is missing");
  }
  await stop.click();
  const pin=page.getByTestId("map-pin-name");
  await pin.waitFor({state:"visible",timeout:16000});
  if(!/Old Goliath/i.test(await pin.textContent()))throw Error("WAiNK example opened the wrong map pin");
  await page.goto(base+"#/guides/controls",options);
  const controller=page.getByRole("link",{name:"PlayStation Portugal · System-wide controller feedback",exact:true});
  await controller.waitFor({state:"visible",timeout:16000});
  if(!(await page.getByText(/Vibration Intensity and Trigger Effect Intensity/).first().isVisible())||
     await controller.getAttribute("href")!=="https://www.playstation.com/pt-pt/support/hardware/adjust-general-controller-settings/"){
    throw Error("PS5 controller feedback scope or source is missing");
  }
  await page.goto(base+"#/guides/best-settings",options);
  const mono=page.getByRole("link",{name:"PlayStation Support · PS5 mono audio for headphones",exact:true});
  await mono.waitFor({state:"visible",timeout:16000});
  if(!(await page.getByText(/Mono Audio for Headphones/).first().isVisible())||
     !(await page.getByText(/Select Boost Voices/).first().isVisible())||
     await mono.getAttribute("href")!=="https://www.playstation.com/pt-pt/support/hardware/ps5-accessibility-settings/"){
    throw Error("PS5 headphone mono scope or source is missing");
  }
  return {playerHelpLinks:true};
}

// Keep the navigation focus check and the controls audit independent. The
// controls still share a document and preferences within their full round trip.
async function auditViewportControls(context, base, viewport) {
  let page;
  const errors=[];
  try {
    page=await context.newPage();
    page.on("pageerror",error=>errors.push(String(error.message).slice(0,250)));
    return {viewport:viewport.name,passed:true,...await auditGameGoalsSpoilerScope(page,base),...await auditCatalogueCategories(page,base),...await auditCataloguePageJump(page,base,viewport),...await auditRecordShards(context,base,build,viewport.name,recordShardPreview),...(hasAholDossier&&["desktop","mobile"].includes(viewport.name)?await auditAholSpoilerScope(page,base):{}),...(["desktop","mobile"].includes(viewport.name)?await auditMapDetailShards(context,base,mapIndex,viewport.name,build):{}),...(["desktop","tv-1080p"].includes(viewport.name)?await auditMapLayerFocus(page,base):{}),...(viewport.name==="desktop"?await auditClothingPickupLinks(context,base,mapIndex):{}),...(["desktop","mobile"].includes(viewport.name)?await auditPublishedEditorialViews(page,base):{}),...(["desktop","mobile"].includes(viewport.name)?await auditPlayerHelpLinks(page,base):{})};
  } catch(error) {
    const location=page?.url()??"about:blank";
    return {viewport:viewport.name,passed:false,issue:String(error.message).slice(0,2000),location,errors:errors.slice(-4)};
  } finally {
    await page?.close();
  }
}

const navigation=[];
const controls=[];
const started=performance.now();
let browser;
try{
  browser=await chromium.launch({headless:true,args:["--disable-dev-shm-usage"]});
  // One persistent context per viewport preserves the normal SPA's in-memory cache.
  await Promise.all(viewports.map(async viewport=>{
    const context=await browser.newContext({viewport:{width:viewport.width,height:viewport.height},serviceWorkers:"block",hasTouch:Boolean(viewport.hasTouch)});
    await routeFiles(context);
    const page=await context.newPage();
    let errors=[];
    page.on("pageerror",error=>errors.push(String(error.message).slice(0,250)));
    try {
      const counts=await auditNavigation(page,base,routes);
      if(viewport.tv){
        await page.goto(base+"#/",{waitUntil:"domcontentloaded",timeout:20000});
        const search=page.getByTestId("header-search-button");
        await search.waitFor({state:"visible",timeout:20000});
        await search.focus();
        await page.keyboard.press("ArrowRight");
        if(await search.evaluate(node=>document.activeElement===node))throw Error("TV directional focus did not move from header search");
        counts.televisionDirectionalFocus=true;
      }
      navigation.push({viewport:viewport.name,passed:true,...counts});
      console.log("Navigation",viewport.name,JSON.stringify(counts));
    }catch(error){
      navigation.push({viewport:viewport.name,passed:false,issue:String(error.message).slice(0,2000)});
      console.error("Navigation",viewport.name,error.message);
      await page.goto(base+"#/",{waitUntil:"domcontentloaded",timeout:20000});
    }
    const controlResult=await auditViewportControls(context,base,viewport);
    controls.push(controlResult);
    if(!controlResult.passed) console.error("Spoiler controls",viewport.name,controlResult.issue,controlResult.location,controlResult.errors);
    const blockers='[data-testid="data-unavailable"],[data-testid="not-found-page"],[data-testid="detail-not-found"],[data-testid="record-not-found"]';
    for(const route of targets){
      const start=performance.now(), path=route.path;
      const item={path,viewport:viewport.name,sample:Boolean(route.sample),passed:false,issues:[]};
      errors=[];
      try{
        if(!page.url().startsWith(base))await page.goto(base+"#"+path,{waitUntil:"domcontentloaded",timeout:20000});
        else await page.evaluate(p=>{window.location.hash=p;},path);
        await page.waitForFunction(({path,blockers,template})=>{
          const wrapper=document.querySelector("#main > [data-resolved-path]");
          if(wrapper?.getAttribute("data-resolved-path")!==path)return false;
          if(wrapper.querySelector(blockers))return true;
          if(!wrapper.querySelector("h1"))return false;
          if(wrapper.querySelector("[data-testid=\"detail-page\"]")&&wrapper.querySelector("[data-testid=\"detail-loading\"]"))return false;
          if(wrapper.querySelector('[data-testid="page-loading"],[data-testid="sheet-loading"],[data-testid="detail-loading"],[data-testid="map-loading"]'))return false;
          if(template==="catalog"&&/Loading/i.test(wrapper.querySelector('[data-testid="catalog-result-count"]')?.textContent||"Loading"))return false;
          return true;
        },{path,blockers,template:route.template},{timeout:20000});
        if(previewRoutes.has(path)){
          const folder=resolve(dirname(report),"responsive-preview",viewport.name);
          await mkdir(folder,{recursive:true});
          await captureResponsivePreview(page,viewport,path,resolve(folder,(path==="/"?"home":path.slice(1).replaceAll("/","-"))+".png"));
        }
        await auditContextualVisual(page,path);
        if(path==="/") await auditHomeVisuals(page);
        const {issues,metrics}=await page.evaluate(({blockers,template})=>{
          const root=document.querySelector("#main > [data-resolved-path]");
          const list=[];
          if(root.querySelector(blockers))list.push("Route error / unavailable data");
          if(template==="map"&&!root.querySelector('[data-testid="map-canvas"]'))list.push("Map canvas missing");
          if(document.documentElement.scrollWidth>innerWidth+3)list.push("Horizontal page overflow");
          const nodes=root.querySelectorAll('h1,h2,.head__lead,.body,.prose p,.crumbs a,.crumbs [aria-current="page"]');
          for(const node of nodes){
            if(!node.textContent.trim()||!node.getClientRects().length||node.closest('.sr-only,[aria-hidden="true"]'))continue;
            if(node.closest('details:not([open])')&&!node.closest("summary"))continue;
            let alpha=1,visible=true;
            for(let el=node;el&&el!==root.parentElement;el=el.parentElement){
              const style=getComputedStyle(el);
              if(style.display==="none"||style.visibility==="hidden"){visible=false;break;}
              alpha*=Number(style.opacity);
            }
            if(!visible)continue;
            const style=getComputedStyle(node);
            const transparent=style.color==="transparent"||/^rgba\([^)]*,\s*0(?:\.0+)?\)$/.test(style.color);
            const clipped=style.backgroundClip==="text"||style.webkitBackgroundClip==="text";
            const children=[...node.children].some(child=>child.textContent.trim());
            if(alpha<.35||(transparent&&!clipped&&!children))list.push("Unreadable text: "+node.textContent.trim().slice(0,65));
            if(list.length>=12)break;
          }
          // Read the same rendered DOM in a single browser round trip.
          const issues=[...new Set(list)];
          const visible=node=>node.getClientRects().length>0;
          const ids=[...root.querySelectorAll("[id]")].map(x=>x.id);
          const metrics={headingCount:[...root.querySelectorAll("h1")].filter(visible).length,
            hasOverflow:document.documentElement.scrollWidth>innerWidth+3,
            nestedCards:root.querySelectorAll(".card .card").length,
            duplicateIds:ids.length-new Set(ids).size,
            hasRouteLink:[...root.querySelectorAll("a[href]")].some(a=>visible(a)&&(a.getAttribute("href")||"").startsWith("#/")),
            format:document.querySelector("#main")?.dataset.contentFormat};
          return {issues,metrics};
        },{blockers,template:route.template});
        item.issues.push(...issues,...errors);
        item.adaptive=scoreAdaptive(observedMetrics({...metrics,hasError:item.issues.length>0,unreadable:issues.some(x=>x.startsWith("Unreadable text"))}));
        item.adaptiveObservations=metrics;
        item.passed=item.issues.length===0;
      }catch(error){item.issues.push(String(error.message).split("\n")[0].slice(0,300),...errors);}
      item.ms=Math.round(performance.now()-start);
      results.push(item);
      if(!item.passed)console.error(viewport.name,path,item.issues.join(" | "));
    }
    await context.close();
  }));
  if(compare4k){
    await browser.close();
    browser=null;
    try{preview4k=await compareGuides4kRenderer();}
    catch(error){preview4k={passed:false,issue:String(error.message).slice(0,2000)};}
    console.log("Independent Guides 4K preview",JSON.stringify(preview4k));
  }
}finally{
  await browser?.close();
  const failed=results.filter(x=>!x.passed);
  const complete=results.length===targets.length*viewports.length;
  const controlsPassed=controls.length===viewports.length&&controls.every(x=>x.passed);
  const navigationPassed=navigation.length===viewports.length&&navigation.every(x=>x.passed);
  const previewPassed=!compare4k||preview4k?.passed===true;
  await mkdir(dirname(report),{recursive:true});
  await writeFile(report,JSON.stringify({passed:complete&&!failed.length&&navigationPassed&&controlsPassed&&previewPassed,navigation,controls,preview4k,registeredRoutes:routes.length,representativeSlugs:slugSamples.length,...(previewShard===null?{}:{previewShard}),expectedChecks:targets.length*viewports.length,checks:results.length,failed:failed.length,durationMs:Math.round(performance.now()-started),results},null,2)+"\n");
  console.log("Release routes:",results.length,"/",targets.length*viewports.length,"checks;",failed.length,"failed");
  if(!complete||failed.length||!navigationPassed||!controlsPassed||!previewPassed)process.exitCode=1;
}
