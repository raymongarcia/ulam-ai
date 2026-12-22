import { buildCatalogue, dishCost, type Catalogue } from "../catalogue";
import type { Difficulty, Ingredient, IngredientCategory, MealType, Recipe } from "../types";

/**
 * Row shapes of the Supabase tables (supabase/migrations) and the conversion
 * between rows and the app's Catalogue, both ways. The seed is written with
 * catalogueToRows and read back with rowsToCatalogue, and a test checks the
 * round trip, so the two cannot drift apart.
 */

export type IngredientRow = {
  id: string;
  name: string;
  category: IngredientCategory;
  unit: string;
  in_picker: boolean;
};

/** One row per ingredient from the current_prices view (latest price). */
export type PriceRow = {
  ingredient_id: string;
  price: number | string;
  market: string;
  recorded_on: string;
};

export type DishRow = {
  id: string;
  name: string;
  description: string;
  image_url: string | null;
  meal: MealType;
  servings: number;
  prep_minutes: number;
  cook_minutes: number;
  difficulty: Difficulty;
  /** Hand-set cost; null means "work it out from current prices". */
  cost_override: number | string | null;
  steps: string[];
  tips: string[];
  sort_order: number;
};

export type DishIngredientRow = {
  dish_id: string;
  ingredient_id: string;
  quantity: number | string;
  unit: string;
  position: number;
};

export type DishTagRow = {
  dish_id: string;
  tag: string;
  position: number;
};

export type CatalogueRows = {
  ingredients: IngredientRow[];
  prices: PriceRow[];
  dishes: DishRow[];
  dishIngredients: DishIngredientRow[];
  dishTags: DishTagRow[];
};

/** Postgres numeric can arrive as a string, depending on the client. */
const num = (value: number | string) => Number(value);

export function rowsToCatalogue(rows: CatalogueRows): Catalogue {
  const priceById = new Map(rows.prices.map((row) => [row.ingredient_id, row]));
  const ingredients: Ingredient[] = rows.ingredients.map((row) => {
    const price = priceById.get(row.id);
    return {
      id: row.id,
      name: row.name,
      category: row.category,
      unit: row.unit,
      estimatedPrice: price ? num(price.price) : 0,
      lastUpdated: price?.recorded_on ?? "",
      market: price?.market ?? "",
    };
  });
  const ingredientById = Object.fromEntries(ingredients.map((ingredient) => [ingredient.id, ingredient]));

  const group = <T extends { dish_id: string }>(items: T[]) => {
    const byDish = new Map<string, T[]>();
    for (const item of items) byDish.set(item.dish_id, [...(byDish.get(item.dish_id) ?? []), item]);
    return byDish;
  };
  const ingredientsByDish = group(rows.dishIngredients);
  const tagsByDish = group(rows.dishTags);

  const dishes: Recipe[] = [...rows.dishes]
    .sort((a, b) => a.sort_order - b.sort_order)
    .map((row) => {
      const dishIngredients = (ingredientsByDish.get(row.id) ?? [])
        .sort((a, b) => a.position - b.position)
        .map((item) => ({ ingredientId: item.ingredient_id, quantity: num(item.quantity), unit: item.unit }));
      return {
        id: row.id,
        name: row.name,
        description: row.description,
        ...(row.image_url ? { image: row.image_url } : {}),
        meal: row.meal,
        servings: row.servings,
        prepMinutes: row.prep_minutes,
        cookMinutes: row.cook_minutes,
        difficulty: row.difficulty,
        estimatedTotalCost:
          row.cost_override === null ? dishCost(dishIngredients, ingredientById) : num(row.cost_override),
        ingredients: dishIngredients,
        steps: row.steps,
        tips: row.tips,
        tags: (tagsByDish.get(row.id) ?? [])
          .sort((a, b) => a.position - b.position)
          .map((item) => item.tag),
      };
    });

  return buildCatalogue(
    ingredients,
    new Set(rows.ingredients.filter((row) => row.in_picker).map((row) => row.id)),
    dishes,
    "database",
  );
}

export function catalogueToRows(catalogue: Catalogue): CatalogueRows {
  const pickerIds = new Set(catalogue.pickerIngredients.map((ingredient) => ingredient.id));
  return {
    ingredients: catalogue.ingredients.map((ingredient) => ({
      id: ingredient.id,
      name: ingredient.name,
      category: ingredient.category,
      unit: ingredient.unit,
      in_picker: pickerIds.has(ingredient.id),
    })),
    prices: catalogue.ingredients.map((ingredient) => ({
      ingredient_id: ingredient.id,
      price: ingredient.estimatedPrice,
      market: ingredient.market,
      recorded_on: ingredient.lastUpdated,
    })),
    dishes: catalogue.dishes.map((dish, index) => {
      const computed = dishCost(dish.ingredients, catalogue.ingredientById);
      return {
        id: dish.id,
        name: dish.name,
        description: dish.description,
        image_url: dish.image ?? null,
        meal: dish.meal,
        servings: dish.servings,
        prep_minutes: dish.prepMinutes,
        cook_minutes: dish.cookMinutes,
        difficulty: dish.difficulty,
        // Only dishes whose cost was set by hand keep a fixed cost.
        cost_override: dish.estimatedTotalCost === computed ? null : dish.estimatedTotalCost,
        steps: dish.steps,
        tips: dish.tips,
        sort_order: index,
      };
    }),
    dishIngredients: catalogue.dishes.flatMap((dish) =>
      dish.ingredients.map((item, position) => ({
        dish_id: dish.id,
        ingredient_id: item.ingredientId,
        quantity: item.quantity,
        unit: item.unit,
        position,
      })),
    ),
    dishTags: catalogue.dishes.flatMap((dish) =>
      dish.tags.map((tag, position) => ({ dish_id: dish.id, tag, position })),
    ),
  };
}
