import { describe, expect, it, vi } from "vitest";
import { dishArt } from "./dishArt";

// As if every render but one had been withdrawn.
vi.mock("@/data/dish-renders.json", () => ({ default: ["chicken-adobo"] }));

describe("dishArt without a render", () => {
  it("falls back to the drawing", () => {
    expect(dishArt("kare-kare")).toEqual({ src: "/dishes/kare-kare.svg", kind: "drawing" });
    expect(dishArt("chicken-adobo")?.kind).toBe("render");
  });
});
