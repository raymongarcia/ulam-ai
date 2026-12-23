/**
 * Draws one SVG illustration per dish into public/dishes/<dish id>.svg.
 * Run with `npm run dishes:draw` after adding or changing a drawing.
 * Output is deterministic: each dish seeds its own random numbers.
 */
import { mkdirSync, writeFileSync } from "node:fs";
import { fileURLToPath } from "node:url";

const INK = "#1d1815", CREAM = "#f4ead2", SHADE = "#e6d8b8", RED = "#c23a1e", BLUE = "#2f4a6b", GREEN = "#4d7a35";

// ---------- drawing helpers ----------
let seed = 1;
let symbols = new Map();
const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
const r = (a, b) => a + rnd() * (b - a);
const n1 = (v) => +v.toFixed(1);
const p = (d, f = "none", w = 5, st = INK) => `<path d="${d}" fill="${f}"${w ? ` stroke="${st}" stroke-width="${w}"` : ""}/>`;
const e = (x, y, a, b, f, w = 5, st = INK) => `<ellipse cx="${n1(x)}" cy="${n1(y)}" rx="${a}" ry="${b}" fill="${f}"${w ? ` stroke="${st}" stroke-width="${w}"` : ""}/>`;
const c = (x, y, R, f, w = 5, st = INK) => e(x, y, R, R, f, w, st);
/** Places a shape; repeated shapes are stored once and reused. */
const g = (x, y, rot, s, body) => {
  if (!symbols.has(body)) symbols.set(body, `s${symbols.size}`);
  return `<use href="#${symbols.get(body)}" transform="translate(${n1(x)} ${n1(y)}) rotate(${n1(rot)}) scale(${n1(s * 100) / 100})"/>`;
};
const rad = (deg) => (deg * Math.PI) / 180;
/** Spreads n items over a disc, outermost first so the centre sits on top. */
const fill = (items, n, { R = 112, s = 1, x = 200, y = 200, sy = 1, rot = 360 } = {}) => {
  let out = "";
  const mixed = Array.from({ length: n }, (_, i) => items[i % items.length]);
  for (let i = n - 1; i > 0; i--) {
    const j = Math.floor(rnd() * (i + 1));
    [mixed[i], mixed[j]] = [mixed[j], mixed[i]];
  }
  for (let i = n - 1; i >= 0; i--) {
    const d = R * Math.sqrt((i + 0.5) / n), a = i * 2.4 + 0.6;
    out += g(x + d * Math.cos(a) + r(-5, 5), y + d * Math.sin(a) * sy + r(-5, 5), r(-rot / 2, rot / 2), s * r(0.92, 1.08), mixed[i]);
  }
  return out;
};
/** Places items evenly on a ring with their bottom edge facing outward. */
const ring = (item, n, R, { s = 1, from = 0 } = {}) =>
  Array.from({ length: n }, (_, i) => {
    const a = from + (i * 360) / n;
    return g(200 + R * Math.cos(rad(a)), 200 + R * Math.sin(rad(a)), a - 90, s, item);
  }).join("");

// ---------- tableware ----------
const plate = (band = RED) => c(200, 200, 186, CREAM, 6) + c(200, 200, 170, "none", 4, band) + c(200, 200, 150, SHADE, 4);
const bowl = (broth, rim = BLUE, light) => c(200, 200, 186, rim, 6) + c(200, 200, 168, CREAM, 4) + c(200, 200, 153, broth, 4) + (light ? c(200, 206, 118, light, 0) : "");
const platter = (band = RED) => e(200, 200, 192, 138, CREAM, 6) + e(200, 200, 177, 123, "none", 4, band) + e(200, 200, 158, 104, SHADE, 4);
const pool = (f) => p("M66 196C62 112 134 60 214 66C292 72 342 134 334 208C324 288 256 338 180 328C108 318 70 266 66 196Z", f, 4);
const dip = (sauce, x, y, s = 1) => g(x, y, 0, s, c(0, 0, 40, CREAM, 5) + c(0, 0, 29, sauce, 4) + p("M-16-8C-12-16-4-19 4-19", "none", 4, "#ffffff88"));
const bananaLeaf = () => p("M16 214C40 96 180 26 384 70C398 210 280 372 60 350C34 316 14 268 16 214Z", "#5d8f3e", 6) + p("M40 330C140 270 260 170 372 82", "none", 5, "#a9c873")
  + [[96, 292, 60, 210], [150, 256, 104, 140], [210, 210, 176, 84], [270, 162, 252, 66], [140, 264, 206, 334], [200, 220, 290, 290], [262, 170, 354, 196]].map(([a, b, x, y]) => p(`M${a} ${b}L${x} ${y}`, "none", 3, "#416b2b")).join("");

