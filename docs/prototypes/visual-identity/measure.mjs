// Measures the prototypes in the system Chrome: weight, mobile LCP and CLS, computed
// contrast, keyboard path, overflow, reduced motion, no-JS rendering, fold heights, and the
// screenshots in screenshots/. The prototype toolbar is stripped from the HTML and its files
// are blocked, so no number includes it.
//
// playwright-core is not a project dependency. Install it in any folder outside the
// repository and point PW_DIR at that folder; serve the repository root first:
//   python -m http.server 8781 --bind 127.0.0.1          (from the repository root)
//   PW_DIR=/path/with/node_modules node docs/prototypes/visual-identity/measure.mjs [out.json]
// PW_DIR defaults to the current folder. The results go to measure-results.json in this
// folder (git-ignored) unless a path is given.
import { createRequire } from "node:module";
import { readFileSync, writeFileSync, mkdirSync, statSync, rmSync, readdirSync } from "node:fs";
import { dirname, join, resolve, sep } from "node:path";
import { fileURLToPath } from "node:url";
import { gzipSync, brotliCompressSync, constants } from "node:zlib";

const { chromium } = createRequire(resolve(process.env.PW_DIR ?? process.cwd(), "noop.js"))(
  "playwright-core",
);
const here = dirname(fileURLToPath(import.meta.url));
const repo = join(here, "../../..");
const origin = process.env.ORIGIN ?? "http://127.0.0.1:8781";
const base = `${origin}/docs/prototypes/visual-identity`;
const shots = join(here, "screenshots");
mkdirSync(shots, { recursive: true });
const DIRS = ["combined", "a-drawing-sheet", "b-product-console", "c-editorial"];
const PAGES = { home: "index.html", case: "work-quizlive.html" };
const RUNS = Number(process.env.RUNS ?? 5);
// Waits, in milliseconds.
const SETTLE_MS = 800; // after load, for late requests
const REPLAY_MS = 8000; // the replay plays: layout shifts during it are counted
const STILL_MS = 3000; // reduced motion: nothing may change in this time
const START_MS = 500; // normal motion: let the replay start
const PLAY_MS = 5000; // normal motion: the timer must count down meanwhile
const PAINT_MS = 300; // no script: let the page paint before the capture
const MARK = /<!-- prototype-toolbar:start -->[\s\S]*?<!-- prototype-toolbar:end -->\n?/g;

const browser = await chromium.launch({ channel: "chrome", headless: true });

// Serve each page without the toolbar markup and without its files.
async function context(options = {}) {
  const ctx = await browser.newContext({ deviceScaleFactor: 1, ...options });
  await ctx.route(/toolbar\.(js|css)$|assets\/theme\.css$/, (r) => r.abort());
  await ctx.route(/\.html$/, async (route) => {
    const res = await route.fetch();
    const body = (await res.text()).replace(MARK, "");
    await route.fulfill({ response: res, body, headers: { ...res.headers(), "content-length": String(Buffer.byteLength(body)) } });
  });
  return ctx;
}

const mobile = { viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true };
const desktop = { viewport: { width: 1440, height: 900 } };
const median = (xs) => [...xs].sort((a, b) => a - b)[Math.floor(xs.length / 2)];

