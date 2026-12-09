// Runs Lighthouse against the live site, desktop and mobile, and saves HTML + JSON reports.
// Usage: npm run lighthouse   (needs Google Chrome installed)
import { execFileSync } from "node:child_process";
import { mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const URL = process.env.TARGET_URL ?? "https://steal-this-vault.vercel.app/";
const here = dirname(fileURLToPath(import.meta.url));
const out = join(here, "..", "reports", "lighthouse");
mkdirSync(out, { recursive: true });

const bin = join(here, "node_modules", "lighthouse", "cli", "index.js");
const summary = [];

for (const form of ["desktop", "mobile"]) {
  const base = join(out, `lighthouse-${form}`);
  const args = [
    bin,
    URL,
    "--output=html",
    "--output=json",
    `--output-path=${base}`,
    "--only-categories=performance,accessibility,best-practices,seo",
    "--chrome-flags=--headless=new --no-first-run",
    "--quiet",
  ];
  if (form === "desktop") args.push("--preset=desktop");
  console.log(`Lighthouse (${form}) → ${URL}`);
  execFileSync(process.execPath, args, { stdio: "inherit" });

  const report = JSON.parse(readFileSync(`${base}.report.json`, "utf8"));
  const scores = Object.fromEntries(
    Object.entries(report.categories).map(([k, v]) => [k, Math.round(v.score * 100)]),
  );
  const failedA11y = report.categories.accessibility.auditRefs
    .map((r) => report.audits[r.id])
    .filter((a) => a.score !== null && a.score < 1 && a.scoreDisplayMode === "binary")
    .map((a) => ({ id: a.id, title: a.title, items: a.details?.items?.length ?? 0 }));
  summary.push({
    form,
    fetchTime: report.fetchTime,
    lighthouseVersion: report.lighthouseVersion,
    userAgent: report.environment?.networkUserAgent,
    scores,
    metrics: {
      FCP: report.audits["first-contentful-paint"]?.displayValue,
      LCP: report.audits["largest-contentful-paint"]?.displayValue,
      TBT: report.audits["total-blocking-time"]?.displayValue,
      CLS: report.audits["cumulative-layout-shift"]?.displayValue,
      SpeedIndex: report.audits["speed-index"]?.displayValue,
    },
    failedAccessibilityAudits: failedA11y,
  });
}

writeFileSync(join(out, "summary.json"), JSON.stringify(summary, null, 2));
console.log(JSON.stringify(summary, null, 2));
