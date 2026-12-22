import { describe, expect, it } from "vitest";
import { dishById, dishes } from "../data/dishes";
import {
  applySignal,
  dishTags,
  explain,
  nextBatch,
  seasonTags,
  signalForLeave,
  type BatchOptions,
} from "./ranking";
import type { TasteProfile } from "./types";

const christmasWeek = new Date(2026, 11, 22);

/** A repeatable stand-in for Math.random, so tie-breaks vary like the real feed. */
const seeded = (seed: number) => () => {
  seed = (seed * 1664525 + 1013904223) % 4294967296;
  return seed / 4294967296;
};
const ordinaryDay = new Date(2026, 6, 15);

const batch = (overrides: Partial<BatchOptions>) =>
  nextBatch({
    dishes,
    profile: {},
    exclude: new Set(),
    size: 4,
    startIndex: 0,
    date: ordinaryDay,
    random: () => 0,
    ...overrides,
  });

describe("signals", () => {
  it("raises every tag of a hearted dish, and taking the heart back undoes it", () => {
    const tags = ["pork", "prito"];
    const liked = applySignal({}, tags, "like");
    expect(liked).toEqual({ pork: 3, prito: 3 });
    expect(applySignal(liked, tags, "like", -1)).toEqual({ pork: 0, prito: 0 });
  });

  it("weighs list-adds above saves above hearts", () => {
    const score = (signal: "like" | "save" | "list") => applySignal({}, ["x"], signal).x;
    expect(score("list")).toBeGreaterThan(score("save"));
    expect(score("save")).toBeGreaterThan(score("like"));
  });

  it("keeps a tag's score within bounds", () => {
    let profile: TasteProfile = {};
    for (let i = 0; i < 50; i += 1) profile = applySignal(profile, ["pork"], "list");
    expect(profile.pork).toBe(30);
  });

  it("reads a fast swipe as a strong skip and a long look as interest", () => {
    expect(signalForLeave(600)).toBe("quick-skip");
    expect(signalForLeave(2500)).toBe("skip");
    expect(signalForLeave(6000)).toBe("dwell");
  });
});

describe("dish tags", () => {
  it("adds budget and quick from cost and cooking time", () => {
    const tags = dishTags(dishById["adobong-kangkong"]);
    expect(tags).toEqual(expect.arrayContaining(["gulay", "budget", "quick"]));
    expect(dishTags(dishById["kare-kare"])).not.toContain("quick");
  });

  it("uses only tags the feed knows how to label", async () => {
    const { TAG_LABELS } = await import("./ranking");
    for (const dish of dishes) {
      for (const tag of dish.tags) expect(TAG_LABELS, `${dish.id}: ${tag}`).toHaveProperty(tag);
    }
  });
});

describe("season", () => {
  it("favours Noche Buena until Christmas, then Media Noche", () => {
    expect(seasonTags(christmasWeek)).toContain("noche-buena");
    expect(seasonTags(new Date(2026, 11, 28))).toContain("media-noche");
    expect(seasonTags(new Date(2027, 0, 1))).toContain("media-noche");
    expect(seasonTags(ordinaryDay)).toEqual([]);
  });
});

describe("nextBatch", () => {
  it("shows Noche Buena dishes first to a new user in Christmas week", () => {
    for (const seed of [1, 2, 3, 42, 99]) {
      const items = batch({ date: christmasWeek, random: seeded(seed) });
      for (const item of items) {
        expect(dishById[item.dishId].tags, `seed ${seed}`).toContain("noche-buena");
        expect(item.reason).toBe("In season: Noche Buena");
      }
    }
  });

  it("shows Media Noche dishes first after Christmas", () => {
    const items = batch({ date: new Date(2026, 11, 28), random: seeded(7) });
    for (const item of items) expect(dishById[item.dishId].tags).toContain("media-noche");
  });

  it("moves a liked kind of dish to the top", () => {
    let profile: TasteProfile = {};
    for (let i = 0; i < 3; i += 1) profile = applySignal(profile, ["seafood"], "like");
    const [first] = batch({ profile });
    expect(dishById[first.dishId].tags).toContain("seafood");
    expect(first.reason).toBe("Because you liked seafood");
  });

  it("sinks a kind of dish the user keeps swiping past", () => {
    let profile: TasteProfile = {};
    for (let i = 0; i < 4; i += 1) profile = applySignal(profile, ["pork"], "quick-skip");
    const items = batch({ profile, size: 4 });
    for (const item of items) expect(dishById[item.dishId].tags).not.toContain("pork");
  });

  it("makes every fifth card something outside the user's taste", () => {
    let profile: TasteProfile = {};
    for (let i = 0; i < 3; i += 1) profile = applySignal(profile, ["seafood"], "like");
    const items = batch({ profile, size: 5 });
    expect(items[4].reason).toBe("Something new for you");
    expect(dishById[items[4].dishId].tags).not.toContain("seafood");
  });

  it("never repeats a dish within a round and skips excluded ones", () => {
    const exclude = new Set(dishes.slice(0, 10).map((dish) => dish.id));
    const items = batch({ exclude, size: dishes.length });
    const ids = items.map((item) => item.dishId);
    expect(new Set(ids).size).toBe(ids.length);
    expect(ids.length).toBe(dishes.length - 10);
    for (const id of ids) expect(exclude.has(id)).toBe(false);
  });

  it("gives every card a unique key by position", () => {
    const items = batch({ startIndex: 7, size: 2 });
    expect(items.map((item) => item.key)).toEqual([
      `${items[0].dishId}-7`,
      `${items[1].dishId}-8`,
    ]);
  });
});

describe("explain", () => {
  it("falls back to budget when there is no taste or season", () => {
    expect(explain(dishById["adobong-kangkong"], {}, [])).toBe("Budget-friendly pick");
  });
});
