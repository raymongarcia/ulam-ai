import type { Ingredient, Recipe, RecipeIngredient } from "./types";

/**
 * Everything the app knows about food: dishes, ingredients and their prices.
 * It comes from Supabase when it is configured, otherwise from the files in
 * src/data (see src/data/catalogue.ts). Screens read it with useCatalogue().
 */
export type Catalogue = {
  dishes: Recipe[];
  dishById: Record<string, Recipe>;
  ingredients: Ingredient[];
  ingredientById: Record<string, Ingredient>;
  /** Ingredients offered in the Planner's "What's in your kitchen?" picker. */
  pickerIngredients: Ingredient[];
  source: "database" | "built-in";
};

/** A dish's cost from the market price list: price × quantity, summed. */
export function dishCost(
  ingredients: RecipeIngredient[],
  ingredientById: Record<string, Ingredient>,
): number {
  return Math.round(
    ingredients.reduce(
      (total, item) => total + (ingredientById[item.ingredientId]?.estimatedPrice ?? 0) * item.quantity,
      0,
    ),
  );
}

export function buildCatalogue(
  ingredients: Ingredient[],
  pickerIds: Set<string>,
  dishes: Recipe[],
  source: Catalogue["source"],
): Catalogue {
  return {
    dishes,
    dishById: Object.fromEntries(dishes.map((dish) => [dish.id, dish])),
    ingredients,
    ingredientById: Object.fromEntries(ingredients.map((ingredient) => [ingredient.id, ingredient])),
    pickerIngredients: ingredients.filter((ingredient) => pickerIds.has(ingredient.id)),
    source,
  };
}
