// Read-only browser smoke test on the freshly seeded local demo.
const {chromium} = require("playwright");
const fs = require("node:fs");
const path = require("node:path");
const assert = require("node:assert/strict");
const routes = [
  "/", "/student/1/", "/student/1/profil/", "/student/2/finance/",
  "/student/1/lekce/", "/student/novy/", "/student/2/platba/", "/sluzby/",
  "/sluzby/nova/", "/sluzby/1/", "/prehledy/", "/prehledy/rok/",
  "/prehledy/nezaplaceno/", "/ucet/", "/ucet/heslo/", "/ucet/zrusit/",
  "/platba/1/", "/lekce/13/uhrada/", "/lekce/1/smazat/", "/student/8/"
];

(async()=>{
  const browser = await chromium.launch({channel:process.env.CHROME_CHANNEL || "chrome"});
  try {
    const page = await browser.newPage({baseURL:"http://127.0.0.1:8011"});
    const errors = [];
    page.on("pageerror", e=>errors.push(e.message));
    const [email,pw] = fs.readFileSync(path.join(__dirname,"demo-access.txt"),"utf8").trim().split(/\s+/);
    await page.goto("/");
    await page.fill("#id_username",email);
    await page.fill("#id_password",pw);
    await page.click(".auth .button");
    await page.waitForURL("http://127.0.0.1:8011/");
    for(const url of routes){
      const response=await page.goto(url);
      assert(response.ok(),url);
      await page.evaluate(()=>document.fonts.ready);
      for(const width of [320,390,768,1440]){
        await page.setViewportSize({width,height:840});
        const ok = await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth &&
          [...document.images].every(i=>i.naturalWidth>0) &&
          [...document.querySelectorAll("input,textarea,select")].every(i=>!i.offsetWidth || i.getBoundingClientRect().right<=innerWidth));
        assert(ok,url+" "+width);
      }
    }
    page.setDefaultTimeout(5000);
    await page.goto("/student/1/profil/");
    const toggle=page.locator(".nav-toggle"), nav=page.locator("#main-nav");
    for(const width of [320,390,680,681,1440]){
      await page.setViewportSize({width,height:820});
      assert.equal(await toggle.isVisible(),width<=680);
      assert.equal(await nav.isVisible(),width>680);
      assert(await page.locator(".tabs").isVisible());
      if(width>680) continue;
      const before=await page.locator(".hero").boundingBox();
      await toggle.click();
      assert(await nav.isVisible());
      assert.equal(await nav.locator("[aria-current]").innerText(),"Studenti");
      assert.deepEqual(await page.locator(".hero").boundingBox(),before);
      await page.keyboard.press("Tab");
      await page.keyboard.press("Escape");
      assert(await nav.isHidden());
      await toggle.click();
      await page.locator("main").click({position:{x:10,y:15}});
      assert(await nav.isHidden());
    }
    await page.setViewportSize({width:390,height:820});
    await toggle.click();
    await nav.getByText("Služby").click();
    await page.waitForURL("**/sluzby/");
    assert(await nav.isHidden());
    for(const width of [320,390,1440]){
      await page.setViewportSize({width,height:820});
      await page.goto("/");
      const field=page.locator("[name=q]");
      await field.fill("nOVAk");
      await page.waitForFunction(()=>document.querySelector("#student-2").hidden);
      assert(await page.locator("#student-1").isVisible());
      assert(await field.evaluate(e=>document.activeElement===e));
      await page.click("#student-1");
      await page.click(".tabs a:nth-child(3)");
      await page.click(".back");
      assert.equal(await field.inputValue(),"nOVAk");
      await page.click(".clear-search");
      assert(await page.locator("#student-2").isVisible());
      await field.fill("zzzzz");
      await page.locator("#empty-roster").waitFor();
      await field.clear();
      assert(await page.locator("#student-2").isVisible());
      await page.goto("/prehledy/nezaplaceno/");
      await page.click("details.block summary");
      await page.locator("[id^=entry-]").first().click();
      await page.click(".back");
      assert(await page.locator("details.block[open]").isVisible());
      await page.goto("/prehledy/nezaplaceno/");
      await page.click("#student-1");
      await page.click(".tabs a:nth-child(1)");
      await page.click(".tabs a:nth-child(2)");
      await page.click("#lesson-1 summary");
      assert.equal(await page.locator(".charge[open] .candidate").count(),2);
      await page.click("#lesson-2 summary");
      assert.equal(await page.locator(".charge[open]").count(),1);
      await page.click("#lesson-2 .button");
      assert.equal(Number(await page.inputValue("#id_amount")),600);
      assert.equal(await page.locator("[name=pick]:checked").first().inputValue(),"lesson-2");
      assert.equal(await page.locator(".allocation input[type=number]").count(),0);
      await page.click("#all");
      assert(await page.locator(".actions .button").isDisabled());
      await page.fill("#id_amount","6000");
      assert(await page.locator(".actions .button").isEnabled());
      await page.click(".back");
      await page.click(".back");
      assert.equal(new URL(page.url()).pathname,"/prehledy/nezaplaceno/");
      await page.click("#student-2");
      await page.click("#lesson-13 summary");
      assert.equal(await page.locator(".charge[open] .candidate").count(),0);
      await page.click("#service-2 summary");
      assert.equal(await page.locator(".charge[open] .candidate").count(),1);
      await page.click(".service-link");
      await page.click(".primary a");
      await page.click(".back");
      await page.click(".back");
      assert.equal(new URL(page.url()).pathname,"/student/2/finance/");
      await page.click(".primary a");
      assert.equal(await page.inputValue("#id_amount"),"");
      assert.equal(await page.locator("[name=pick]:checked").count(),0);
      await page.goto("/student/2/lekce/");
      await page.check("#paid");
      assert(!await page.isVisible("#chooser"));
      await page.fill("#id_price","250");
      assert(await page.isVisible("#chooser"));
      assert.equal(await page.locator("#fund option[data-student]").count(),1);
      assert.equal(await page.locator("#finance").count(),0);
      await page.goto("/prehledy/");
      await page.click("details.block summary");
      await page.click("#student-1");
      await page.click(".back");
      assert(await page.locator("details.block[open]").isVisible());
    }
    await page.evaluate(()=>navigator.serviceWorker.ready.then(()=>true));
    await page.context().setOffline(true);
    await page.goto("/student/1/");
    assert(await page.locator("body").innerText().then(s=>s.includes("Jste offline")));
    assert.deepEqual(errors,[]);
    console.log("OK",routes.length*4,"layouts, search, full payments, navigation, offline");
  } finally { await browser.close(); }
})().catch(err=>{console.error(err);process.exitCode=1;});