// Size of a file the page fetched from the served repository; anything else is not counted
// (and would be a finding: the pages fetch nothing from another origin).
function sizeOf(url, kind) {
  const parsed = new URL(url);
  if (parsed.origin !== origin) return null;
  const root = resolve(repo);
  const path = resolve(root, decodeURIComponent(parsed.pathname).replace(/^\//, ""));
  if (path !== root && !path.startsWith(root + sep)) return null;
  let raw = readFileSync(path);
  if (url.endsWith(".html")) raw = Buffer.from(raw.toString("utf8").replace(MARK, ""));
  if (kind === "font") return { raw: raw.length, gzip: raw.length, brotli: raw.length };
  return {
    raw: raw.length,
    gzip: gzipSync(raw, { level: 9 }).length,
    brotli: brotliCompressSync(raw, { params: { [constants.BROTLI_PARAM_QUALITY]: 11 } }).length,
  };
}

async function weight(url) {
  const ctx = await context({ ...mobile, reducedMotion: "no-preference" });
  const page = await ctx.newPage();
  const seen = [];
  page.on("requestfinished", (r) => seen.push({ url: r.url(), type: r.resourceType() }));
  await page.goto(url, { waitUntil: "load" });
  await page.waitForTimeout(SETTLE_MS);
  await ctx.close();
  const foreign = seen.filter((r) => sizeOf(r.url, r.type) === null).map((r) => r.url);
  const files = seen
    .filter((r) => sizeOf(r.url, r.type) !== null)
    .map((r) => ({ file: r.url.replace(base, ""), type: r.type, ...sizeOf(r.url, r.type) }));
  const sum = (k) => files.reduce((a, f) => a + f[k], 0);
  return { files, foreign, raw: sum("raw"), gzip: sum("gzip"), brotli: sum("brotli") };
}

// Lighthouse's mobile profile applied through DevTools: 4x CPU, "slow 4G" (562.5 ms RTT,
// 1.4746 Mbit/s down, 675 kbit/s up). The server sends files uncompressed, so this is
// pessimistic for the bytes on the wire.
async function vitals(url) {
  const ctx = await context({ ...mobile, reducedMotion: "no-preference" });
  const page = await ctx.newPage();
  await page.addInitScript(() => {
    window.__lcp = 0;
    window.__cls = 0;
    window.__lcpNode = "";
    new PerformanceObserver((list) => {
      for (const e of list.getEntries()) {
        window.__lcp = e.startTime;
        window.__lcpNode = e.element ? `${e.element.tagName.toLowerCase()}.${e.element.className}` : "";
      }
    }).observe({ type: "largest-contentful-paint", buffered: true });
    new PerformanceObserver((list) => {
      for (const e of list.getEntries()) if (!e.hadRecentInput) window.__cls += e.value;
    }).observe({ type: "layout-shift", buffered: true });
  });
  const cdp = await ctx.newCDPSession(page);
  await cdp.send("Network.enable");
  await cdp.send("Network.setCacheDisabled", { cacheDisabled: true });
  await cdp.send("Network.emulateNetworkConditions", {
    offline: false,
    latency: 562.5,
    downloadThroughput: (1.6 * 1024 * 1024 * 0.9) / 8,
    uploadThroughput: (750 * 1024 * 0.9) / 8,
  });
  await cdp.send("Emulation.setCPUThrottlingRate", { rate: 4 });
  await page.goto(url, { waitUntil: "load" });
  await page.waitForTimeout(REPLAY_MS);
  const result = await page.evaluate(() => ({ lcp: window.__lcp, cls: window.__cls, node: window.__lcpNode }));
  await ctx.close();
  return result;
}

// Every visible text element against its effective background, in the computed colours.
async function contrast(url, scheme, viewport) {
  const ctx = await context({ viewport, colorScheme: scheme, reducedMotion: "reduce" });
  const page = await ctx.newPage();
  await page.goto(url, { waitUntil: "load" });
  await page.evaluate(() => document.fonts.ready);
  const out = await page.evaluate(() => {
    const cv = document.createElement("canvas");
    cv.width = cv.height = 1;
    const cx = cv.getContext("2d", { willReadFrequently: true });
    const rgb = (css) => {
      cx.clearRect(0, 0, 1, 1);
      cx.fillStyle = "#000";
      cx.fillStyle = css;
      cx.fillRect(0, 0, 1, 1);
      const [r, g, b, a] = cx.getImageData(0, 0, 1, 1).data;
      return { r, g, b, a };
    };
    const lum = ({ r, g, b }) => {
      const f = (v) => ((v /= 255) <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4);
      return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b);
    };
    const bgOf = (el) => {
      for (let n = el; n; n = n.parentElement) {
        const c = rgb(getComputedStyle(n).backgroundColor);
        if (c.a === 255) return c;
        if (c.a !== 0) return null;
      }
      return rgb(getComputedStyle(document.documentElement).backgroundColor);
    };
    const name = (el) => {
      const id = el.id ? `#${el.id}` : "";
      const cls = typeof el.className === "string" && el.className ? `.${el.className.trim().split(/\s+/).join(".")}` : "";
      return `${el.tagName.toLowerCase()}${id}${cls}: "${el.textContent.trim().slice(0, 40)}"`;
    };
    const rows = [];
    for (const el of document.querySelectorAll("body *")) {
      if (el.closest(".proto-sr, script, style")) continue;
      const own = [...el.childNodes].some((n) => n.nodeType === 3 && n.textContent.trim());
      if (!own) continue;
      const st = getComputedStyle(el);
      const box = el.getBoundingClientRect();
      if (st.visibility !== "visible" || box.width === 0 || box.height === 0 || st.opacity === "0") continue;
      const svg = el instanceof SVGElement;
      const fg = rgb(svg ? st.fill : st.color);
      const bg = bgOf(svg ? el.closest(".figure-frame") ?? el : el);
      if (!bg || fg.a !== 255) {
        rows.push({ el: name(el), ratio: 0, note: "translucent" });
        continue;
      }
      const [hi, lo] = [lum(fg), lum(bg)].sort((a, b) => b - a);
      rows.push({ el: name(el), ratio: Math.round(((hi + 0.05) / (lo + 0.05)) * 100) / 100 });
    }
    rows.sort((a, b) => a.ratio - b.ratio);
    return { count: rows.length, lowest: rows.slice(0, 3), failing: rows.filter((r) => r.ratio < 4.5) };
  });
  await ctx.close();
  return out;
}

async function keyboard(url) {
  const ctx = await context({ ...desktop, reducedMotion: "reduce" });
  const page = await ctx.newPage();
  await page.goto(url, { waitUntil: "load" });
  const stops = [];
  for (let i = 0; i < 80; i += 1) {
    await page.keyboard.press("Tab");
    const s = await page.evaluate(() => {
      const el = document.activeElement;
      if (!el || el === document.body) return null;
      const st = getComputedStyle(el);
      const box = el.getBoundingClientRect();
      const label = (el.getAttribute("aria-label") || el.textContent || "").trim().replace(/\s+/g, " ").slice(0, 48);
      return {
        label: `${el.tagName.toLowerCase()}${el.getAttribute("role") ? `[role=${el.getAttribute("role")}]` : ""} "${label}"`,
        visible: st.outlineStyle !== "none" && parseFloat(st.outlineWidth) >= 2,
        target: Math.round(box.width) >= 44 && Math.round(box.height) >= 44,
        inline: el.closest("p, li") !== null && el.classList.contains("link") && !el.classList.contains("link-tap"),
        size: `${Math.round(box.width)}x${Math.round(box.height)}`,
      };
    });
    if (!s || (stops.length && s.label === stops[0].label)) break;
    stops.push(s);
  }
  await ctx.close();
  return stops;
}

async function behaviour(url, isCase) {
  const out = {};
  for (const width of [320, 360, 390, 768, 1024, 1100]) {
    const ctx = await context({ viewport: { width, height: 800 }, isMobile: width < 500, reducedMotion: "reduce" });
    const page = await ctx.newPage();
    await page.goto(url, { waitUntil: "load" });
    out[`overflow${width}`] = await page.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth);
    await ctx.close();
  }
  const read = (page) =>
    page.evaluate(() => {
      const root = document.querySelector("[data-ql-replay]");
      const q = (s) => root.querySelector(`[data-ql="${s}"]`);
      return {
        label: q("label").textContent,
        timer: q("timer").textContent,
        toggleHidden: q("toggle").hidden,
        controlsHidden: q("controls").hidden,
        text: (() => {
          const copy = root.cloneNode(true);
          copy.querySelector('[data-ql="live"]').remove(); // the announcement differs, by design
          return copy.textContent.replace(/\s+/g, ""); // whitespace-only text nodes differ
        })(),
      };
    });
  // Reduced motion: final state, no autoplay, Step forward advances.
  {
    const ctx = await context({ ...mobile, reducedMotion: "reduce" });
    const page = await ctx.newPage();
    await page.goto(url, { waitUntil: "load" });
    if (isCase) await page.locator("[data-ql-replay]").scrollIntoViewIfNeeded();
    const first = await read(page);
    await page.waitForTimeout(STILL_MS);
    const later = await read(page);
    await page.locator('[data-ql="step"]').click();
    const stepped = await read(page);
    const live = await page.evaluate(() => new Promise((r) => requestAnimationFrame(() => r(document.querySelector('[data-ql="live"]').textContent))));
    for (let i = 0; i < 28; i += 1) await page.locator('[data-ql="step"]').click();
    const end = await read(page);
    out.reduced = {
      startsFinal: first.label === later.label && first.timer === later.timer,
      label: first.label,
      playHidden: first.toggleHidden,
      stepTo: stepped.label + " / " + stepped.timer,
      announced: live,
      stepsBackToFinal: end.text === first.text,
    };
    await ctx.close();
  }
  // Normal motion: plays by itself; only the replay changes.
  {
    const ctx = await context({ ...mobile, reducedMotion: "no-preference" });
    const page = await ctx.newPage();
    await page.goto(url, { waitUntil: "load" });
    if (isCase) await page.locator("[data-ql-replay]").scrollIntoViewIfNeeded();
    await page.waitForTimeout(START_MS);
    const a = await read(page);
    await page.waitForTimeout(PLAY_MS);
    const b = await read(page);
    out.autoplay = { from: `${a.label} / ${a.timer}`, after5s: `${b.label} / ${b.timer}`, toggle: (await page.locator('[data-ql="toggle"]').textContent()).trim() };
    await ctx.close();
  }
  // No script: the final state and the full log are in the HTML; controls stay hidden.
  {
    const ctx = await context({ ...mobile, javaScriptEnabled: false });
    const page = await ctx.newPage();
    await page.goto(url, { waitUntil: "load" });
    const nojs = await page.evaluate(() => {
      const root = document.querySelector("[data-ql-replay]");
      return {
        label: root.querySelector('[data-ql="label"]').textContent,
        timer: root.querySelector('[data-ql="timer"]').textContent,
        controlsHidden: root.querySelector('[data-ql="controls"]').hidden,
        logEntries: root.querySelectorAll(".log-entry").length,
        keyEntries: root.querySelectorAll(".log-entry-key").length,
        rows: root.querySelectorAll("[data-ql-row]").length,
      };
    });
    out.nojs = nojs;
    await ctx.close();
  }
  return out;
}