// ---------- vegetables ----------
const leaf = (f = GREEN) => p("M0-30C20-16 20 14 0 32C-20 14-20-16 0-30Z", f, 4) + p("M0-18V44", "none", 3);
const pechay = p("M-9 44C-8 20-10 8-12-2L12-2C10 8 8 20 9 44C4 50-4 50-9 44Z", "#eef0cf", 4) + p("M0 12C-34 16-44-14-26-30C-22-50 22-50 26-30C44-14 34 16 0 12Z", GREEN, 4) + p("M0 10V-32M0-6L-18-18M0-6L18-18", "none", 4, "#dfe8b8");
const malunggay = p("M0 40V-34", "none", 3) + [[0, -38], [-13, -24], [13, -24], [-15, -4], [15, -4], [-13, 16], [13, 16]].map(([x, y]) => e(x, y, 9, 10, "#5f9438", 3)).join("");
const cabbage = p("M-30 10C-34-14-10-26 6-18C24-24 40-4 30 12C14 24-16 24-30 10Z", "#b9d07a", 4) + p("M-20 8C-4 0 12-2 24 4M0 2L2-12", "none", 3, "#f1f3cf");
const sitaw = p("M-60 0C-30-16 20-16 60 4", "none", 16) + p("M-60 0C-30-16 20-16 60 4", "none", 8, "#6f9d3c");
const sitawCut = p("M-26 0C-10-6 10-6 26 2", "none", 17) + p("M-26 0C-10-6 10-6 26 2", "none", 9, "#6f9d3c");
const tomato = p("M-32 2C-30-24 30-24 32 2C22 22-22 22-32 2Z", "#d23c22", 4) + p("M-20 2C-16-10-6-10-4 2C-8 9-16 9-20 2ZM4 2C6-10 16-10 20 2C16 9 8 9 4 2Z", "#f3a05c", 2.5);
const onion = c(0, 0, 21, "none", 13) + c(0, 0, 21, "none", 6, "#f3e3ec");
const eggplant = e(0, 0, 32, 21, "#5b3266", 4) + e(0, 0, 23, 13, "#ece2b9", 2.5) + p("M-10-3L-6-1M4-5L8-3M-2 5L3 6M11 3L14 2", "none", 3, "#b39a5c");
const squash = p("M-30-12C-14-28 18-28 32-10L22 20C8 10-10 10-22 20Z", "#f08a24", 4) + p("M-30-12C-14-28 18-28 32-10", "none", 7, "#4c6b2d") + p("M-12 2C-4-2 4-2 12 2", "none", 4, "#fbbd66");
const sayote = p("M-32 12C-26-20 22-28 34-2C24 6 0 18-32 12Z", "#cfe0a0", 4) + p("M-18 5C-8-8 10-12 20-6", "none", 4, "#f0f5d6");
const potato = p("M-26-12L4-26L28-8L22 18L-8 26L-28 10Z", "#f0cd74", 4) + p("M-26-12L-2-2L28-8M-2-2L-8 26", "none", 3, "#bb8c35");
const carrot = p("M-26-7L26-9L28 7L-24 9Z", "#e8722a", 4);
const carrotCoin = c(0, 0, 18, "#e8722a", 4) + c(0, 0, 8, "#f6a35a", 0);
const pepper = (f) => p("M-30 12C-22-20 22-20 30 12L19 14C12-4-12-4-19 14Z", f, 4);
const redPepper = pepper("#c92f22"), greenPepper = pepper("#5a9236");
const chili = p("M-34 4C-14-14 16-14 38 2C16 12-14 16-34 4Z", "#7fae3e", 4) + p("M-34 4L-48-2", "none", 5) + p("M-14-2C0-7 10-6 18-4", "none", 3, "#d3e59a");
const labuyo = p("M-18 3C-8-8 10-8 22 0C10 7-8 10-18 3Z", "#d0281c", 3) + p("M-18 3L-26 0", "none", 4, "#3d6a2a");
const garlic = p("M-10 6C-12-6 0-14 10-8C14 0 6 10-10 6Z", "#f3dfa6", 3);
const toastedGarlic = p("M-10 6C-12-6 0-14 10-8C14 0 6 10-10 6Z", "#c98528", 3);
const ginger = p("M-18-4C-10-14 14-12 19 0C12 11-10 12-18-4Z", "#ecd08a", 3) + p("M-8-1C0-5 6-4 10 0", "none", 2, "#b98f3d");
const calamansi = c(0, 0, 24, "#4f8a34", 4) + c(0, 0, 18, "#f2c64a", 2) + p("M0-15V15M-13-7.5L13 7.5M-13 7.5L13-7.5", "none", 2.5, CREAM);
const ampalaya = p("M-30 14C-40-24 40-24 30 14C26 18 22 14 20 10C10-6-10-6-20 10C-22 14-26 18-30 14Z", "#8dba4c", 4) + p("M-24-2L-29-8M-10-12L-13-20M10-12L13-20M24-2L29-8", "none", 4, "#4c7a2a");

// ---------- protein ----------
const meat = (f, hi, dk) => p("M-30-8C-28-28-6-30 10-26C30-24 36-4 30 12C24 30-4 30-18 24C-32 18-34 6-30-8Z", f, 4) + p("M-18-8C-14-17-4-18 6-17", "none", 5, hi) + p("M-6 14C4 16 14 12 18 4", "none", 3.5, dk);
const beef = meat("#7d3f22", "#b8724a", "#4a200e");
const pork = meat("#c98254", "#efbb8b", "#8d4f2a") + p("M-28 10C-20 22-6 26 8 25", "none", 6, "#f7dfbd");
const chickenBit = p("M-30-6C-16-18 22-18 32-2C26 14-18 18-30-6Z", "#f0d9ae", 4) + p("M-16-3C-4-8 8-8 18-3", "none", 3, "#c79f63");
const mince = p("M-9 2C-10-8 4-10 9-4C12 4 0 10-9 2Z", "#8a4a27", 3);
const drum = (f, hi, dk) => p("M-7 20V64C-20 64-20 82-6 82C-2 90 8 90 10 81C22 80 20 64 8 64V20Z", CREAM, 4)
  + p("M0 46C-14 46-20 30-30 12C-46-16-28-50 2-50C32-50 46-16 30 12C20 30 14 46 0 46Z", f) + p("M-24-14C-22-28-12-36 0-37", "none", 7, hi) + p("M6 24C14 18 20 8 22-2", "none", 4, dk);
