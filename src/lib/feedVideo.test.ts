import { existsSync, readFileSync, statSync } from "node:fs";
import { describe, expect, it } from "vitest";
import { FEED_VIDEO, FEED_VIDEO_INDEX } from "./feedVideo";

describe("feed video", () => {
  it("has its video and poster on disk", () => {
    expect(existsSync(`public${FEED_VIDEO.src}`)).toBe(true);
    expect(existsSync(`public${FEED_VIDEO.poster}`)).toBe(true);
  });

  it("is light enough for mobile data", () => {
    expect(statSync(`public${FEED_VIDEO.src}`).size).toBeLessThan(5 * 1024 * 1024);
  });

  it("has its index at the front of the file, so it can play while downloading", () => {
    const file = readFileSync(`public${FEED_VIDEO.src}`);
    expect(file.indexOf("moov")).toBeGreaterThan(0);
    expect(file.indexOf("moov")).toBeLessThan(file.indexOf("mdat"));
  });

  it("comes before the first dish", () => {
    expect(FEED_VIDEO_INDEX).toBeLessThan(0);
  });
});
