import { existsSync, readdirSync } from "node:fs";
import { describe, expect, it } from "vitest";
import drawn from "@/data/dish-art.json";
import { dishes } from "@/data/dishes";
import { dishArt } from "./dishArt";

describe("dishArt", () => {
  it("has a drawing on disk for every built-in dish", () => {
    const missing = dishes.filter(({ id }) => {
      const src = dishArt(id);
      return !src || !existsSync(`public${src}`);
    });
    expect(missing.map(({ id }) => id)).toEqual([]);
  });

  it("lists exactly the files in public/dishes", () => {
    const files = readdirSync("public/dishes").map((file) => file.replace(/\.svg$/, ""));
    expect(files.sort()).toEqual([...drawn].sort());
  });

  it("returns null for a dish without a drawing", () => {
    expect(dishArt("only-in-the-database")).toBeNull();
  });
});
