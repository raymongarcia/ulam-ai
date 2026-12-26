import { createHash } from "node:crypto";
import { existsSync, readdirSync, readFileSync } from "node:fs";
import { describe, expect, it } from "vitest";
import drawn from "@/data/dish-art.json";
import rendered from "@/data/dish-renders.json";
import { dishes } from "@/data/dishes";
import { dishArt } from "./dishArt";

describe("dishArt", () => {
  it("has a picture on disk for every built-in dish", () => {
    const missing = dishes.filter(({ id }) => {
      const art = dishArt(id);
      return !art || !existsSync(`public${art.src}`);
    });
    expect(missing.map(({ id }) => id)).toEqual([]);
  });

  it("has a drawing for every built-in dish, so a render can be withdrawn", () => {
    expect(dishes.map(({ id }) => id).filter((id) => !drawn.includes(id))).toEqual([]);
  });

  it("lists exactly the files in public/dishes", () => {
    const files = readdirSync("public/dishes").map((file) => file.replace(/\.svg$/, ""));
    expect(files.sort()).toEqual([...drawn].sort());
  });

  it("lists exactly the files in public/dish-renders, all of them real dishes", () => {
    const files = readdirSync("public/dish-renders").map((file) => file.replace(/\.jpg$/, ""));
    expect(files.sort()).toEqual([...rendered].sort());
    const ids = new Set(dishes.map(({ id }) => id));
    expect(rendered.filter((id) => !ids.has(id))).toEqual([]);
  });

  it("shows every listed ulam as its own realistic render", () => {
    expect(dishes.filter(({ id }) => dishArt(id)?.kind !== "render").map(({ id }) => id)).toEqual([]);
    expect(new Set(dishes.map(({ id }) => dishArt(id)?.src)).size).toBe(dishes.length);
  });

  it("has no two renders that are the same file", () => {
    const hashes = rendered.map((id) => createHash("md5").update(readFileSync(`public/dish-renders/${id}.jpg`)).digest("hex"));
    expect(new Set(hashes).size).toBe(rendered.length);
  });

  it("prefers the realistic render over the drawing", () => {
    expect(dishArt("chicken-adobo")).toEqual({ src: "/dish-renders/chicken-adobo.jpg", kind: "render" });
  });

  it("returns null for a dish without a picture", () => {
    expect(dishArt("only-in-the-database")).toBeNull();
  });
});
