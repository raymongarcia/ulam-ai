import type { Ingredient, IngredientCategory, Recipe } from "./types";

export type ShoppingItem = {
  ingredientId: string;
  name: string;
  category: IngredientCategory;
  /** Market unit, e.g. "pack" or "kg". */
  unit: string;
  /** How much to buy, in the market unit. */
  buy: number;
  cost: number;
};

/** Units sold whole: you cannot buy 0.25 of a bottle. */
const WHOLE_UNITS = new Set(["pc", "pack", "can", "bottle", "jar", "head", "bundle", "block"]);

const CATEGORY_ORDER: IngredientCategory[] = ["Meat", "Seafood", "Vegetables", "Other Ingredients"];

export const singular = (unit: string) => unit.replace(/s$/, "");

/**
 * Listahan ng mga bibilhin: every ingredient of the given dishes, with the same
 * ingredient across dishes added up and rounded up to what the market sells.
 *
 * A quantity in a kitchen unit (tbsp, cloves, cup) cannot be added to a market
 * unit, so it counts as needing at least one. Ingredients with no market price
 * (water, for one) are left out.
 */
export function buildShoppingList(
  recipes: Recipe[],
  ingredientById: Record<string, Ingredient>,
): ShoppingItem[] {
  const totals = new Map<string, { amount: number; needsSome: boolean }>();

  for (const recipe of recipes) {
    for (const item of recipe.ingredients) {
      const ingredient = ingredientById[item.ingredientId];
      if (!ingredient) continue;
      const entry = totals.get(ingredient.id) ?? { amount: 0, needsSome: false };
      if (singular(item.unit) === ingredient.unit) {
        entry.amount += item.quantity;
      } else {
        entry.needsSome = true;
      }
      totals.set(ingredient.id, entry);
    }
  }

  const items = Array.from(totals, ([ingredientId, { amount, needsSome }]) => {
    const ingredient = ingredientById[ingredientId];
    const isWhole = WHOLE_UNITS.has(ingredient.unit);
    // The small epsilon stops float sums like 0.1 + 0.2 rounding up a whole unit.
    let buy = isWhole ? Math.ceil(amount - 1e-9) : Math.round(amount * 100) / 100;
    if (needsSome) buy = Math.max(buy, isWhole ? 1 : 0.25);
    return {
      ingredientId,
      name: ingredient.name,
      category: ingredient.category,
      unit: ingredient.unit,
      buy,
      cost: Math.round(ingredient.estimatedPrice * buy),
    };
  });

  return items.sort(
    (a, b) =>
      CATEGORY_ORDER.indexOf(a.category) - CATEGORY_ORDER.indexOf(b.category) ||
      a.name.localeCompare(b.name),
  );
}

export const formatQuantity = (value: number) => Number(value.toFixed(2)).toString();