async function fold(url, options = mobile) {
  const ctx = await context({ ...options, reducedMotion: "reduce" });
  const page = await ctx.newPage();
  await page.goto(url, { waitUntil: "load" });
  await page.evaluate(() => document.fonts.ready);
  const r = await page.evaluate(() => {
    const bottom = (sel) => {
      const el = document.querySelector(sel);
      return el ? Math.round(el.getBoundingClientRect().bottom + scrollY) : null;
    };
    return {
      name: bottom(".hero-name"),
      headline: bottom(".hero-headline"),
      availability: bottom(".hero .avail"),
      emailMe: bottom(".hero-actions .btn-primary"),
      stateLabel: bottom(".ql-panel .state-label"),
      question: bottom('.ql-host [data-ql="question"]'),
      timer: bottom('.ql-host [data-ql="timer"]'),
      // The host's and the player's screens and the log: whole in the first screen at 1440?
      host: bottom(".ql-host"),
      player: bottom(".ql-player"),
      log: bottom(".ql-log .ql-log-scroll"),
      panelTop: Math.round(document.querySelector(".ql-panel").getBoundingClientRect().top + scrollY),
      columns: (() => {
        const lefts = [".ql-host", ".ql-player", ".ql-log"].map((s) => Math.round(document.querySelector(s).getBoundingClientRect().left));
        return new Set(lefts).size;
      })(),
    };
  });
  await ctx.close();
  return r;
}

