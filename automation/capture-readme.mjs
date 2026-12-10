// Captures illustrative screenshots for the README (not test evidence).
import puppeteer from 'puppeteer-core';
const CHROME = 'C:/Program Files/Google/Chrome/Application/chrome.exe';
const sleep = (ms) => new Promise(r => setTimeout(r, ms));
const b = await puppeteer.launch({ executablePath: CHROME, headless: true, defaultViewport: { width: 1366, height: 768 } });
const p = await b.newPage();
const shots = [
  ['https://steal-this-vault.vercel.app/', '../docs/img/app-home.png', 9000],
  ['https://steal-this-vault.vercel.app/#lab', '../docs/img/app-lab.png', 7000],
  ['https://mariasherlin-a.github.io/vault-qa-test-suite/', '../docs/img/summary-page.png', 2000],
];
for (const [url, out, wait] of shots) {
  await p.goto(url, { waitUntil: 'domcontentloaded', timeout: 60000 }); await sleep(wait);
  await p.screenshot({ path: out }); console.log('saved', out);
}
await b.close();
