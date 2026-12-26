import type { Ingredient, Recipe } from "./types";
import { SITE_NAME, SITE_URL } from "./site";

/** The dish's own page. */
export const dishPath = (dishId: string) => `/ulam/${dishId}`;

const minutes = (value: number) => `PT${value}M`;

/** "1 kg Chicken": an ingredient the way a person would write it on a list. */
export const ingredientLine = (item: Recipe["ingredients"][number], ingredientById: Record<string, Ingredient>) =>
  `${item.quantity} ${item.unit} ${ingredientById[item.ingredientId]?.name ?? item.ingredientId}`;

/** Recipe data for search engines. Only facts the app holds: no ratings or reviews. */
export function recipeJsonLd(dish: Recipe, ingredientById: Record<string, Ingredient>) {
  return {
    "@context": "https://schema.org",
    "@type": "Recipe",
    name: dish.name,
    description: dish.description,
    image: [`${SITE_URL}/dish-renders/${dish.id}.jpg`, `${SITE_URL}/share/${dish.id}.jpg`],
    url: `${SITE_URL}${dishPath(dish.id)}`,
    author: { "@type": "Organization", name: SITE_NAME },
    recipeCuisine: "Filipino",
    recipeCategory: dish.meal,
    recipeYield: `${dish.servings} servings`,
    prepTime: minutes(dish.prepMinutes),
    cookTime: minutes(dish.cookMinutes),
    totalTime: minutes(dish.prepMinutes + dish.cookMinutes),
    recipeIngredient: dish.ingredients.map((item) => ingredientLine(item, ingredientById)),
    recipeInstructions: dish.steps.map((text) => ({ "@type": "HowToStep", text })),
  };
}