// First-screen and full-page captures; full pages are split under 500 KB per file.
async function screenshots(url, slug, page) {
  const made = [];
  for (const [vp, opts] of [["390", mobile], ["1440", desktop]]) {
    for (const scheme of ["light", "dark"]) {
      const ctx = await context({ ...opts, colorScheme: scheme, reducedMotion: "reduce" });
      const p = await ctx.newPage();
      await p.goto(url, { waitUntil: "load" });
      await p.evaluate(() => document.fonts.ready);
      const stem = `${slug}-${page}-${vp}-${scheme}`;
      await p.screenshot({ path: join(shots, `${stem}-first.png`) });
      made.push(`${stem}-first.png`);
      const height = await p.evaluate(() => document.documentElement.scrollHeight);
      const full = join(shots, `${stem}-full.png`);
      await p.screenshot({ path: full, fullPage: true });
      if (statSync(full).size > 480_000) {
        const parts = Math.ceil(statSync(full).size / 400_000);
        const step = Math.ceil(height / parts);
        for (let i = 0; i < parts; i += 1) {
          const y = i * step;
          const name = `${stem}-full-${i + 1}of${parts}.png`;
          await p.screenshot({ path: join(shots, name), fullPage: true, clip: { x: 0, y, width: opts.viewport.width, height: Math.min(step, height - y) } });
          made.push(name);
        }
        rmSync(full); // replaced by the parts
      } else made.push(`${stem}-full.png`);
      await ctx.close();
    }
  }
  // Without JavaScript: 390 px, light, whole page.
  const ctx = await context({ ...mobile, javaScriptEnabled: false, colorScheme: "light" });
  const p = await ctx.newPage();
  await p.goto(url, { waitUntil: "load" });
  await p.waitForTimeout(PAINT_MS);
  const name = `${slug}-${page}-390-light-nojs-full.png`;
  await p.screenshot({ path: join(shots, name), fullPage: true });
  made.push(name);
  await ctx.close();
  return made;
}

