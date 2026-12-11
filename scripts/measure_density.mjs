// Compare the two real modes of the same candidate, using identical content,
 // viewport, data, fonts and session. No invented measurements or telemetry.
export async function measureDensity(page,path){
  const before=await page.evaluate(()=>document.documentElement.dataset.uiDensity);
  async function measure(mode){
    return page.evaluate(async mode=>{
      document.documentElement.dataset.uiDensity=mode;
      window.scrollTo({top:0,left:0,behavior:"instant"});
      await new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)));
      if(document.fonts?.status==="loading")await Promise.race([document.fonts.ready,new Promise(resolve=>setTimeout(resolve,300))]);
      const root=document.querySelector("#main > [data-resolved-path]");
      if(!root)throw Error("Density measurement without route");
      const header=root.querySelector('[data-testid="page-head"],.character-editorial__header,[data-testid="home-hero"],article[data-testid="detail-page"] > header');
      const site=document.querySelector('[data-testid="site-header"]');
      const siteBottom=Math.max(0,site?.getBoundingClientRect().bottom||0);
      const visible=el=>{
        const r=el.getBoundingClientRect(),s=getComputedStyle(el);
        return r.width>0&&r.height>0&&s.visibility!=="hidden"&&s.display!=="none"&&!el.closest('.sr-only,[aria-hidden="true"]');
      };
      // Count distinct primary cards, editorial paragraphs, table rows and
      // interactive controls, not all nested spans. Fully visible means within
      // the viewport, above the fold and outside the fixed header.
      const selector='article[data-testid^="card-"],a[data-testid^="route-card-"],.rec-row,.field,.tick,.nav2-index-link,p.body,.prose p,.head__lead,[data-testid="detail-lead"],.character-editorial__body p,button,input,select';
      const units=[...root.querySelectorAll(selector)].filter(el=>visible(el)&&!el.closest(".sr-only")&&!el.parentElement?.closest('article[data-testid^="card-"],a[data-testid^="route-card-"],.rec-row,.field,.tick,.nav2-index-link'));
      const inFold=el=>{
        const r=el.getBoundingClientRect();
        if(r.top<siteBottom-1||r.bottom>innerHeight+1||r.left< -1||r.right>innerWidth+1)return false;
        for(let p=el.parentElement;p&&p!==root;p=p.parentElement){
          const style=getComputedStyle(p),b=p.getBoundingClientRect();
          if(/^(auto|scroll|hidden|clip)$/.test(style.overflowX)&&(r.left<b.left-1||r.right>b.right+1))return false;
          if(/^(auto|scroll|hidden|clip)$/.test(style.overflowY)&&(r.top<b.top-1||r.bottom>b.bottom+1))return false;
        }
        return true;
      };
      const primary=root.querySelector('[data-testid="catalog-grid"],[data-testid="catalog-text-list"],[data-testid="hub-grid"],[data-testid="hub-tools-list"],[data-testid="sheet-sections"],.density-dossier-grid,.character-editorial__body,[data-testid="home-sections"],[data-testid="navigation-index"]');
      const box=header?.getBoundingClientRect(),main=root.getBoundingClientRect();
      return {
        headerHeight:box?Math.round(box.height):null,
        firstContentTop:primary?Math.round(primary.getBoundingClientRect().top+scrollY):null,
        pageHeight:Math.round(Math.max(main.height,root.scrollHeight)),
        visibleUnits:units.filter(inFold).length,
        totalUnits:units.length,
        textLength:root.textContent?.length||0,
        links:root.querySelectorAll("a[href]").length,
        overflow:Math.max(0,document.documentElement.scrollWidth-innerWidth)
      };
    },mode);
  }
  try{
    let comfortable=await measure("comfortable"),compact=await measure("compact");
    // Initial provider responses can settle after the route heading appears.
    // Repeat the pair once if the DOM changed independently of the CSS.
    if(comfortable.textLength!==compact.textLength||comfortable.links!==compact.links){
      await page.waitForTimeout(300);
      comfortable=await measure("comfortable");compact=await measure("compact");
    }
    const problems=[];
    if(comfortable.textLength!==compact.textLength||comfortable.links!==compact.links)problems.push("Density mode changed content or link count");
    if(compact.overflow>3)problems.push("Compact mode horizontal overflow");
    if(compact.totalUnits<comfortable.totalUnits)problems.push("Compact mode removed rendered content units");
    return {path,comfortable,compact,problems};
  }finally{
    await page.evaluate(mode=>{document.documentElement.dataset.uiDensity=mode||"compact";},before);
  }
}
const median=values=>{const s=values.filter(Number.isFinite).sort((a,b)=>a-b);return s.length?(s[Math.floor((s.length-1)/2)]+s[Math.ceil((s.length-1)/2)])/2:null;};
const percent=(a,b)=>a>0?Math.round(1000*(b-a)/a)/10:null;
export function summarizeDensity(results){
  const groups={};
  for(const item of results){
    if(!item.density)continue;
    (groups[item.viewport]||=[]).push(item.density);
  }
  return Object.fromEntries(Object.entries(groups).map(([viewport,rows])=>{
    const report={measured:rows.length};
    for(const k of ["headerHeight","firstContentTop","pageHeight","visibleUnits"]){
      const pairs=rows.filter(r=>Number.isFinite(r.comfortable[k])&&Number.isFinite(r.compact[k]));
      const a=median(pairs.map(r=>r.comfortable[k])),b=median(pairs.map(r=>r.compact[k]));
      report[k]={comfortableMedian:a,compactMedian:b,changePercent:percent(a,b),improved:pairs.filter(r=>k==="visibleUnits"?r.compact[k]>r.comfortable[k]:r.compact[k]<r.comfortable[k]).length,regressed:pairs.filter(r=>k==="visibleUnits"?r.compact[k]<r.comfortable[k]:r.compact[k]>r.comfortable[k]).length};
    }
    return [viewport,report];
  }));
}


