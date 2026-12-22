import { describe, expect, it } from "vitest";
import { dishById } from "../data/dishes";
import { ingredientById } from "../data/ingredients";
import { buildShoppingList } from "./shopping";
import type { Recipe } from "./types";

const dish = (ingredients: Recipe["ingredients"]): Recipe => ({
  id: "test",
  name: "Test",
  description: "",
  meal: "Lunch",
  servings: 1,
  prepMinutes: 0,
  cookMinutes: 0,
  difficulty: "Easy",
  estimatedTotalCost: 0,
  ingredients,
  steps: [],
  tips: [],
  tags: [],
});

const find = (list: ReturnType<typeof buildShoppingList>, id: string) =>
  list.find((item) => item.ingredientId === id);

describe("buildShoppingList", () => {
  it("adds the same ingredient across dishes into one line", () => {
    const list = buildShoppingList(
      [dish([{ ingredientId: "garlic", quantity: 0.5, unit: "head" }]), dish([{ ingredientId: "garlic", quantity: 1, unit: "head" }])],
      ingredientById,
    );
    expect(list.filter((item) => item.ingredientId === "garlic")).toHaveLength(1);
    expect(find(list, "garlic")?.buy).toBe(2);
  });

  it("rounds whole-sold units up but keeps kilos exact", () => {
    const list = buildShoppingList(
      [
        dish([
          { ingredientId: "soy-sauce", quantity: 0.1, unit: "bottle" },
          { ingredientId: "pork", quantity: 0.75, unit: "kg" },
        ]),
        dish([
          { ingredientId: "soy-sauce", quantity: 0.2, unit: "bottle" },
          { ingredientId: "pork", quantity: 0.5, unit: "kg" },
        ]),
      ],
      ingredientById,
    );
    expect(find(list, "soy-sauce")?.buy).toBe(1);
    expect(find(list, "pork")?.buy).toBe(1.25);
    expect(find(list, "pork")?.cost).toBe(Math.round(ingredientById.pork.estimatedPrice * 1.25));
  });

  it("does not round a whole number of units up by float error", () => {
    const list = buildShoppingList(
      [dish([{ ingredientId: "egg", quantity: 0.1, unit: "pc" }, { ingredientId: "egg", quantity: 0.2, unit: "pc" }, { ingredientId: "egg", quantity: 0.7, unit: "pc" }])],
      ingredientById,
    );
    expect(find(list, "egg")?.buy).toBe(1);
  });

  it("counts a kitchen-unit amount as needing one, and skips unpriced items", () => {
    const list = buildShoppingList([dishById["chicken-adobo"]], ingredientById);
    expect(find(list, "soy-sauce")?.buy).toBe(1); // 3 tbsp → one bottle
    expect(find(list, "garlic")?.buy).toBe(1); // 5 cloves → one head
    expect(find(list, "chicken")?.buy).toBe(1);
    expect(find(list, "water")).toBeUndefined();
  });

  it("orders the list by market section", () => {
    const list = buildShoppingList([dishById["sinigang-na-baboy"]], ingredientById);
    expect(list[0].category).toBe("Meat");
    expect(list.at(-1)?.category).toBe("Other Ingredients");
  });
});
