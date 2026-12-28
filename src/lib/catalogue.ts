import { singular } from "./shopping";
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

/** How much of the market unit one kitchen unit uses: about 25 tbsp to a bottle, 10 cloves to a head. */
export const KITCHEN_UNITS: Record<string, number> = { tbsp: 1 / 25, clove: 1 / 10 };

/** What one line of a recipe costs. Prices are per market unit, so tbsp and cloves are converted first. */
export const itemCost = (item: RecipeIngredient, ingredientById: Record<string, Ingredient>): number =>
  (ingredientById[item.ingredientId]?.estimatedPrice ?? 0) * item.quantity * (KITCHEN_UNITS[singular(item.unit)] ?? 1);

/** A dish's cost from the market price list, summed over its ingredients. */
export const dishCost = (ingredients: RecipeIngredient[], ingredientById: Record<string, Ingredient>): number =>
  Math.round(ingredients.reduce((total, item) => total + itemCost(item, ingredientById), 0));

/**
 * The dish with this id, or null. The id can come from a link, so a name every
 * object has, such as "constructor", must not count as a dish.
 */
export const findDish = (dishById: Record<string, Recipe>, id: string | null): Recipe | null =>
  id !== null && Object.hasOwn(dishById, id) ? dishById[id] : null;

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
