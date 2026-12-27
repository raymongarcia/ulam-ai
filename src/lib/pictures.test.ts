import { existsSync, readFileSync } from "node:fs";
import { describe, expect, it } from "vitest";
import sharp from "sharp";
import nextConfig from "../../next.config";
import { dishes } from "@/data/dishes";
import credits from "@/data/picture-credits.json";
import sources from "../../scripts/render-dishes/sources.json";
import imageLoader, { RENDER_WIDTHS } from "./imageLoader";

describe("ready-made pictures", () => {
  it("has every size of every dish that the app can ask for", () => {
    const missing = dishes.flatMap(({ id }) =>
      RENDER_WIDTHS.map((width) => imageLoader({ src: `/dish-renders/${id}.jpg`, width })).filter((src) => !existsSync(`public${src}`)),
    );
    expect(missing).toEqual([]);
  });

  it("offers the browser exactly the sizes that exist", () => {
    const { imageSizes = [], deviceSizes = [] } = nextConfig.images ?? {};
    expect([...imageSizes, ...deviceSizes]).toEqual([...RENDER_WIDTHS]);
    expect(readFileSync("scripts/make-pictures.mjs", "utf8")).toContain(`const WIDTHS = [${RENDER_WIDTHS.join(", ")}]`);
  });

  it("picks the next size up, and leaves drawings alone", () => {
    expect(imageLoader({ src: "/dish-renders/kare-kare.jpg", width: 401 })).toBe("/pictures/kare-kare-800.webp");
    expect(imageLoader({ src: "/dish-renders/kare-kare.jpg", width: 4000 })).toBe("/pictures/kare-kare-1080.webp");
    expect(imageLoader({ src: "/dishes/kare-kare.svg", width: 400 })).toBe("/dishes/kare-kare.svg");
  });

  it("has a 1200x630 link preview for the app and every dish", async () => {
    for (const id of ["anong-ulam", ...dishes.map((dish) => dish.id)]) {
      const { width, height } = await sharp(`public/share/${id}.jpg`).metadata();
      expect([id, width, height]).toEqual([id, 1200, 630]);
    }
  });
});

describe("scans the pictures are built from", () => {
  const LICENSES: Record<string, string> = { "CC Attribution": "CC BY 4.0", "CC0 Public Domain": "CC0" };

  it("are all free for commercial use", () => {
    expect(Object.values(sources).filter(({ license }) => !(license in LICENSES))).toEqual([]);
  });

  it("are credited with their title, maker, link and licence", () => {
    expect(credits.length).toBeGreaterThan(20);
    expect(new Set(credits.map(({ scan }) => scan)).size).toBe(credits.length);
    for (const { scan, title, by, url, license } of credits) {
      const source = sources[scan as keyof typeof sources];
      expect({ title, by, url, license: license.name }).toEqual({ title: source.title, by: source.by, url: source.url, license: LICENSES[source.license] });
      expect(license.url).toMatch(/^https:\/\/creativecommons\.org\//);
    }
  });
});
