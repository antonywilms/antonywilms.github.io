// WCAG 2.2 contrast of every pair the prototypes use, in both themes. Plain Node, no
// dependency. Reads the colour tokens from assets/css/input.css (light: the @theme block;
// dark: the prefers-color-scheme block) and the pairs from contrast-pairs.json.
//
//   node docs/prototypes/visual-identity/measure-contrast.mjs
//
// Exits 1 if any pair is under AA: 4.5:1 for text, 3:1 for UI and graphics.
// Method (as docs/design-system.md, section 11): OKLCH -> OKLab -> linear sRGB -> 8-bit sRGB
// (what the browser paints) -> relative luminance -> ratio.
import { readFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const css = readFileSync(join(here, "../../../assets/css/input.css"), "utf8");
const pairs = JSON.parse(readFileSync(join(here, "contrast-pairs.json"), "utf8"));
const MIN = { text: 4.5, ui: 3 };

const block = (start) => {
  const at = css.indexOf(start);
  if (at < 0) throw new Error(`input.css: "${start}" not found`);
  let depth = 0;
  for (let i = css.indexOf("{", at); i < css.length; i += 1) {
    if (css[i] === "{") depth += 1;
    if (css[i] === "}" && --depth === 0) return css.slice(at, i);
  }
  throw new Error(`input.css: "${start}" is not closed`);
};

const tokens = (text) =>
  Object.fromEntries([...text.matchAll(/--color-([a-z-]+):\s*([^;]+);/g)].map((m) => [m[1], m[2].trim()]));

const light = tokens(block("@theme static"));
const dark = { ...light, ...tokens(block("@media (prefers-color-scheme: dark)")) };

const resolve = (theme, name, seen = new Set()) => {
  const value = theme[name];
  if (!value) throw new Error(`unknown token "${name}"`);
  const alias = value.match(/^var\(--color-([a-z-]+)\)$/);
  if (alias) {
    if (seen.has(name)) throw new Error(`alias loop at ${name}`);
    return resolve(theme, alias[1], seen.add(name));
  }
  const m = value.match(/^oklch\(\s*([\d.]+)\s+([\d.]+)\s+([\d.]+)\s*\)$/);
  if (!m) throw new Error(`"${name}" is not an opaque oklch() value: ${value}`);
  return srgb8(Number(m[1]), Number(m[2]), Number(m[3]));
};

function srgb8(L, C, H) {
  const a = C * Math.cos((H * Math.PI) / 180);
  const b = C * Math.sin((H * Math.PI) / 180);
  const l = (L + 0.3963377774 * a + 0.2158037573 * b) ** 3;
  const m = (L - 0.1055613458 * a - 0.0638541728 * b) ** 3;
  const s = (L - 0.0894841775 * a - 1.291485548 * b) ** 3;
  const linear = [
    4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s,
    -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s,
    -0.0041960863 * l - 0.7034186147 * m + 1.707614701 * s,
  ];
  return linear.map((v) => {
    const c = Math.min(1, Math.max(0, v));
    const g = c <= 0.0031308 ? 12.92 * c : 1.055 * c ** (1 / 2.4) - 0.055;
    return Math.round(g * 255);
  });
}

const luminance = (rgb) => {
  const [r, g, b] = rgb.map((v) => {
    const s = v / 255;
    return s <= 0.04045 ? s / 12.92 : ((s + 0.055) / 1.055) ** 2.4;
  });
  return 0.2126 * r + 0.7152 * g + 0.0722 * b;
};

const ratio = (fg, bg) => {
  const [hi, lo] = [luminance(fg), luminance(bg)].sort((x, y) => y - x);
  return (hi + 0.05) / (lo + 0.05);
};

const hex = (rgb) => "#" + rgb.map((v) => v.toString(16).padStart(2, "0")).join("");

const groups = {};
for (const [slug, own] of Object.entries(pairs.directions)) {
  groups[slug] = [...pairs.shared, ...pairs.case, ...own];
}
groups["prototype toolbar (not a page)"] = pairs.prototype_only;

let failures = 0;
for (const [group, list] of Object.entries(groups)) {
  const seen = new Set();
  const unique = list.filter((p) => !seen.has(p.slice(0, 3).join("/")) && seen.add(p.slice(0, 3).join("/")));
  console.log(`\n${group}`);
  console.log("pair".padEnd(28) + "kind  light   dark    needs  where");
  let lowest = { light: Infinity, dark: Infinity };
  for (const [fg, bg, kind, where] of unique) {
    const values = { light: ratio(resolve(light, fg), resolve(light, bg)), dark: ratio(resolve(dark, fg), resolve(dark, bg)) };
    const ok = values.light >= MIN[kind] && values.dark >= MIN[kind];
    if (!ok) failures += 1;
    for (const t of ["light", "dark"]) lowest[t] = Math.min(lowest[t], values[t]);
    console.log(
      `${`${fg}/${bg}`.padEnd(28)}${kind.padEnd(6)}${values.light.toFixed(2).padEnd(8)}${values.dark.toFixed(2).padEnd(8)}${String(MIN[kind]).padEnd(7)}${where}${ok ? "" : "  << FAIL"}`,
    );
  }
  console.log(`lowest: light ${lowest.light.toFixed(2)}, dark ${lowest.dark.toFixed(2)}`);
}
console.log(`\nsRGB check: ink ${hex(resolve(light, "ink"))} / ${hex(resolve(dark, "ink"))}, accent ${hex(resolve(light, "accent"))} / ${hex(resolve(dark, "accent"))}`);
console.log(failures ? `\n${failures} pair(s) under AA` : "\nEvery pair meets AA in both themes.");
process.exit(failures ? 1 : 0);
