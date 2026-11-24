// Renders the raster brand files from their sources: the 1200 x 630 social card and the PNG
// and ICO favicon fallbacks. Everything is read at generation time, nothing is typed here:
//   - the card's only text, `profile.name` and `profile.headline`, from content/facts.yaml
//     through the site's own loader (apps.core.facts, run with `uv run python`); the profile
//     must be approved;
//   - colours, type sizes, tracking, weights and rules from the @theme block of
//     assets/css/input.css (direction C has one theme, ADR-0010);
//   - the fonts from static/fonts/ and the monogram from static/favicon.svg and
//     static/img/monogram.svg.
// It refuses to write if the hex colours inside the two SVGs no longer mirror the tokens, if
// the card's text pair is under 4.5:1, if a font did not load or if the card's text overflows.
//
// playwright-core is not a project dependency (as for the prototypes' measure.mjs): install it
// in any folder outside the repository and point PW_DIR at that folder. System Chrome renders.
//   PW_DIR=/path/with/node_modules node docs/design-system/raster-assets.mjs
//   PW_DIR=/path/with/node_modules node docs/design-system/raster-assets.mjs --check
// --check renders in memory and exits 1 if a committed file differs. Text rasterisation depends
// on the Chrome version and the operating system, so --check is meaningful on the machine and
// Chrome that produced the files; it is not part of scripts/check.py or CI.
//
// Output PNGs carry only IHDR, PLTE/tRNS (when indexed), IDAT and IEND: no text, time, colour
// profile or other ancillary chunk. Pixels are re-encoded losslessly (indexed when the image has
// at most 256 colours), so the same pixels always give the same bytes.
import { spawnSync } from "node:child_process";
import { createHash } from "node:crypto";
import { createRequire } from "node:module";
import { readFileSync, writeFileSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import { crc32, deflateSync, inflateSync, constants } from "node:zlib";

const { chromium } = createRequire(resolve(process.env.PW_DIR ?? process.cwd(), "noop.js"))(
  "playwright-core",
);
const here = dirname(fileURLToPath(import.meta.url));
const repo = resolve(here, "../..");
const at = (...parts) => join(repo, ...parts);
const CHECK = process.argv.includes("--check");

// ------------------------------------------------------------------ sources

function profile() {
  const code = [
    "import json",
    "from pathlib import Path",
    "from apps.core.facts import load_factbook",
    "p = load_factbook(Path('content/facts.yaml')).profile",
    "print(json.dumps({'name': p.name, 'headline': p.headline, 'status': p.status}))",
  ].join("\n");
  const run = spawnSync("uv", ["run", "--quiet", "python", "-c", code], {
    cwd: repo,
    encoding: "utf8",
  });
  if (run.status !== 0) throw new Error(`facts loader failed:\n${run.stderr}`);
  const data = JSON.parse(run.stdout);
  if (data.status !== "approved") throw new Error(`profile is ${data.status}, not approved`);
  return data;
}

const css = readFileSync(at("assets/css/input.css"), "utf8");

function block(start) {
  const from = css.indexOf(start);
  if (from < 0) throw new Error(`input.css: "${start}" not found`);
  let depth = 0;
  for (let i = css.indexOf("{", from); i < css.length; i += 1) {
    if (css[i] === "{") depth += 1;
    if (css[i] === "}" && --depth === 0) return css.slice(css.indexOf("{", from) + 1, i);
  }
  throw new Error(`input.css: "${start}" is not closed`);
}

// Custom properties of a block, comments removed; wildcard resets (`--color-*: initial`) skipped.
function declarations(text) {
  const clean = text.replace(/\/\*[\s\S]*?\*\//g, "");
  return Object.fromEntries(
    [...clean.matchAll(/(--[a-z0-9-]+)\s*:\s*([^;]+);/g)].map((m) => [m[1], m[2].trim()]),
  );
}

const theme = declarations(block("@theme static"));

// Tailwind's spacing unit. input.css keeps Tailwind's default 4 px rhythm and so does not
// declare it (docs/design-system.md, section 5); the card uses it for its padding and gaps.
const SPACING = "0.25rem";

// ------------------------------------------------------------------ colour (WCAG 2.2)
// Same method as apps/core/tests/test_tokens.py: the hex token, as the browser paints it, ->
// luminance -> ratio. Direction C's tokens are hex (ADR-0010); a translucent one is refused here.

function rgb(tokens, name, seen = new Set()) {
  const value = tokens[`--color-${name}`];
  if (!value) throw new Error(`unknown colour token "${name}"`);
  const alias = value.match(/^var\(--color-([a-z-]+)\)$/);
  if (alias) {
    if (seen.has(name)) throw new Error(`alias loop at ${name}`);
    return rgb(tokens, alias[1], seen.add(name));
  }
  const m = value.match(/^#([0-9a-f]{6})$/i);
  if (!m) throw new Error(`"${name}" is not an opaque hex value: ${value}`);
  return [0, 2, 4].map((i) => parseInt(m[1].slice(i, i + 2), 16));
}

const hex = (c) => "#" + c.map((v) => v.toString(16).padStart(2, "0")).join("");
const luminance = (c) => {
  const [r, g, b] = c.map((v) => {
    const s = v / 255;
    return s <= 0.04045 ? s / 12.92 : ((s + 0.055) / 1.055) ** 2.4;
  });
  return 0.2126 * r + 0.7152 * g + 0.0722 * b;
};
const ratio = (fg, bg) => {
  const [hi, lo] = [luminance(fg), luminance(bg)].sort((x, y) => y - x);
  return (hi + 0.05) / (lo + 0.05);
};

// SVG files cannot read CSS custom properties, so their hex values mirror the tokens
// (docs/design-system.md, section 8). Refuse to rasterise a mark that has drifted.
const MIRRORS = {
  "static/favicon.svg": { tile: "navy", mark: "amber" },
  "static/img/monogram.svg": { mark: "amber" },
};

function checkMirrors() {
  for (const [file, classes] of Object.entries(MIRRORS)) {
    const svg = readFileSync(at(file), "utf8");
    if (svg.includes("prefers-color-scheme")) throw new Error(`${file}: a second theme (ADR-0010 has one)`);
    for (const [cls, token] of Object.entries(classes)) {
      const m = svg.match(new RegExp(`\\.${cls}\\s*\\{\\s*(?:fill|stroke):\\s*(#[0-9a-f]{6})`, "i"));
      if (!m) throw new Error(`${file}: .${cls} not found`);
      const want = hex(rgb(theme, token));
      if (m[1].toLowerCase() !== want) throw new Error(`${file}: .${cls} is ${m[1]}, token ${token} is ${want}`);
    }
  }
}

// ------------------------------------------------------------------ PNG and ICO

function pngChunks(buf) {
  const sig = "89504e470d0a1a0a";
  if (buf.subarray(0, 8).toString("hex") !== sig) throw new Error("not a PNG");
  const chunks = [];
  for (let i = 8; i < buf.length; ) {
    const len = buf.readUInt32BE(i);
    chunks.push({ type: buf.toString("latin1", i + 4, i + 8), data: buf.subarray(i + 8, i + 8 + len) });
    i += 12 + len;
  }
  return chunks;
}

// Decode the 8-bit, non-interlaced RGB or RGBA PNG Chrome writes into RGBA pixels.
function decode(buf) {
  const chunks = pngChunks(buf);
  const ihdr = chunks[0].data;
  const width = ihdr.readUInt32BE(0);
  const height = ihdr.readUInt32BE(4);
  const [depth, type, , , interlace] = ihdr.subarray(8, 13);
  if (depth !== 8 || interlace !== 0 || (type !== 2 && type !== 6)) {
    throw new Error(`unexpected PNG format (depth ${depth}, type ${type}, interlace ${interlace})`);
  }
  const bpp = type === 6 ? 4 : 3;
  const raw = inflateSync(Buffer.concat(chunks.filter((c) => c.type === "IDAT").map((c) => c.data)));
  const stride = width * bpp;
  const out = Buffer.alloc(width * height * 4);
  let prev = Buffer.alloc(stride);
  for (let y = 0; y < height; y += 1) {
    const filter = raw[y * (stride + 1)];
    const line = Buffer.from(raw.subarray(y * (stride + 1) + 1, (y + 1) * (stride + 1)));
    for (let x = 0; x < stride; x += 1) {
      const a = x >= bpp ? line[x - bpp] : 0;
      const b = prev[x];
      const c = x >= bpp ? prev[x - bpp] : 0;
      const add = [0, a, b, (a + b) >> 1, paeth(a, b, c)][filter];
      if (add === undefined) throw new Error(`bad PNG filter ${filter}`);
      line[x] = (line[x] + add) & 0xff;
    }
    for (let x = 0; x < width; x += 1) {
      line.copy(out, (y * width + x) * 4, x * bpp, x * bpp + bpp);
      if (bpp === 3) out[(y * width + x) * 4 + 3] = 255;
    }
    prev = line;
  }
  return { width, height, pixels: out };
}

function paeth(a, b, c) {
  const p = a + b - c;
  const pa = Math.abs(p - a);
  const pb = Math.abs(p - b);
  const pc = Math.abs(p - c);
  return pa <= pb && pa <= pc ? a : pb <= pc ? b : c;
}

function chunk(type, data) {
  const head = Buffer.from(type, "latin1");
  const len = Buffer.alloc(4);
  len.writeUInt32BE(data.length);
  const crc = Buffer.alloc(4);
  crc.writeUInt32BE(crc32(Buffer.concat([head, data])));
  return Buffer.concat([len, head, data, crc]);
}

// Lossless re-encode: indexed if 256 colours or fewer (unless RGBA is forced), else RGB or RGBA
// with the per-row filter that minimises the sum of absolute differences.
function encode({ width, height, pixels }, { forceRGBA = false } = {}) {
  const count = new Map();
  for (let i = 0; i < pixels.length; i += 4) {
    const key = pixels.readUInt32BE(i);
    count.set(key, (count.get(key) ?? 0) + 1);
  }
  const opaque = [...count.keys()].every((k) => (k & 0xff) === 255);
  const ihdr = Buffer.alloc(13);
  ihdr.writeUInt32BE(width, 0);
  ihdr.writeUInt32BE(height, 4);
  ihdr[8] = 8;
  const parts = [];
  let rows;
  if (!forceRGBA && count.size <= 256) {
    // Translucent entries first (tRNS stays short), then by frequency, then by value.
    const palette = [...count.entries()]
      .sort((x, y) => ((x[0] & 0xff) === 255) - ((y[0] & 0xff) === 255) || y[1] - x[1] || x[0] - y[0])
      .map(([k]) => k);
    const index = new Map(palette.map((k, i) => [k, i]));
    ihdr[9] = 3;
    const rgbOf = (k) => [k >>> 24, (k >>> 16) & 0xff, (k >>> 8) & 0xff];
    parts.push(chunk("PLTE", Buffer.from(palette.flatMap(rgbOf))));
    const alphas = palette.filter((k) => (k & 0xff) !== 255).map((k) => k & 0xff);
    if (alphas.length) parts.push(chunk("tRNS", Buffer.from(alphas)));
    rows = [];
    for (let y = 0; y < height; y += 1) {
      const row = Buffer.alloc(width + 1);
      for (let x = 0; x < width; x += 1) row[x + 1] = index.get(pixels.readUInt32BE((y * width + x) * 4));
      rows.push(row);
    }
  } else {
    const bpp = opaque && !forceRGBA ? 3 : 4;
    ihdr[9] = bpp === 4 ? 6 : 2;
    const stride = width * bpp;
    let prev = Buffer.alloc(stride);
    rows = [];
    for (let y = 0; y < height; y += 1) {
      const line = Buffer.alloc(stride);
      for (let x = 0; x < width; x += 1) {
        const from = (y * width + x) * 4;
        pixels.copy(line, x * bpp, from, from + bpp);
      }
      let best = null;
      for (let f = 0; f < 5; f += 1) {
        const row = Buffer.alloc(stride + 1);
        row[0] = f;
        let score = 0;
        for (let x = 0; x < stride; x += 1) {
          const a = x >= bpp ? line[x - bpp] : 0;
          const b = prev[x];
          const c = x >= bpp ? prev[x - bpp] : 0;
          const v = (line[x] - [0, a, b, (a + b) >> 1, paeth(a, b, c)][f]) & 0xff;
          row[x + 1] = v;
          score += v < 128 ? v : 256 - v;
        }
        if (!best || score < best.score) best = { row, score };
      }
      rows.push(best.row);
      prev = line;
    }
  }
  const idat = deflateSync(Buffer.concat(rows), {
    level: 9,
    memLevel: 9,
    strategy: constants.Z_DEFAULT_STRATEGY,
  });
  return Buffer.concat([
    Buffer.from("89504e470d0a1a0a", "hex"),
    chunk("IHDR", ihdr),
    ...parts,
    chunk("IDAT", idat),
    chunk("IEND", Buffer.alloc(0)),
  ]);
}

// ICO with PNG entries (read by every current browser and by Windows since Vista).
function ico(images) {
  const head = Buffer.alloc(6 + 16 * images.length);
  head.writeUInt16LE(1, 2);
  head.writeUInt16LE(images.length, 4);
  let offset = head.length;
  images.forEach(({ size, png }, i) => {
    const e = 6 + 16 * i;
    head[e] = size % 256;
    head[e + 1] = size % 256;
    head.writeUInt16LE(1, e + 4);
    head.writeUInt16LE(32, e + 6);
    head.writeUInt32LE(png.length, e + 8);
    head.writeUInt32LE(offset, e + 12);
    offset += png.length;
  });
  return Buffer.concat([head, ...images.map((i) => i.png)]);
}

// ------------------------------------------------------------------ rendering

const dataUrl = (file, type) => `data:${type};base64,${readFileSync(at(file)).toString("base64")}`;
const rootTokens = () =>
  `:root{--spacing:${SPACING};${Object.entries(theme)
    .filter(([k]) => !k.includes("*"))
    .map(([k, v]) => `${k}:${v}`)
    .join(";")}}`;
// Only the roman: the card sets no italic and no mono text.
const ROMAN = dataUrl("static/fonts/aw-sans-roman.woff2", "font/woff2");
const FONTS = `@font-face{font-family:"AW Sans";src:url(${ROMAN}) format("woff2");
  font-weight:400 700;font-style:normal}`;

function cardHtml() {
  return `<!doctype html><html lang="en"><head><meta charset="utf-8"><style>
${FONTS}
${rootTokens()}
html,body{margin:0}
body{width:600px;height:315px;overflow:hidden;background-color:var(--color-navy);color:var(--color-on-navy);
  font-family:"AW Sans";font-synthesis:none;font-kerning:normal}
.card{box-sizing:border-box;width:100%;height:100%;display:flex;flex-direction:column;justify-content:space-between;
  padding:calc(var(--spacing)*10) calc(var(--spacing)*12)}
.mark{display:block;align-self:flex-start;height:calc(var(--spacing)*6);width:auto}
.nowrap{white-space:nowrap}
.text{border-top:var(--rule) solid var(--color-on-navy-line);padding-top:calc(var(--spacing)*5)}
h1{margin:0;font-size:var(--text-4xl);line-height:var(--text-4xl--line-height);font-weight:var(--font-weight-bold);
  letter-spacing:var(--tracking-hero)}
p{margin:calc(var(--spacing)*2) 0 0;font-size:var(--text-lg);line-height:var(--text-lg--line-height);
  font-weight:var(--font-weight-normal);color:var(--color-on-navy-muted);text-wrap:balance}
</style></head><body><div class="card">
<img class="mark" alt="" src="${dataUrl("static/img/monogram.svg", "image/svg+xml")}">
<div class="text"><h1></h1><p></p></div>
</div></body></html>`;
}

function iconHtml(size, { scale = 1, ground = null } = {}) {
  const inner = Math.round(size * scale);
  return `<!doctype html><html><head><style>
${rootTokens()}
html,body{margin:0}
body{width:${size}px;height:${size}px;display:grid;place-items:center;overflow:hidden;
  background:${ground ? `var(--color-${ground})` : "transparent"}}
img{display:block;width:${inner}px;height:${inner}px}
</style></head><body><img alt="" src="${dataUrl("static/favicon.svg", "image/svg+xml")}"></body></html>`;
}

async function shoot(browser, html, { width, height, scale = 1, transparent = false, fill }) {
  const ctx = await browser.newContext({
    viewport: { width, height },
    deviceScaleFactor: scale,
    colorScheme: "light",
    reducedMotion: "reduce",
  });
  const page = await ctx.newPage();
  await page.setContent(html, { waitUntil: "load" });
  if (fill) await page.evaluate(...fill);
  const report = await page.evaluate(async () => {
    await document.fonts.ready;
    const faces = [...document.fonts].map((f) => `${f.family} ${f.weight} ${f.status}`);
    const imgs = [...document.images].every((i) => i.complete && i.naturalWidth > 0);
    const box = document.querySelector(".card");
    const overflow = box ? box.scrollHeight > box.clientHeight || box.scrollWidth > box.clientWidth : false;
    const p = document.querySelector("p");
    const lineHeight = p ? parseFloat(getComputedStyle(p).lineHeight) : 1;
    const lines = p ? Math.round(p.getBoundingClientRect().height / lineHeight) : 0;
    return { faces, imgs, overflow, lines };
  });
  if (!report.imgs) throw new Error("an image did not load");
  if (report.faces.some((f) => !f.endsWith("loaded"))) throw new Error(`font not loaded: ${report.faces}`);
  if (report.overflow) throw new Error("the card's text overflows the card");
  const png = await page.screenshot({
    clip: { x: 0, y: 0, width, height },
    omitBackground: transparent,
    animations: "disabled",
  });
  await ctx.close();
  return { png, report };
}

// ------------------------------------------------------------------ run

checkMirrors();
const facts = profile();
const light = (n) => rgb(theme, n);
const pairs = [
  ["on-navy", "navy", "text", 4.5, "the name on the card"],
  ["on-navy-muted", "navy", "text", 4.5, "the headline on the card"],
  ["amber", "navy", "graphic", 3, "monogram strokes on the card and the favicon tile"],
];
const contrast = pairs.map(([fg, bg, kind, min, use]) => {
  const r = ratio(light(fg), light(bg));
  if (r < min) throw new Error(`${fg}/${bg} is ${r.toFixed(2)}:1, under ${min}:1 (${use})`);
  return `${fg}/${bg} ${r.toFixed(2)}:1 (${kind}, needs ${min}:1) - ${use}`;
});

// apple-touch-icon: iOS ignores transparency and applies its own rounded mask, so the icon is
// an opaque navy square with the favicon tile drawn at 80 % (its corners vanish into the navy).
const APPLE_SCALE = 0.8;

const browser = await chromium.launch({ channel: "chrome", headless: true });
const outputs = [];
try {
  // 600 x 315 CSS px at device scale 2: the page's own type scale, doubled, in 1200 x 630.
  const card = await shoot(browser, cardHtml(), {
    width: 600,
    height: 315,
    scale: 2,
    fill: [
      ([name, headline]) => {
        document.querySelector("h1").textContent = name;
        // Hyphenated words never break at the hyphen ("real-time"), as in the prototypes'
        // build.py. Text nodes only: the fact is never parsed as HTML.
        const p = document.querySelector("p");
        headline.split(/(\w+(?:-\w+)+)/).forEach((part, i) => {
          // split() with a capture group puts the matches at odd indices.
          if (i % 2 === 0) p.append(part);
          else {
            const span = document.createElement("span");
            span.className = "nowrap";
            span.textContent = part;
            p.append(span);
          }
        });
      },
      [facts.name, facts.headline],
    ],
  });
  outputs.push(["static/img/social-card.png", encode(decode(card.png)), card.report]);

  const icon = async (size, opts = {}) => {
    const box = { width: size, height: size, transparent: !opts.ground };
    return decode((await shoot(browser, iconHtml(size, opts), box)).png);
  };
  const i16 = await icon(16);
  const i32 = await icon(32);
  const i48 = await icon(48);
  outputs.push(["static/img/favicon-32.png", encode(i32)]);
  const apple = await icon(180, { scale: APPLE_SCALE, ground: "navy" });
  outputs.push(["static/img/apple-touch-icon.png", encode(apple)]);
  outputs.push(["static/img/icon-192.png", encode(await icon(192))]);
  outputs.push(["static/img/icon-512.png", encode(await icon(512))]);
  outputs.push([
    "static/favicon.ico",
    ico([
      { size: 16, png: encode(i16, { forceRGBA: true }) },
      { size: 32, png: encode(i32, { forceRGBA: true }) },
      { size: 48, png: encode(i48, { forceRGBA: true }) },
    ]),
  ]);
} finally {
  await browser.close();
}

console.log(`Card text from content/facts.yaml (profile, ${facts.status}):\n  ${facts.name}\n  ${facts.headline}`);
console.log(`Contrast (tokens):\n  ${contrast.join("\n  ")}`);
let stale = 0;
for (const [file, bytes, report] of outputs) {
  const sha = createHash("sha256").update(bytes).digest("hex");
  const extra = report ? `, headline ${report.lines} lines` : "";
  if (CHECK) {
    let same = false;
    try {
      same = readFileSync(at(file)).equals(bytes);
    } catch {}
    if (!same) stale += 1;
    console.log(`${same ? "same " : "DIFF "} ${file} ${bytes.length} B`);
  } else {
    writeFileSync(at(file), bytes);
    console.log(`wrote ${file} ${bytes.length} B sha256 ${sha.slice(0, 16)}${extra}`);
  }
}
if (stale) process.exit(1);
