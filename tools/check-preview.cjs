// Smoke test for a running local Studio project. Pass the full #project/... URL.
const assert = require("node:assert/strict");
const { randomUUID } = require("node:crypto");

async function checkPreview(address) {
  const url = new URL(address);
  const project = url.hash.match(/^#project\/([^?]+)/)?.[1];
  assert(project, "Pass a Studio URL including #project/<name>");
  const puppeteer = require(process.env.PPTR || "puppeteer-core");
  const browser = await puppeteer.launch(process.env.CHROME
    ? { executablePath: process.env.CHROME }
    : { channel: "chrome" });
  try {
    const page = await browser.newPage();
    const errors = [];
    page.on("pageerror", error => errors.push(error.message));
    page.on("console", message => {
      if (message.type() === "error") errors.push(message.text());
    });

    const key = "preview-check-" + randomUUID();
    for (let pass = 0; pass < 2; pass++) {
      if (pass === 0) await page.goto(url.href, { waitUntil: "domcontentloaded" });
      else await page.reload({ waitUntil: "domcontentloaded" });
      const frame = await page.waitForFrame(f =>
        f.parentFrame() && f.url().includes(`/api/projects/${project}/preview/`));
      await frame.waitForFunction(() => {
        const root = document.querySelector("[data-composition-id]");
        return document.readyState === "complete" && !!window.__timelines?.[root?.dataset.compositionId];
      });
      const state = await frame.evaluate(key => {
        if (self === top || self.origin !== "null") throw Error("Expected an isolated Studio iframe");
        const store = window.localStorage;
        const fresh = store.getItem(key) === null;
        store.setItem(key, 123);
        const value = store.getItem(key);
        const listed = Array.from({ length: store.length }, (_, i) => store.key(i)).includes(key);
        store.removeItem(key);
        const removed = store.getItem(key) === null;
        if (fresh) store.setItem(key, "discard-on-reload");
        return { fresh, value, listed, removed };
      }, key);
      assert.deepEqual(state, { fresh: true, value: "123", listed: true, removed: true });
      const isolated = await page.evaluate(key =>
        localStorage instanceof Storage && localStorage.getItem(key) === null, key);
      assert(isolated, "The editor should keep its own native storage");
    }
    assert.deepEqual(errors, []);
    console.log("Studio loaded and reloaded with isolated storage and no console errors.");
  } finally {
    await browser.close();
  }
}

checkPreview(process.argv[2]).catch(error => {
  console.error(error);
  process.exitCode = 1;
});