const thigh = (f, hi, dk) => p("M-46 8C-52-26-18-44 12-38C44-33 56-6 42 18C28 40-38 42-46 8Z", f) + p("M-29 0C-27-16-10-25 8-23", "none", 7, hi) + p("M-6 23C12 25 26 18 30 7", "none", 4, dk);
const shrimp = p("M40-34C6-56-44-34-46 8C-47 34-26 50-4 46C-20 36-22 14-8 2C8-10 30-6 42-16Z", "#ee7a4c")
  + p("M-4 46C2 60 18 62 24 54C16 50 14 44 18 36C8 34-2 38-4 46Z", "#d9502a", 4) + p("M-40-14L-16-2M-22-34L-6-10M4-42L10-12M-46 14L-20 18", "none", 4, "#a83418") + c(30, -26, 4, INK, 0) + p("M42-28C60-34 70-24 74-10M42-24C54-22 60-12 60 0", "none", 3);
const hotdog = e(0, 4, 20, 17, "#a32e1c", 4) + e(0, -2, 20, 16, "#e5684a", 4) + p("M-9-6C-6-10 0-11 5-10", "none", 3.5, "#f7b08f");
const eggHalf = e(0, 0, 34, 27, "#fffaf0", 4) + c(3, 0, 15, "#f2a92c", 2.5) + p("M-4-5C-2-8 2-9 5-9", "none", 3, "#fbd888");
const friedEgg = p("M-46 4C-54-22-30-26-22-40C-4-54 16-44 28-34C54-32 52-8 46 8C50 32 26 34 12 40C-10 52-24 38-32 30C-50 28-52 16-46 4Z", "#fffaf0") + c(0, -2, 19, "#f2a92c", 4) + p("M-9-7C-6-13 0-15 5-14", "none", 4, "#fbd888");
const scrambled = p("M-24 6C-32-10-14-22-2-16C10-26 30-14 24 2C30 16 8 22-2 15C-12 22-24 16-24 6Z", "#f6cb4b", 4) + p("M-10-3C-4-8 4-8 10-4", "none", 3, "#fde9a0");
const tofu = p("M-28-12L4-24L30-10L28 16L-4 28L-29 13Z", "#e2a03c", 4) + p("M-28-12L4-24L30-10L-2 3Z", "#f6d387", 4) + p("M-2 3L-4 28", "none", 4);
/** A whole fish facing left, about 260 wide. */
const fish = (f, belly, dk) => p("M-30-36C-14-62 24-58 42-32Z", dk, 4) + p("M-130 2C-96-48 20-54 82-14L128-42C116-14 116 16 128 42L82 14C20 54-96 48-130 2Z", f)
  + p("M-112 14C-70 40 14 42 66 14C16 24-66 26-112 14Z", belly, 0) + p("M-76-33C-60-14-60 14-76 33", "none", 4) + c(-98, -8, 7, "#fff", 3) + c(-98, -8, 2.5, INK, 0)
  + p("M-40 6C-22-4-10 4-14 18C-24 20-34 16-40 6Z", dk, 4) + p("M94-10L114-24M94 10L114 24M98 0H112", "none", 3) + p("M-130 2L-114 5", "none", 4);
const scores = p("M-34-26L-46 0M-4-32L-18 2M28-28L14 4M56-18L46 4", "none", 6);

// ---------- starches, dairy, fruit ----------
const macaroni = p("M-15 10C-17-16 17-16 15 10", "none", 18) + p("M-15 10C-17-16 17-16 15 10", "none", 10, "#f8df9c");
const cheese = p("M-14-8L6-14L16-4L14 10L-6 15L-16 5Z", "#f7c23c", 3.5) + p("M-14-8L-3 0L16-4M-3 0L-6 15", "none", 2.5);
const cheeseShred = p("M-14 3C-6-4 6-4 14 2", "none", 10) + p("M-14 3C-6-4 6-4 14 2", "none", 5, "#fbd45c");
const cube = (f, hi) => p("M-20-9L3-18L21-7L19 12L-3 20L-21 9Z", f, 4) + p("M-20-9L-2 2L21-7M-2 2L-3 20", "none", 3, hi);
const cherry = c(0, 0, 14, "#cf2233", 4) + p("M-6-4C-4-8 0-9 3-8", "none", 3, "#ffb3b3");
const pineapple = c(0, 0, 32, "#f6cf49", 5) + [0, 45, 90, 135, 180, 225, 270, 315].map((a) => p(`M${n1(17 * Math.cos(rad(a)))} ${n1(17 * Math.sin(rad(a)))}L${n1(26 * Math.cos(rad(a)))} ${n1(26 * Math.sin(rad(a)))}`, "none", 3, "#c98f1c")).join("") + c(0, 0, 11, "#a5561b", 4);
const roll = (f, hi) => p("M-74-14C-80-14-80 14-74 14H74C80 14 80-14 74-14Z", f, 5) + p("M-60-5H20M34-5H48", "none", 5, hi) + p("M-50 14L-30-14M30 14L50-14", "none", 3, "#8a4d14");
const noodles = (n, colours, { width = 8, R = 78, line = "#6b3d10", x = 200, y = 200 } = {}) => {
  let out = "";
  for (let i = 0; i < n; i++) {
    const a = r(0, 6.28), d = R * Math.sqrt(1 - i / n) * r(0.8, 1.05), cx = x + d * Math.cos(a), cy = y + d * Math.sin(a), q = r(30, 48), t = r(0, 360), w = r(140, 270);
    const pt = (k) => `${n1(cx + q * Math.cos(rad(t + k)))} ${n1(cy + q * 0.8 * Math.sin(rad(t + k)))}`;
    const path = `M${pt(0)}A${n1(q)} ${n1(q * 0.8)} 0 ${w > 180 ? 1 : 0} 1 ${pt(w)}`;
    out += p(path, "none", width + 5, line) + p(path, "none", width, colours[i % colours.length]);
  }
  return out;
};
const riceMound = (x, y, R) => c(x, y, R, "#fbf4e2") + Array.from({ length: 26 }, (_, i) => {
  const d = (R - 12) * Math.sqrt((i + 0.5) / 26), a = i * 2.4;
  return g(x + d * Math.cos(a), y + d * Math.sin(a), r(0, 180), 1, p("M-5 0L5 0", "none", 4, "#cdbb93"));
}).join("");

