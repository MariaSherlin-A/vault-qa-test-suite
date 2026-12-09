// Postman-style API checks against the live deployment: status codes, content types,
// response bodies and response times. Each check runs 5 times; the median time is reported.
// Usage: npm run api
import { mkdirSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const out = join(here, "..", "reports", "api");
mkdirSync(out, { recursive: true });

const SITE = process.env.TARGET_URL ?? "https://steal-this-vault.vercel.app/";
const RUNS = 5;

const CHECKS = [
  {
    id: "API-01",
    title: "Home page returns 200 HTML with security headers",
    request: { method: "GET", url: SITE },
    limitMs: 2000,
    assert: async (res, body) => [
      ["status is 200", res.status === 200],
      ["content-type is text/html", (res.headers.get("content-type") ?? "").includes("text/html")],
      ["page title is present", body.includes("<title>Steal This Vault</title>")],
      ["X-Content-Type-Options: nosniff", res.headers.get("x-content-type-options") === "nosniff"],
      ["Referrer-Policy set", res.headers.get("referrer-policy") === "strict-origin-when-cross-origin"],
    ],
  },
  {
    id: "API-02",
    title: "Chain proxy /lcd returns the latest block as JSON",
    request: { method: "GET", url: new URL("lcd/cosmos/base/tendermint/v1beta1/blocks/latest", SITE).href },
    limitMs: 3000,
    assert: async (res, body) => {
      let json = null;
      try {
        json = JSON.parse(body);
      } catch {}
      const height = Number(json?.block?.header?.height);
      return [
        ["status is 200", res.status === 200],
        ["content-type is application/json", (res.headers.get("content-type") ?? "").includes("application/json")],
        ["block height is a positive number", Number.isFinite(height) && height > 0],
        ["chain id is qorechain-diana", json?.block?.header?.chain_id === "qorechain-diana"],
      ];
    },
  },
  {
    id: "API-03",
    title: "Unknown path falls back to the app (SPA rewrite), not a 404 page",
    request: { method: "GET", url: new URL("this-page-does-not-exist", SITE).href },
    limitMs: 2000,
    assert: async (res, body) => [
      ["status is 200", res.status === 200],
      ["serves the app shell", body.includes('<div id="root">')],
    ],
  },
];

const median = (xs) => [...xs].sort((a, b) => a - b)[Math.floor(xs.length / 2)];
const results = [];

for (const c of CHECKS) {
  const times = [];
  let last = null;
  for (let i = 0; i < RUNS; i++) {
    const t0 = performance.now();
    const res = await fetch(c.request.url, { method: c.request.method, headers: { "cache-control": "no-cache" } });
    const body = await res.text();
    times.push(Math.round(performance.now() - t0));
    last = { res, body };
  }
  const asserts = (await c.assert(last.res, last.body)).map(([name, ok]) => ({ name, ok }));
  const med = median(times);
  asserts.push({ name: `median response time ≤ ${c.limitMs} ms (got ${med} ms)`, ok: med <= c.limitMs });
  const status = asserts.every((a) => a.ok) ? "Pass" : "Fail";
  results.push({ id: c.id, title: c.title, request: c.request, httpStatus: last.res.status, timesMs: times, medianMs: med, asserts, status });
  console.log(`${c.id} ${status}  ${last.res.status}  median ${med} ms  ${c.title}`);
  for (const a of asserts) console.log(`   ${a.ok ? "✔" : "✘"} ${a.name}`);
}

const report = { ranAt: new Date().toISOString(), runsPerCheck: RUNS, node: process.version, results };
writeFileSync(join(out, "api-results.json"), JSON.stringify(report, null, 2));