async function main() {
  const results = {};
  const only = process.env.ONLY?.split(",");
  for (const slug of DIRS) {
    for (const [page, file] of Object.entries(PAGES)) {
      const key = `${slug}/${page}`;
      if (only && !only.some((o) => key.includes(o))) continue;
      const url = `${base}/${slug}/${file}`;
      console.error(`measuring ${key}`);
      const r = (results[key] = {});
      r.weight = await weight(url);
      const runs = [];
      for (let i = 0; i < RUNS; i += 1) runs.push(await vitals(url));
      r.lcp = { median: Math.round(median(runs.map((x) => x.lcp))), runs: runs.map((x) => Math.round(x.lcp)), node: runs[0].node };
      r.cls = { max: Math.max(...runs.map((x) => x.cls)), runs: runs.map((x) => Number(x.cls.toFixed(4))) };
      r.contrast = {};
      for (const scheme of ["light", "dark"]) {
        for (const [vp, viewport] of [["390", mobile.viewport], ["1440", desktop.viewport]]) {
          r.contrast[`${scheme}-${vp}`] = await contrast(url, scheme, viewport);
        }
      }
      r.keyboard = await keyboard(url);
      Object.assign(r, await behaviour(url, page === "case"));
      if (page === "home") {
        r.fold = await fold(url);
        r.fold1440 = await fold(url, desktop);
      }
      if (!process.env.NO_SHOTS) r.screenshots = await screenshots(url, slug, page);
    }
  }
  await browser.close();
  // A full run owns screenshots/: remove any PNG it did not produce (stale names).
  if (!only && !process.env.NO_SHOTS) {
    const produced = new Set(Object.values(results).flatMap((r) => r.screenshots ?? []));
    for (const file of readdirSync(shots)) {
      if (file.endsWith(".png") && !produced.has(file)) {
        rmSync(join(shots, file));
        console.error(`removed stale ${file}`);
      }
    }
  }
  const outFile = process.argv[2] ?? join(here, "measure-results.json");
  writeFileSync(outFile, JSON.stringify(results, null, 2));
  console.error(`wrote ${outFile}`);
}

await main();
