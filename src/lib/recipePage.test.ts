import { describe, expect, it } from "vitest";
import { builtInCatalogue } from "@/data/catalogue";
import { priceNote } from "./prices";
import { recipeJsonLd } from "./recipePage";
import { dishLink, dishSharePayload } from "./share";

const { dishes, dishById, ingredientById } = builtInCatalogue;

describe("recipe data for search engines", () => {
  it("is complete for every dish", () => {
    for (const dish of dishes) {
      const data = recipeJsonLd(dish, ingredientById);
      expect(data.name).toBe(dish.name);
      expect(data.recipeIngredient).toHaveLength(dish.ingredients.length);
      expect(data.recipeInstructions.length).toBeGreaterThan(0);
      expect(data.image.every((url) => url.startsWith("http"))).toBe(true);
      // Every ingredient has a real name, not its id.
      expect(dish.ingredients.filter((item) => !ingredientById[item.ingredientId])).toEqual([]);
    }
  });

  it("claims no ratings or reviews", () => {
    expect(JSON.stringify(dishes.map((dish) => recipeJsonLd(dish, ingredientById)))).not.toMatch(/rating|review/i);
  });
});

describe("sharing a dish", () => {
  it("links to the dish's own page", () => {
    expect(dishLink("kare-kare", "https://example.ph")).toBe("https://example.ph/ulam/kare-kare");
  });

  it("opens a database-only dish inside the app, since it has no page", () => {
    expect(dishLink("bagong ulam", "https://example.ph")).toBe("https://example.ph/?ulam=bagong%20ulam");
  });

  it("says the cost is approximate", () => {
    expect(dishSharePayload(dishById["kare-kare"], "https://example.ph").text).toMatch(/^Anong ulam\? Kare-Kare, about ₱\d+ for \d+\.$/);
  });
});

describe("priceNote", () => {
  const dish = { ...dishById["chicken-adobo"], ingredients: [{ ingredientId: "a", quantity: 1, unit: "kg" }, { ingredientId: "b", quantity: 1, unit: "pc" }] };
  const priced = (a: string, b: string) => ({ a: { ...ingredientById.pork, lastUpdated: a }, b: { ...ingredientById.egg, lastUpdated: b } });

  it("gives the age of the prices", () => {
    expect(priceNote(dish, priced("2026-12-20", "2026-12-02"))).toBe("Estimated cost, using prices from Dec 2026.");
    expect(priceNote(dish, priced("2026-12-20", "2026-11-01"))).toBe("Estimated cost, using prices from Nov 2026 to Dec 2026.");
  });

  it("still says it is an estimate when no price is known", () => {
    expect(priceNote(dish, {})).toBe("Estimated cost.");
  });
});
