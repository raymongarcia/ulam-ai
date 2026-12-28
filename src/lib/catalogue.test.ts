import { describe, expect, it } from "vitest";
import { builtInCatalogue } from "@/data/catalogue";
import { dishCost, findDish, itemCost, KITCHEN_UNITS } from "./catalogue";
import { buildShoppingList, singular } from "./shopping";

const { dishes, dishById, ingredients, ingredientById } = builtInCatalogue;

describe("dish costs", () => {
  it("charges a spoonful, not a bottle, and a clove, not a head", () => {
    const { "soy-sauce": soy, garlic } = ingredientById;
    expect(itemCost({ ingredientId: "soy-sauce", quantity: 5, unit: "tbsp" }, ingredientById)).toBeCloseTo(soy.estimatedPrice / 5);
    expect(itemCost({ ingredientId: "garlic", quantity: 5, unit: "cloves" }, ingredientById)).toBeCloseTo(garlic.estimatedPrice / 2);
  });

  it("knows every unit the recipes use", () => {
    const unknown = dishes.flatMap((dish) =>
      dish.ingredients.filter(({ ingredientId, unit }) => singular(unit) !== ingredientById[ingredientId].unit && !(singular(unit) in KITCHEN_UNITS)).map((item) => `${dish.id}: ${item.unit} ${item.ingredientId}`),
    );
    expect(unknown).toEqual([]);
  });

  it("matches each dish's own ingredients", () => {
    expect(dishes.filter((dish) => dish.estimatedTotalCost !== dishCost(dish.ingredients, ingredientById)).map(({ id }) => id)).toEqual([]);
  });

  it("never costs more than buying the ingredients whole", () => {
    const over = dishes.filter((dish) => dish.estimatedTotalCost > buildShoppingList([dish], ingredientById).reduce((sum, item) => sum + item.cost, 0) + 1);
    expect(over.map(({ id }) => id)).toEqual([]);
    expect(dishById["chicken-adobo"].estimatedTotalCost).toBeLessThan(ingredientById.chicken.estimatedPrice + 40);
  });
});

describe("finding a dish from a link", () => {
  it("finds a dish by its id", () => {
    expect(findDish(dishById, "kare-kare")).toBe(dishById["kare-kare"]);
  });

  it.each([null, "", "no-such-dish", "constructor", "toString", "__proto__"])("finds nothing for %j", (id) => {
    expect(findDish(dishById, id)).toBeNull();
  });
});

describe("prices", () => {
  it("says where each price comes from and how old it is", () => {
    for (const item of ingredients) {
      expect(item.estimatedPrice, item.id).toBeGreaterThan(0);
      expect(item.lastUpdated, item.id).toMatch(/^20\d\d-\d\d-\d\d$/);
      expect(item.market, item.id).toMatch(/^(Estimate|Metro Manila.*|National average|Middle of the DA holiday range)$/);
    }
  });
});