// Exercise the real persisted preference and catalogue view controls, rather
// than treating the presence of CSS selectors as a successful UI test.
export async function auditDensityControls(page,base){
  await page.goto(base+"#/account/settings",{waitUntil:"domcontentloaded",timeout:20000});
  const picker=page.getByTestId("density-select");
  await picker.waitFor({state:"visible",timeout:20000});
  await picker.click();
  await page.getByRole("option",{name:"Comfortable",exact:true}).click();
  await page.waitForFunction(()=>document.documentElement.dataset.uiDensity==="comfortable");
  await page.reload({waitUntil:"domcontentloaded",timeout:20000});
  await picker.waitFor({state:"visible",timeout:20000});
  await page.waitForFunction(()=>document.documentElement.dataset.uiDensity==="comfortable");
  await picker.click();
  await page.getByRole("option",{name:"Adaptive (compact)",exact:true}).click();
  await page.waitForFunction(()=>document.documentElement.dataset.uiDensity==="compact");
  await page.evaluate(()=>{window.location.hash="/garage/vehicles";});
  const grid=page.getByTestId("catalog-grid"),toggle=page.getByTestId("catalog-view-toggle");
  await grid.waitFor({state:"visible",timeout:20000});
  const keys=()=>grid.locator('article[data-testid^="card-"]').evaluateAll(els=>els.map(el=>el.getAttribute("data-testid")));
  const original=await keys();
  if(!original.length)throw Error("Vehicle catalogue has no rendered cards for view validation");
  await toggle.click();
  await page.waitForFunction(()=>document.querySelector('[data-testid="catalog-grid"]')?.dataset.catalogueView==="list");
  if(JSON.stringify(original)!==JSON.stringify(await keys()))throw Error("List mode changed catalogue records");
  await toggle.click();
  await page.waitForFunction(()=>document.querySelector('[data-testid="catalog-grid"]')?.dataset.catalogueView==="grid");
  if(JSON.stringify(original)!==JSON.stringify(await keys()))throw Error("Grid mode changed catalogue records");
  return {preferencePersisted:true,viewSwitchPreserved:original.length};
}
