// Makes the picture files the site serves, from public/dish-renders/:
//   public/pictures/<id>-<width>.webp   sizes for the app (src/lib/imageLoader.ts)
//   public/share/<id>.jpg               1200x630 previews for Messenger and Facebook
// Runs before dev, build and test; skips files that are up to date. Both folders are git-ignored.
// `--icons` also redraws the committed app icons.
import { existsSync, mkdirSync, readdirSync, readFileSync, statSync, writeFileSync } from "node:fs";
import sharp from "sharp";

// The first deploy is what gives the site its address, so this warns instead of stopping the build.
if ((process.env.CI || process.env.WORKERS_CI) && !process.env.NEXT_PUBLIC_SITE_URL) {
  console.warn("NEXT_PUBLIC_SITE_URL is not set: link previews and the sitemap will not work until it is. See docs/deploy.md.");
}

const WIDTHS = [160, 400, 800, 1080];
const SOURCE = "public/dish-renders";
const ids = readdirSync(SOURCE).filter((file) => file.endsWith(".jpg")).map((file) => file.slice(0, -4));
for (const folder of ["public/pictures", "public/share"]) mkdirSync(folder, { recursive: true });

const isFresh = (output, input) => existsSync(output) && statSync(output).mtimeMs >= statSync(input).mtimeMs;
const jobs = [];
const make = (output, input, work) => {
  if (!isFresh(output, input)) jobs.push(() => work().toFile(output));
};

for (const id of ids) {
  const source = `${SOURCE}/${id}.jpg`;
  for (const width of WIDTHS) {
    make(`public/pictures/${id}-${width}.webp`, source, () => sharp(source).resize(width, width).webp({ quality: 78 }));
  }
  // The food sits a little below the middle, so the wide crop does too.
  make(`public/share/${id}.jpg`, source, () =>
    sharp(source).resize(1200, 1200).extract({ left: 0, top: 330, width: 1200, height: 630 }).jpeg({ quality: 82, mozjpeg: true }),
  );
}

// The preview for the app itself: eight dishes, four across.
const cover = ["chicken-adobo", "sinigang-na-baboy", "pork-sisig", "kare-kare", "lumpiang-shanghai", "beef-tapa", "pancit-bihon", "leche-flan"];
if (!isFresh("public/share/anong-ulam.jpg", `${SOURCE}/${cover[0]}.jpg`)) {
  jobs.push(async () => {
    const tiles = await Promise.all(cover.map((id) => sharp(`${SOURCE}/${id}.jpg`).resize(300, 315).toBuffer()));
    await sharp({ create: { width: 1200, height: 630, channels: 3, background: "#15100d" } })
      .composite(tiles.map((input, index) => ({ input, left: (index % 4) * 300, top: Math.floor(index / 4) * 315 })))
      .jpeg({ quality: 82, mozjpeg: true })
      .toFile("public/share/anong-ulam.jpg");
  });
}

for (let i = 0; i < jobs.length; i += 8) await Promise.all(jobs.slice(i, i + 8).map((job) => job()));
console.log(`Pictures: ${jobs.length} made for ${ids.length} dishes`);

if (process.argv.includes("--icons")) {
  mkdirSync("public/icons", { recursive: true });
  // Renders differ in size, so crop from a fixed 1200px copy.
  const adobo = await sharp(`${SOURCE}/chicken-adobo.jpg`).resize(1200, 1200).png().toBuffer();
  const bowl = (size) => sharp(adobo).extract({ left: 260, top: 420, width: 720, height: 720 }).resize(size, size).png({ palette: true });
  await bowl(192).toFile("src/app/icon.png");
  await bowl(180).toFile("src/app/apple-icon.png");
  await bowl(192).toFile("public/icons/icon-192.png");
  await bowl(512).toFile("public/icons/icon-512.png");
  // favicon.ico: a one-image ICO wrapping a 48px RGBA PNG
  const png = await sharp(await bowl(192).toBuffer()).resize(48, 48).ensureAlpha().png({ palette: false }).toBuffer();
  const head = Buffer.alloc(22);
  head.writeUInt16LE(1, 2); head.writeUInt16LE(1, 4); head.writeUInt8(48, 6); head.writeUInt8(48, 7);
  head.writeUInt16LE(1, 10); head.writeUInt16LE(32, 12); head.writeUInt32LE(png.length, 14); head.writeUInt32LE(22, 18);
  writeFileSync("src/app/favicon.ico", Buffer.concat([head, png]));
  console.log("Icons redrawn", readFileSync("src/app/favicon.ico").length, "bytes favicon");
}
