// Automated Firefox smoke run of the CB-02/03/05/06 flows (evidence only; not manual execution).
import puppeteer from 'puppeteer-core';
import fs from 'node:fs';
const URL = process.argv[2] || 'https://steal-this-vault.vercel.app/';
const OUT = '../reports/firefox';
const FF = 'C:/Program Files/Mozilla Firefox/firefox.exe';
const sleep = (ms) => new Promise(r => setTimeout(r, ms));
const results = [];
const rec = (id, check, pass, detail) => { results.push({ id, check, pass, detail }); console.log(id, pass ? 'PASS' : 'FAIL', check, '|', detail); };
const clickText = (page, sel, re) => page.evaluate((sel, src) => {
  const rx = new RegExp(src, 'i');
  const el = [...document.querySelectorAll(sel)].find(e => rx.test(e.textContent.trim()) && e.offsetParent !== null);
  if (el) { el.scrollIntoView({ block: 'center' }); el.click(); return el.textContent.trim().slice(0, 60); }
  return null;
}, sel, re.source);

const browser = await puppeteer.launch({ browser: 'firefox', executablePath: FF, headless: true, defaultViewport: { width: 1366, height: 768 } });
const version = await browser.version();
const page = await browser.newPage();
try {
  // CB-02: home renders and goes live
  await page.goto(URL, { waitUntil: 'domcontentloaded', timeout: 60000 });
  await sleep(8000);
  const home = await page.evaluate(() => ({
    title: document.title,
    live: (document.body.innerText.match(/Live\s*·\s*block\s*[\d,]+/i) || [null])[0],
    key: /(?:[0-9a-f]{4}\s*){16}/i.test(document.body.innerText),
    scrollWidth: document.documentElement.scrollWidth, clientWidth: document.documentElement.clientWidth,
  }));
  await page.screenshot({ path: `${OUT}/CB-02-home.png` });
  rec('CB-02', 'home loads, key shown, live pill', !!home.live && home.key, JSON.stringify(home));

  // CB-03: menu -> Intruders, Esc closes (state read from the Menu button's aria-expanded)
  const menuBtn = 'button[aria-label="Open the menu"], button[aria-expanded]';
  const expanded = () => page.$eval(menuBtn, b => b.getAttribute('aria-expanded'));
  await page.click(menuBtn); await sleep(1500);
  const exp1 = await expanded();
  const l = await clickText(page, 'a', /intruders/); await sleep(3000);
  const hash = await page.evaluate(() => location.hash);
  await page.click(menuBtn); await sleep(1500);
  const exp2 = await expanded();
  await page.keyboard.press('Escape'); await sleep(1500);
  const exp3 = await expanded();
  await page.screenshot({ path: `${OUT}/CB-03-intruders.png` });
  rec('CB-03', 'menu navigates to #intruders; Esc closes menu', exp1 === 'true' && hash === '#intruders' && exp2 === 'true' && exp3 === 'false',
      `expandedAfterOpen=${exp1} link=${l} hash=${hash} reopened=${exp2} afterEsc=${exp3}`);

  // CB-05: single attack on #lab
  await page.goto(URL + '#lab', { waitUntil: 'domcontentloaded', timeout: 60000 }); await sleep(6000);
  const before = await page.evaluate(() => document.body.innerText.length);
  const tried = await page.evaluate(() => {
    const rows = [...document.querySelectorAll('li, article, div')].filter(e => /fake second signature/i.test(e.textContent) && e.querySelector('button'));
    rows.sort((a, b) => a.textContent.length - b.textContent.length);
    const b = rows[0] && [...rows[0].querySelectorAll('button')].find(x => /try it/i.test(x.textContent));
    if (!b) return null; b.scrollIntoView({ block: 'center' }); b.click(); return rows[0].textContent.trim().slice(0, 80);
  });
  await sleep(20000);
  const after = await page.evaluate(() => {
    const t = document.body.innerText;
    return { toolsError: /tools did not load/i.test(t), refused: /(refused|held)/i.test(t), details: [...document.querySelectorAll('summary, button')].some(e => /details/i.test(e.textContent)) };
  });
  await page.screenshot({ path: `${OUT}/CB-05-attack.png` });
  rec('CB-05', 'single attack returns a result, no tools error', !!tried && !after.toolsError && after.refused && after.details, `row=${tried} ${JSON.stringify(after)}`);

  // CB-06 (Firefox half): Back/Forward between views
  await page.goto(URL, { waitUntil: 'domcontentloaded' }); await sleep(5000);
  const go = (h) => page.evaluate((h) => { location.hash = h; }, h);
  const hashNow = () => page.evaluate(() => location.hash);
  const back = () => page.evaluate(() => history.back());
  const fwd = () => page.evaluate(() => history.forward());
  await go('#lab'); await sleep(2500);
  await go('#intruders'); await sleep(2500);
  await back(); await sleep(2500); const b1 = await hashNow();
  await back(); await sleep(2500); const b2 = await hashNow();
  await fwd(); await sleep(2500); const f1 = await hashNow();
  await page.screenshot({ path: `${OUT}/CB-06-forward.png` });
  rec('CB-06 (Firefox half)', 'Back x2 then Forward', b1 === '#lab' && (b2 === '' || b2 === '#top') && f1 === '#lab', `back1=${b1} back2=${b2 || '(none)'} fwd=${f1}`);
} catch (e) { rec('run', 'script error', false, String(e)); }
await browser.close();
fs.writeFileSync(`${OUT}/firefox-results.json`, JSON.stringify({ tool: 'puppeteer-core (WebDriver BiDi)', browser: version, url: URL, date: new Date().toISOString().slice(0, 10), note: 'Automated evidence only; does not count as manual execution.', results }, null, 2));
console.log('browser', version);
