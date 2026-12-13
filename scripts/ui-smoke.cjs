/* Creates one isolated test account. TEST_INCLUDE_DEMO=0 also works on production. */
const { chromium } = require(process.env.PLAYWRIGHT_PACKAGE || "playwright");
const assert = require("node:assert/strict");
const fs = require("node:fs/promises");
const path = require("node:path");
const base = process.env.TEST_BASE_URL || "http://127.0.0.1:8000";
const output = path.resolve("tmp/qa");

(async () => {
  await fs.mkdir(output, {recursive: true});
  const browser = await chromium.launch({headless: true, ...(process.env.TEST_BROWSER_PATH ? {executablePath: process.env.TEST_BROWSER_PATH} : {})});
  const context = await browser.newContext({viewport: {width: 1440, height: 1050}, locale: "cs-CZ"});
  const page = await context.newPage();
  const errors = [];
  const serverErrors = [];
  const results = [];
  const username = `ui_test_${Date.now()}`;
  page.on("pageerror", error => errors.push(error.message));
  page.on("response", response => {if (response.status() >= 500) serverErrors.push(`${response.status()} ${response.url()}`);});
  page.on("dialog", dialog => dialog.accept());
  async function overflow() {
    const overflow = await page.evaluate(() => ({width: innerWidth, scroll: document.documentElement.scrollWidth,
      nodes: [...document.querySelectorAll("body *")].filter(e => e.getBoundingClientRect().right > innerWidth + 1)
        .slice(0, 15).map(e => ({tag: e.tagName, class: e.className?.baseVal ?? e.className, right: e.getBoundingClientRect().right}))}));
    assert.ok(overflow.scroll <= overflow.width + 1, `Horizontal page overflow: ${page.url()} ${JSON.stringify(overflow)}`);
  }
  async function screenshot(name) {
    await page.evaluate(() => document.fonts.ready);
    await overflow();
    await page.screenshot({path: path.join(output, name + ".png"), fullPage: true, animations: "disabled"});
  }
  try {
    await page.goto(base + "/prihlaseni/");
    await screenshot("login-desktop");
    if (process.env.TEST_INCLUDE_DEMO !== "0") {
    await page.getByLabel("Přihlašovací jméno", {exact: true}).fill("demo");
    await page.getByLabel("Heslo", {exact: true}).fill("HolaDemo2026!");
    await page.getByRole("button", {name: "Přihlásit se", exact: true}).click();
    await page.waitForURL(base + "/");
    await screenshot("dashboard-desktop");
    results.push("Demo login and dashboard render");
    await page.goto(base + "/studenti/");
    await screenshot("students-desktop");
    await page.getByLabel("Hledat studenta").fill("Klára");
    await page.waitForFunction(() => document.querySelectorAll(".student-card").length === 1);
    assert.ok((await page.locator("#student-results").innerText()).includes("Klára Veselá"));
    results.push("HTMX student search");
    await page.locator(".student-card-main").click();
    await screenshot("student-desktop");
    await page.goto(base + "/finance/");
    await screenshot("finance-desktop");
    await page.setViewportSize({width: 390, height: 844});
    await page.goto(base + "/");
    await screenshot("dashboard-mobile");
    await page.getByRole("button", {name: "Otevřít navigaci"}).click();
    assert.equal(await page.getByRole("button", {name: "Otevřít navigaci"}).getAttribute("aria-expanded"), "true");
    await page.locator(".main-nav").getByRole("link", {name: "Studenti", exact: true}).click();
    await screenshot("students-mobile");
    results.push("Mobile navigation and overflow checks at 390px");
    await page.getByRole("button", {name: "Otevřít navigaci"}).click();
    await page.getByRole("button", {name: "Odhlásit se", exact: true}).click();
    await page.waitForURL(base + "/prihlaseni/");
    await screenshot("login-mobile");
    }
    await page.setViewportSize({width: 1440, height: 1050});
    await page.getByRole("link", {name: "Vytvořit vlastní účet"}).click();
    await page.getByLabel("Vaše jméno").fill("Test UI");
    await page.locator("#id_username").fill(username);
    await page.locator("#id_password1").fill("BrowserTestPassword2026!");
    await page.locator("#id_password2").fill("BrowserTestPassword2026!");
    await page.getByRole("button", {name: "Vytvořit účet", exact: true}).click();
    await page.waitForURL(base + "/studenti/novy/");
    results.push("Registration opens an empty private account");
    await page.getByLabel("Jméno studenta", {exact: false}).fill("UI Test Student");
    await page.getByLabel("Obvyklá cena lekce", {exact: false}).fill("720");
    await page.getByLabel("Délka lekce", {exact: false}).fill("45");
    await page.getByLabel("Náš cíl", {exact: false}).fill("Připravit se na cestu do Valencie.");
    await page.waitForFunction(() => document.querySelector("#draft-status").textContent.includes("uložen"));
    await page.evaluate(() => navigator.serviceWorker.ready);
    await context.setOffline(true);
    await page.getByLabel("Poznámky", {exact: true}).fill("Offline koncept se nesmí ztratit.");
    await page.waitForFunction(() => document.querySelector("#draft-status").textContent.includes("uložen"));
    await page.getByRole("button", {name: "Uložit studenta", exact: true}).click();
    assert.ok(page.url().endsWith("/studenti/novy/"));
    await page.waitForFunction(() => document.querySelector("#draft-status").textContent.includes("offline"));
    assert.ok((await page.locator("#draft-status").innerText()).includes("offline"));
    await context.setOffline(false);
    await page.reload();
    await page.getByRole("button", {name: "Obnovit koncept"}).click();
    assert.equal(await page.getByLabel("Poznámky", {exact: true}).inputValue(), "Offline koncept se nesmí ztratit.");
    assert.equal(await page.getByLabel("Jméno studenta", {exact: false}).inputValue(), "UI Test Student");
    await screenshot("student-form-desktop");
    await page.getByRole("button", {name: "Uložit studenta", exact: true}).click();
    await page.waitForURL(/\/studenti\/\d+\/$/);
    const studentUrl = page.url();
    results.push("Offline draft save, reload, explicit restore and server save");
    await page.goto(base + "/studenti/novy/");
    await page.waitForTimeout(500);
    assert.equal(await page.locator("#draft-banner").isVisible(), false);
    await page.goto(studentUrl);
    await page.getByRole("link", {name: "Zapsat lekci", exact: true}).click();
    assert.equal(Number(await page.getByLabel("Cena lekce", {exact: false}).inputValue()), 720);
    assert.equal(Number(await page.getByLabel("Délka (min)", {exact: false}).inputValue()), 45);
    await page.getByLabel("Probíraný obsah", {exact: true}).fill("Ser a estar v praxi");
    await page.getByLabel("Domácí úkol", {exact: true}).fill("Pět vět o rodině.");
    await page.setViewportSize({width: 390, height: 844});
    await screenshot("lesson-form-mobile");
    await page.getByRole("button", {name: "Uložit lekci", exact: true}).click();
    await page.waitForURL(/\/lekce\/\d+\/$/);
    await screenshot("lesson-mobile");
    results.push("Create lesson with student's price/duration and homework");
    await page.setViewportSize({width: 1440, height: 1050});
    await page.goto(studentUrl);
    await page.getByRole("link", {name: "Zapsat platbu", exact: true}).click();
    await page.getByLabel("Přijatá částka", {exact: false}).fill("1000");
    await page.getByRole("button", {name: "Uložit platbu", exact: true}).click();
    await page.waitForURL(/\/finance\/platby\/\d+\/$/);
    await page.getByLabel("Lekce nebo služba k úhradě", {exact: false}).selectOption({index: 1});
    await page.getByLabel("Přiřadit částku", {exact: false}).fill("720");
    await page.getByRole("button", {name: "Přiřadit úhradu", exact: true}).click();
    await page.waitForLoadState("networkidle");
    assert.ok((await page.locator(".balance-card").innerText()).includes("280 Kč"));
    await screenshot("payment-desktop");
    await page.getByRole("button", {name: "Zrušit přiřazení", exact: true}).click();
    await page.waitForLoadState("networkidle");
    assert.equal(await page.locator(".allocation-row").count(), 0);
    results.push("Allocate payment and release it back to credit");
    await page.getByRole("link", {name: "Stornovat platbu", exact: true}).click();
    await page.getByRole("button", {name: "Stornovat platbu", exact: true}).click();
    await page.waitForLoadState("networkidle");
    assert.ok((await page.locator(".page-heading").innerText()).includes("Stornováno"));
    results.push("Payment reversal preserves its record");
    await page.goto(base + "/finance/");
    const downloadPromise = page.waitForEvent("download");
    await page.getByRole("link", {name: "Export celého účtu"}).click();
    const download = await downloadPromise;
    assert.ok(download.suggestedFilename().endsWith(".zip"));
    results.push("Download account export");
    const cachedPrivate = await page.evaluate(async () => {
      const keys = await caches.keys();
      const urls = (await Promise.all(keys.map(async key => (await (await caches.open(key)).keys()).map(r => new URL(r.url).pathname)))).flat();
      return urls.filter(url => !url.startsWith("/static/"));
    });
    assert.deepEqual(cachedPrivate, []);
    await context.setOffline(true);
    await page.goto(base + "/studenti/");
    assert.ok((await page.locator("h1").innerText()).includes("bez připojení"));
    results.push("Offline fallback and no private pages in service-worker cache");
    await context.setOffline(false);
    assert.deepEqual(errors, [], "Browser JavaScript errors");
    assert.deepEqual(serverErrors, [], "Server errors in browser flow");
    await fs.writeFile(path.join(output, "result.json"), JSON.stringify({passed: results, createdUser: username, errors, serverErrors}, null, 2));
    console.log(JSON.stringify({passed: results, createdUser: username, screenshots: output}, null, 2));
  } catch (error) {
    await page.screenshot({path: path.join(output, "failure.png"), fullPage: true}).catch(() => {});
    await fs.writeFile(path.join(output, "result.json"), JSON.stringify({passed: results, createdUser: username, error: error.message, errors, serverErrors}, null, 2));
    throw error;
  } finally {
    await browser.close();
  }
})().catch(error => { console.error(error); process.exitCode = 1; });