const ADOBO = ["#9a4f1c", "#df964e", "#5b2a0e"], PALE = ["#ecc991", "#fdeecb", "#b88a4c"], STEW = ["#c9773a", "#f0b27a", "#85421a"], FRIED = ["#d08a2e", "#f4c56c", "#8c5312"];

// ---------- the dishes ----------
const dishes = {
  "chicken-adobo": () => plate() + pool("#4a2110") + ring(drum(...ADOBO), 3, 78, { s: 0.98, from: 30 }) + ring(thigh(...ADOBO), 3, 84, { s: 0.82, from: 90 }) + g(200, 200, 20, 0.8, thigh(...ADOBO)) + fill([garlic], 9, { R: 122, s: 1.15 }),
  "ginisang-sardinas": () => {
    const sardine = p("M-62 0C-46-24 34-26 62-10L56 14C30 26-46 24-62 0Z", "#8fa3ad") + p("M-50 4C-20 18 26 18 54 6", "none", 6, "#dfe6e4") + p("M-46-6C-20-16 20-18 52-8", "none", 5, "#4d6470");
    return plate(BLUE) + pool("#c8432a") + fill([tomato, onion, redPepper], 13, { R: 124, s: 0.85 }) + g(164, 142, -20, 1.05, sardine) + g(246, 178, 25, 1.05, sardine) + g(150, 216, 12, 1.05, sardine) + g(236, 258, -18, 1.05, sardine) + fill([garlic, onion], 6, { R: 95, s: 0.75 });
  },
  "tortang-talong": () => platter() + g(196, 200, -8, 1, p("M96-14C126-20 142-12 160-20L166-4C146 6 128 14 98 12Z", "#5a7a35") + p("M-128 6C-134-50-70-70-20-58C40-72 100-48 108-8C112 40 58 62 4 54C-56 70-122 54-128 6Z", "#f0b93c")
    + p("M-92 4C-84-26-30-34 10-26C50-30 86-16 90 0C80 24 30 28-6 24C-44 32-84 26-92 4Z", "#7d5470", 4) + p("M-70 4C-30-10 30-10 74 0M-60 14C-20 6 20 6 60 10M-56-10C-20-20 20-18 54-12", "none", 4, "#d9c39a") + p("M-108-10C-104-28-92-38-76-42M-60 46C-40 52-20 48-6 42M60 38C76 32 88 22 92 12M20-50C36-52 50-48 60-42", "none", 6, "#b8701a")) + dip("#c02a1c", 312, 296, 0.95),
  "tokwa-sisig": () => plate(BLUE) + pool("#54290f") + fill([tofu], 14, { R: 112, s: 1.12, rot: 60 }) + fill([garlic, onion, garlic], 12, { R: 105, s: 0.72 }),
  "ginataang-kalabasa": () => bowl("#f3c878", GREEN, "#f8dca0") + fill([squash], 13, { R: 118, s: 1 }) + g(162, 158, -10, 0.95, shrimp) + g(256, 170, 80, 0.95, shrimp) + g(204, 256, 190, 0.95, shrimp) + fill([onion, garlic], 6, { R: 112, s: 0.65 }),
  "pineapple-glazed-ham": () => platter("#5a9236") + [[62, 226], [104, 278], [168, 300], [234, 300], [298, 278], [338, 226]].map(([x, y]) => g(x, y, r(0, 45), 0.95, pineapple) + g(x, y, 0, 0.75, cherry)).join("")
    + p("M80 196C70 108 138 62 206 64C284 64 336 116 322 196C316 250 268 270 202 270C134 270 86 250 80 196Z", "#c4542a") + p("M92 210C112 252 150 258 202 258C254 258 294 250 312 210", "none", 8, "#8f3316")
    + `<clipPath id="ham"><path d="M96 186C90 114 146 78 206 80C272 80 318 122 308 186C296 226 256 236 202 236C146 236 104 226 96 186Z"/></clipPath><g clip-path="url(#ham)">` + p("M80 60H330V250H80Z", "#de7433", 0) + [-160, -110, -60, -10, 40, 90, 140, 190, 240].map((k) => p(`M${80 + k} 250L${280 + k} 50M${80 + k} 50L${280 + k} 250`, "none", 4, "#8f3316")).join("") + "</g>"
    + p("M112 160C118 122 148 100 184 95", "none", 9, "#fbc27c") + g(204, 150, 10, 1.05, pineapple) + g(204, 150, 0, 0.85, cherry),
  "filipino-spaghetti": () => plate() + noodles(84, ["#f2b96a", "#eda650", "#f6ca86"], { R: 114 }) + p("M108 196C104 140 156 112 206 118C262 114 300 156 292 208C286 262 238 290 192 282C142 284 108 246 108 196Z", "#cf3a20") + fill([mince], 24, { R: 78, s: 0.9 }) + fill([hotdog], 8, { R: 86, s: 1.05, rot: 60 }) + fill([cheeseShred], 20, { R: 60, s: 0.95 }),
  "lumpiang-shanghai": () => platter() + [[136, 142, -6], [262, 146, 5], [122, 178, 3], [262, 182, -4], [140, 214, -3], [274, 218, 4], [152, 250, 3]].map(([x, y, a]) => g(x, y, a, 0.86, roll("#dc9836", "#f8d58c"))).join("") + g(196, 162, -8, 0.86, roll("#dc9836", "#f8d58c")) + g(204, 198, 6, 0.86, roll("#dc9836", "#f8d58c")) + dip("#d2401f", 286, 270, 1.05),
  "fruit-salad": () => bowl("#fdf3dc", RED, "#fffaf0") + fill([cube("#f7a23a", "#c86f14"), cube("#f7dc58", "#c39a1f"), cherry, cube("#a9cf6a", "#6b9434"), cheese, cube("#f6e7c4", "#c9b27e")], 26, { R: 122, s: 1.1 }),
  "pancit-canton": () => plate(BLUE) + pool("#c98a2b") + noodles(92, ["#f0bd4f", "#e8ac3c", "#f6cd6c"], { R: 114 }) + fill([carrot, cabbage, chickenBit, carrot, cabbage], 18, { R: 116, s: 0.92 }),
  "lechon-kawali": () => {
    const slab = p("M-24-58H24V56C12 62-12 62-24 56Z", "#c5814d") + p("M-24-24H24V-4H-24Z", "#f8e3c0", 0) + p("M-24 18H24V30H-24Z", "#f8e3c0", 0) + p("M-28-64C-10-70 12-60 28-66V-44C12-38-10-48-28-42Z", "#dc8b23") + p("M-14-57L-8-54M4-58L10-55", "none", 4, "#fbd07c") + p("M-24-44V56C-12 62 12 62 24 56V-44", "none");
    return platter(BLUE) + [82, 134, 186, 238, 290].map((x, i) => g(x + 4, 190 + (i % 2) * 10, i * 3 - 8, 1.02, slab)).join("") + dip("#6b3a16", 304, 288, 1) + g(306, 286, 0, 0.7, garlic);
  },
  "chicken-macaroni-salad": () => bowl("#faeccb", GREEN, "#fdf5df") + fill([macaroni, macaroni, cheese, macaroni, carrotCoin, macaroni, chickenBit], 40, { R: 126, s: 0.92 }),
  "leche-flan": () => platter() + e(200, 226, 146, 74, "#a34a10", 4) + p("M88 254C120 282 170 288 214 286", "none", 6, "#e08a32")
    + p("M72 172V212C72 248 130 268 200 268C270 268 328 248 328 212V172Z", "#f4bf45") + p("M302 226C288 240 254 250 222 252", "none", 6, "#fbdc85")
    + p("M72 168C72 134 130 114 200 114C270 114 328 134 328 168C328 180 318 189 306 196C305 214 288 216 285 205C268 212 250 216 232 218C230 238 210 238 208 220C170 221 146 217 126 210C122 226 106 222 104 202C84 193 72 181 72 168Z", "#8f3d0c") + e(200, 164, 114, 38, "#b8560f", 0) + p("M104 162C112 142 150 132 190 131", "none", 8, "#f7c778") + p("M210 131L224 132", "none", 8, "#f7c778") + [[180, 168], [244, 176], [264, 156], [148, 180]].map(([x, y]) => c(x, y, 4, "#8f3f0a", 0)).join(""),
  "sinigang-na-baboy": () => bowl("#dcb26a", BLUE, "#e8c684") + g(112, 158, 60, 0.95, sitaw) + g(292, 256, 40, 0.95, sitaw) + g(236, 100, 10, 0.85, sitaw) + fill([leaf(), tomato, leaf(), eggplant], 13, { R: 124, s: 1.05 }) + fill([pork], 6, { R: 74, s: 1.3 }) + g(196, 292, 10, 0.95, eggplant) + g(120, 226, -20, 0.95, tomato),
  "tinolang-manok": () => bowl("#ead594", GREEN, "#f2e3b0") + fill([sayote, malunggay], 14, { R: 126, s: 1.05 }) + ring(drum(...PALE), 2, 56, { s: 0.95, from: 20 }) + g(204, 142, 0, 0.85, thigh(...PALE)) + g(190, 256, 160, 0.85, thigh(...PALE)) + g(200, 200, 40, 0.85, malunggay) + fill([ginger, garlic], 7, { R: 110, s: 0.9 }),
  "pinakbet": () => plate(GREEN) + pool("#8a5a2b") + fill([squash, sitawCut, eggplant, tomato, sitawCut, squash, pork, eggplant], 27, { R: 118, s: 1 }),
  "pork-menudo": () => bowl("#c4431f", "#7a4a24", "#d4552a") + fill([pork, potato, carrotCoin, hotdog, redPepper, pork, potato], 27, { R: 122, s: 0.95 }),
  "bistek-tagalog": () => {
    const slice = p("M-52 0C-50-28-16-34 14-30C44-30 58-10 50 10C42 32-4 30-24 26C-42 26-54 16-52 0Z", "#854425") + p("M-34-6C-14-18 12-18 32-10M-26 10C-8 2 14 2 30 8", "none", 4, "#c2794e");
    return plate(BLUE) + pool("#5a2a10") + fill([slice], 9, { R: 96, s: 1, rot: 90 }) + fill([onion], 9, { R: 88, s: 1.35 }) + g(300, 296, 10, 1, calamansi) + g(262, 326, 40, 0.95, calamansi);
  },
  "kare-kare": () => bowl("#cf8431", "#7a4a24", "#dd9945") + g(110, 190, 80, 0.9, sitaw) + g(280, 122, 30, 0.9, sitaw) + g(120, 128, -45, 1.15, pechay) + g(214, 96, 5, 1.1, pechay) + g(294, 178, 70, 1.1, pechay) + fill([beef, eggplant], 9, { R: 92, s: 1.2, y: 212 }) + dip("#7c2440", 312, 312, 1.05),
  "pork-giniling": () => plate() + pool("#a8421f") + fill([mince], 95, { R: 128, s: 1.25 }) + fill([cube("#f0cd74", "#bb8c35"), cube("#e8722a", "#f6a35a")], 22, { R: 118, s: 0.85 }),
  "ginisang-monggo": () => {
    const bean = e(0, 0, 10, 7.5, "#7f8f3a", 3) + p("M-3-2L3-2", "none", 2.5, "#d9e0a0");
    return bowl("#a58a3f", BLUE, "#b59a4e") + fill([bean], 105, { R: 138, s: 1 }) + fill([malunggay, tomato, malunggay], 8, { R: 92, s: 0.95 }) + fill([garlic, onion], 6, { R: 110, s: 0.75 });
  },
  "paksiw-na-bangus": () => platter(BLUE) + e(200, 200, 152, 98, "#e4cf94", 3) + g(112, 128, 30, 0.9, eggplant) + g(188, 118, -10, 0.9, eggplant) + g(270, 128, -30, 0.9, eggplant) + g(200, 202, -3, 1.08, fish("#9fb0b5", "#eef0e6", "#5b7078") + p("M-50-20C-20-30 20-30 60-12", "none", 5, "#4d6470")) + g(130, 268, 15, 0.9, eggplant) + g(222, 276, -10, 0.9, eggplant) + [[172, 262, garlic], [276, 262, ginger], [230, 140, ginger], [150, 140, garlic], [204, 206, ginger], [96, 238, ginger]].map(([x, y, b]) => g(x, y, r(0, 360), 1, b)).join(""),
  "daing-na-bangus": () => {
    const half = "M-134 0C-116-50-80-78-20-78C40-78 82-44 100-10L142-46C136-28 134-12 134 0";
    return platter() + g(196, 200, -4, 1.02, p(`${half}C134 12 136 28 142 46L100 10C82 44 40 78-20 78C-80 78-116 50-134 0Z`, "#c97f2b") + p("M-98 0C-84-36-56-58-18-58C26-58 60-32 78 0C60 32 26 58-18 58C-56 58-84 36-98 0Z", "#efc67d", 4)
      + p("M-112 0H112", "none", 5, "#8a4d14") + [-60, -34, -8, 18, 42].map((x) => p(`M${x} 0L${x - 14}-34M${x} 0L${x - 14} 34`, "none", 4, "#b8762c")).join("") + c(-112, -16, 5, INK, 0) + c(-112, 16, 5, INK, 0)) + fill([toastedGarlic], 9, { R: 78, s: 0.95, sy: 0.5 }) + g(92, 278, 10, 0.9, tomato) + g(142, 296, -12, 0.9, tomato) + dip("#b98a4a", 304, 288, 0.95);
  },
  "beef-tapa": () => {
    const strip = p("M-40 4C-34-18-8-16 6-18C28-22 44-8 40 6C30 20 10 14-6 18C-22 24-40 20-40 4Z", "#7a3418", 4) + p("M-22-2C-8-8 12-10 26-4", "none", 4, "#c26c3c");
    return plate() + riceMound(136, 156, 62) + fill([toastedGarlic], 7, { R: 48, s: 0.8, x: 136, y: 156 }) + fill([strip], 13, { R: 70, s: 1, x: 190, y: 262, sy: 0.7, rot: 100 }) + g(268, 158, 10, 1.25, friedEgg);
  },
  "arroz-caldo": () => bowl("#f3dc9a", BLUE, "#f8e8b8") + fill([p("M-5 0L5 0", "none", 5, "#fffaf0"), p("M-5 0L5 0", "none", 5, "#dcbc6c")], 80, { R: 140 }) + fill([chickenBit], 7, { R: 104, s: 1.15 }) + g(176, 184, -20, 1.35, eggHalf) + g(248, 214, 40, 1.35, eggHalf) + fill([toastedGarlic, toastedGarlic, ginger], 16, { R: 122, s: 0.85 }) + g(286, 286, 10, 1, calamansi),
  "pancit-bihon": () => plate(GREEN) + pool("#cdae70") + noodles(105, ["#ecd6a0", "#e2c585", "#f4e4ba"], { R: 114, width: 4, line: "#96723a" }) + fill([carrot, cabbage, chickenBit], 16, { R: 112, s: 0.9 }) + g(304, 300, 10, 1.05, calamansi) + g(262, 328, 40, 1.05, calamansi),
  "chop-suey": () => plate(BLUE) + pool("#c69a52") + fill([cabbage, carrotCoin, redPepper, sayote, chickenBit, cabbage, greenPepper], 28, { R: 118, s: 1.05 }),
  "adobong-kangkong": () => {
    const stalk = p("M-62 6C-20-12 20-10 62 4", "none", 14) + p("M-62 6C-20-12 20-10 62 4", "none", 7, "#87ac4c");
    return plate() + pool("#4f2b12") + fill([stalk], 13, { R: 72, s: 0.95, rot: 70 }) + fill([leaf("#3c6a2c"), leaf("#4d7a35")], 17, { R: 118, s: 1.25 }) + fill([garlic, toastedGarlic], 14, { R: 108, s: 1 });
  },
  "pritong-galunggong": () => platter(BLUE) + [[186, 142, -3], [212, 194, 2], [188, 246, -3]].map(([x, y, a]) => g(x, y, a, 0.88, fish("#c48a3a", "#ecc67c", "#7f4f16") + scores)).join("") + g(300, 292, 0, 0.95, tomato) + g(338, 268, 40, 0.85, tomato) + g(330, 300, 0, 0.8, onion) + g(276, 310, 0, 0.7, onion) + dip("#c98f3f", 78, 294, 0.9),
  "pork-bbq": () => {
    const bit = p("M-26-20C-10-28 14-26 26-18C32-4 30 14 22 22C6 28-14 26-26 18C-32 4-30-10-26-20Z", "#b5431f") + p("M-16-10C-8-16 4-16 12-13", "none", 5, "#f08d50") + p("M-14 10L-4-2M4 14L16 0", "none", 5, "#4a170a");
    const skewer = p("M-176 0H150", "none", 12) + p("M-176 0H150", "none", 5, "#e6c88c") + [-72, -24, 24, 72, 118].map((x) => `<g transform="translate(${x} 0)">${bit}</g>`).join("");
    return bananaLeaf() + g(210, 132, -10, 0.98, skewer) + g(206, 200, -6, 0.98, skewer) + g(208, 268, -2, 0.98, skewer);
  },
  "turon": () => {
    const t = p("M-96-20C-108-20-108 20-96 20H96C108 20 108-20 96-20Z", "#c9731f") + p("M-80-9H10M26-9H40", "none", 7, "#f9cd7a") + p("M-70 20L-46-20M46 20L70-20", "none", 4, "#7a3d0c") + p("M-30-20C-26 0-14 4-10-20M14 20C18 2 30 2 34 20", "#8f3f0a", 4);
    const cut = e(0, 0, 26, 23, "#c9731f") + e(0, 0, 17, 14, "#f8dd86", 4) + c(0, 0, 3.5, "#9a6a20", 0);
    return platter("#5a9236") + g(176, 136, -5, 1, t) + g(206, 184, 4, 1, t) + g(180, 232, -3, 1, t) + g(294, 228, 0, 1.05, cut) + g(286, 278, 0, 1.05, cut);
  },
  "nilagang-baka": () => bowl("#dfc27c", RED, "#ead398") + g(106, 178, -70, 1.15, pechay) + g(290, 152, 50, 1.15, pechay) + g(196, 98, 0, 1.1, pechay) + fill([beef, potato, cabbage], 13, { R: 104, s: 1.3, y: 214 }) + fill([onion], 3, { R: 100, s: 0.8 }),
  "beef-kaldereta": () => bowl("#a8351a", "#7a4a24", "#b9431f") + fill([beef, potato, redPepper, beef, carrotCoin, greenPepper], 20, { R: 120, s: 1.18 }) + fill([cheeseShred, cheeseShred, labuyo], 17, { R: 86, s: 0.95 }),
  "chicken-afritada": () => plate(GREEN) + pool("#cc4a22") + fill([potato, carrotCoin, greenPepper, redPepper], 17, { R: 124, s: 0.95 }) + ring(drum(...STEW), 3, 54, { s: 0.9, from: 90 }) + g(200, 194, 10, 0.72, thigh(...STEW)) + fill([carrotCoin, onion], 4, { R: 120, s: 0.8 }),
  "ginataang-manok": () => bowl("#f6ecd0", "#7a4a24", "#fcf6e4") + fill([malunggay, sayote], 14, { R: 124, s: 1 }) + ring(drum(...PALE), 3, 56, { s: 0.88, from: 330 }) + g(200, 200, 30, 0.7, thigh(...PALE)) + fill([ginger, garlic], 9, { R: 116, s: 0.85 }),
  "bicol-express": () => bowl("#efd2a0", RED, "#f7e2ba") + fill([pork], 13, { R: 110, s: 1.15 }) + fill([chili], 11, { R: 112, s: 1 }) + fill([labuyo], 12, { R: 116, s: 1.1 }),
  "laing": () => {
    const shred = p("M-34 4C-22-18 4-20 16-12C34-10 38 8 24 14C6 24-24 20-34 4Z", "#3f5a28", 4) + p("M-20 2C-6-8 10-8 22 0", "none", 4, "#7b9447");
    return plate() + pool("#33481f") + fill([shred], 38, { R: 118, s: 1.05 }) + p("M104 180C130 150 160 190 192 162C222 138 252 176 292 152M116 244C150 222 176 262 212 238C244 218 262 252 288 236", "none", 12, "#f7ecd0") + fill([pork], 5, { R: 86, s: 0.85 }) + fill([labuyo], 9, { R: 108, s: 1.15 });
  },
  "chicken-sopas": () => bowl("#f8e6b8", RED, "#fcf0d0") + fill([macaroni, hotdog, macaroni, carrotCoin, macaroni, cabbage, macaroni, chickenBit], 32, { R: 124, s: 0.95 }),
  "pork-sisig": () => {
    const bits = [cube("#b8652c", "#f0b27a"), cube("#8a431b", "#d98b50"), cube("#e8bb84", "#a56a35")];
    return p("M4 200C4 170 20 164 38 162H362C380 164 396 170 396 200C396 230 380 236 362 238H38C20 236 4 230 4 200Z", "#a9713a", 6) + e(200, 200, 172, 128, "#3a3533", 6) + e(200, 200, 154, 110, "#24201e", 4, "#6d6561") + fill(bits, 66, { R: 134, s: 0.82, sy: 0.68 }) + fill([onion, labuyo, labuyo], 15, { R: 122, s: 0.75, sy: 0.68 }) + g(196, 194, 0, 1.1, friedEgg) + g(300, 250, 10, 0.95, calamansi) + g(104, 246, 30, 0.95, calamansi);
  },
  "sinigang-na-hipon": () => bowl("#e3b565", BLUE, "#ecc77f") + g(118, 158, 60, 0.95, sitaw) + g(288, 262, 40, 0.95, sitaw) + g(278, 276, 25, 0.85, sitaw) + [[104, 232, -60], [128, 272, -110], [300, 132, 50], [272, 102, 10], [160, 96, -30]].map(([x, y, a]) => g(x, y, a, 1.3, leaf())).join("") + g(116, 196, -20, 1.1, tomato) + g(214, 104, 12, 1.1, tomato) + g(300, 200, 60, 1.1, tomato) + g(206, 312, 0, 0.9, onion) + g(170, 186, -10, 1.15, shrimp) + g(250, 176, 75, 1.1, shrimp) + g(214, 250, 190, 1.15, shrimp) + g(150, 298, 30, 1, chili),
  "lomi": () => bowl("#c98f45", GREEN, "#d6a159") + noodles(46, ["#f3c95f", "#ecb947", "#f8d984"], { width: 13, R: 108 }) + fill([carrot, pork, cabbage], 12, { R: 112, s: 0.95 }) + g(162, 200, -20, 1.25, eggHalf) + g(236, 186, 30, 1.25, eggHalf),
  "chicken-curry": () => bowl("#e3a92a", "#7a4a24", "#edbb45") + fill([potato, redPepper, carrotCoin, greenPepper], 17, { R: 124, s: 1 }) + ring(drum("#dba03a", "#fbdc8a", "#94621a"), 3, 54, { s: 0.9, from: 210 }) + g(200, 200, 10, 0.72, thigh("#dba03a", "#fbdc8a", "#94621a")),
  "ginisang-ampalaya": () => plate() + pool("#c7a65a") + fill([ampalaya, scrambled, ampalaya, tomato, ampalaya, scrambled], 30, { R: 120, s: 1.05 }) + fill([onion, garlic], 6, { R: 100, s: 0.7 }),
  "pinoy-fried-chicken": () => {
    const crumbs = p("M-20 2L-16 5M-4-14L1-12M12-20L16-16M-10 18L-5 20M10 4L15 6M-2 4L2 7", "none", 5, "#8c5312");
    return plate(BLUE) + ring(drum(...FRIED) + crumbs, 4, 62, { s: 1.02, from: 45 }) + g(200, 196, 15, 0.95, thigh(...FRIED) + crumbs) + dip("#c02a1c", 316, 206, 0.95) + g(88, 212, 10, 1, calamansi);
  },
  "escabeche": () => platter() + e(200, 202, 150, 96, "#d9641f", 3) + g(200, 200, -4, 1.12, fish("#c98d43", "#efcd8c", "#84521b") + scores) + [[128, 178, carrot, 30], [176, 186, redPepper, -10], [226, 176, carrot, -40], [206, 216, greenPepper, 20], [156, 222, carrot, 10], [256, 206, redPepper, 40], [116, 262, greenPepper, -20], [178, 276, carrot, -10], [246, 272, redPepper, 170], [150, 124, carrot, 12], [218, 118, greenPepper, 0], [280, 136, carrot, 40]].map(([x, y, b, a]) => g(x, y, a, 0.95, b)).join("") + fill([ginger, onion], 7, { R: 100, s: 0.8, sy: 0.6 }),
  "champorado": () => bowl("#4d2412", RED, "#5e2d17") + fill([p("M-6 0L6 0", "none", 7, "#7d4425"), p("M-6 0L6 0", "none", 7, "#35170a")], 85, { R: 140 }) + p("M200 198C212 188 226 202 214 216C196 234 164 218 168 190C174 154 226 144 252 176C278 214 250 266 202 268C142 268 108 214 126 162C140 122 184 102 226 106", "none", 14, "#fbf2dc"),
};

const ids = Object.keys(dishes);
const out = fileURLToPath(new URL("../public/dishes/", import.meta.url));
mkdirSync(out, { recursive: true });
for (const [index, [id, draw]] of Object.entries(dishes).entries()) {
  seed = 101 + index * 37;
  symbols = new Map();
  const body = draw();
  const defs = [...symbols].map(([shape, name]) => `<g id="${name}">${shape}</g>`).join("");
  writeFileSync(`${out}${id}.svg`, `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 400" stroke-linecap="round" stroke-linejoin="round"><defs>${defs}</defs>${body}</svg>\n`);
}
// The app reads this list to know which dishes have a drawing.
writeFileSync(fileURLToPath(new URL("../src/data/dish-art.json", import.meta.url)), `${JSON.stringify(ids.sort(), null, 2)}\n`);
console.log(`Drew ${ids.length} dishes into public/dishes/`);
