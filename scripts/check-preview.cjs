const {chromium} = require(process.env.PLAYWRIGHT_PACKAGE || "playwright");
const assert = require("node:assert/strict");
const fs = require("node:fs/promises");
const path = require("node:path");
(async () => {
  const qaRoot = path.resolve("tmp/qa");
  await fs.mkdir(qaRoot,{recursive:true});
  const profile = await fs.mkdtemp(path.join(qaRoot,"browser-profile-"));
  const context = await chromium.launchPersistentContext(profile,{headless:true,viewport:{width:1440,height:1000},locale:"cs-CZ", ...(process.env.TEST_BROWSER_PATH ? {executablePath:process.env.TEST_BROWSER_PATH} : {})});
  const page = await context.newPage();
  const base = process.env.TEST_BASE_URL || "http://127.0.0.1:8000";
  const errors = [];
  page.on("pageerror", e=>errors.push(e.message));
  try {
    await page.goto(base+"/prihlaseni/");
    await page.locator("#id_username").fill(process.env.TEST_USERNAME || "demo");
    await page.locator("#id_password").fill(process.env.TEST_PASSWORD || "HolaDemo2026!");
    await page.getByRole("button",{name:"Přihlásit se",exact:true}).click();
    await page.waitForURL(base+"/");
    await page.evaluate(()=>navigator.serviceWorker.ready);
    const cdp = await context.newCDPSession(page);
    const manifest = await cdp.send("Page.getAppManifest");
    assert.deepEqual(manifest.errors,[]);
    const install = await cdp.send("Page.getInstallabilityErrors");
    assert.deepEqual(install.installabilityErrors,[],"PWA installability errors");
    const checked = [];
    await fs.mkdir("tmp/qa",{recursive:true});
    for (const width of [1440,768,390,320]) {
      await page.setViewportSize({width,height:1000});
      for (const route of ["/","/studenti/","/lekce/","/finance/","/prehledy/","/lekce/nova/","/ucet/"]) {
        const response = await page.goto(base+route);
        assert.equal(response.status(),200);
        await page.evaluate(()=>document.fonts.ready);
        assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),`Page overflow ${width} ${route}`);
        checked.push(`${width}px ${route}`);
        if ((width===1440||width===390) && ["/","/prehledy/","/lekce/nova/"].includes(route)) {
          const name=route==="/"?"dashboard":route==="/prehledy/"?"reports":"lesson-form";
          await page.screenshot({path:`tmp/qa/final-${name}-${width}.png`,fullPage:route!=="/",animations:"disabled"});
        }
      }
    }
    assert.deepEqual(errors,[]);
    const result={installabilityErrors:install.installabilityErrors,manifestErrors:manifest.errors,checked,jsErrors:errors};
    await fs.writeFile("tmp/qa/preview-result.json",JSON.stringify(result,null,2));
    console.log(JSON.stringify(result,null,2));
  } finally {
    await context.close();
    if (!path.resolve(profile).startsWith(qaRoot + path.sep)) throw new Error("Unexpected test profile path");
    await fs.rm(profile,{recursive:true,force:true});
  }
})().catch(e=>{console.error(e);process.exitCode=1});
