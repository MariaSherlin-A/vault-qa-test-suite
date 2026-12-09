// Runs axe-core (WCAG 2.0/2.1 A and AA rules) on every view of the live site,
// at a desktop and a mobile viewport, and saves the raw results plus a summary.
// Usage: npm run axe            (needs Google Chrome installed)
//        node axe.mjs <url> <name>   to scan a single page (used for the GitHub Pages summary)
import { mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { createRequire } from "node:module";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import puppeteer from "puppeteer-core";

const require = createRequire(import.meta.url);
const here = dirname(fileURLToPath(import.meta.url));
const out = join(here, "..", "reports", "axe");
mkdirSync(out, { recursive: true });

const CHROME = process.env.CHROME_PATH ?? "C:/Program Files/Google/Chrome/Application/chrome.exe";
const BASE = process.env.TARGET_URL ?? "https://steal-this-vault.vercel.app/";
const axeSource = readFileSync(require.resolve("axe-core/axe.min.js"), "utf8");
const TAGS = ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "best-practice"];

const single = process.argv[2] ? [{ name: process.argv[3] ?? "page", url: process.argv[2] }] : null;
const PAGES = single ?? [
  { name: "home", url: BASE },
  { name: "lab", url: `${BASE}#lab` },
  { name: "intruders", url: `${BASE}#intruders` },
  { name: "technical", url: `${BASE}#technical` },
];
const VIEWPORTS = [
  { form: "desktop", width: 1366, height: 768, isMobile: false, hasTouch: false, deviceScaleFactor: 1 },
  { form: "mobile", width: 412, height: 915, isMobile: true, hasTouch: true, deviceScaleFactor: 2.625 },
];

const browser = await puppeteer.launch({ executablePath: CHROME, headless: true, args: ["--no-first-run"] });
const summary = { scannedAt: new Date().toISOString(), axeVersion: null, tags: TAGS, runs: [] };

try {
  for (const vp of VIEWPORTS) {
    for (const p of PAGES) {
      const page = await browser.newPage();
      await page.setViewport(vp);
      await page.goto(p.url, { waitUntil: "networkidle2", timeout: 60000 });
      // the site shows a loading screen first; wait until it is gone, then let live data settle
      await page.waitForFunction(() => !document.querySelector(".loader") || getComputedStyle(document.querySelector(".loader")).visibility === "hidden" || getComputedStyle(document.querySelector(".loader")).display === "none", { timeout: 20000 }).catch(() => {});
      await new Promise((r) => setTimeout(r, 4000));
      // scroll through the page so scroll-triggered sections render, then back to the top
      await page.evaluate(async () => {
        for (let y = 0; y < document.body.scrollHeight; y += 600) {
          window.scrollTo(0, y);
          await new Promise((r) => setTimeout(r, 120));
        }
        window.scrollTo(0, 0);
      });
      await new Promise((r) => setTimeout(r, 1500));
      await page.evaluate(axeSource);
      const result = await page.evaluate((tags) => window.axe.run(document, { runOnly: { type: "tag", values: tags }, resultTypes: ["violations", "incomplete"] }), TAGS);
      summary.axeVersion = result.testEngine.version;
      const file = `axe-${vp.form}-${p.name}.json`;
      writeFileSync(join(out, file), JSON.stringify(result, null, 2));
      const violations = result.violations.map((v) => ({
        id: v.id,
        impact: v.impact,
        help: v.help,
        tags: v.tags.filter((t) => t.startsWith("wcag") || t === "best-practice"),
        nodes: v.nodes.length,
        targets: v.nodes.slice(0, 5).map((n) => n.target.join(" ")),
      }));
      const incomplete = result.incomplete.map((v) => ({ id: v.id, impact: v.impact, help: v.help, nodes: v.nodes.length }));
      summary.runs.push({ form: vp.form, page: p.name, url: p.url, file, violations, incomplete });
      console.log(`${vp.form.padEnd(7)} ${p.name.padEnd(10)} violations: ${violations.length}  needs review: ${incomplete.length}`);
      await page.close();
    }
  }
} finally {
  await browser.close();
}

const name = single ? `summary-${PAGES[0].name}.json` : "summary.json";
writeFileSync(join(out, name), JSON.stringify(summary, null, 2));
console.log(JSON.stringify(summary.runs.map((r) => ({ form: r.form, page: r.page, violations: r.violations.map((v) => `${v.id} (${v.impact}, ${v.nodes})`) })), null, 2));
