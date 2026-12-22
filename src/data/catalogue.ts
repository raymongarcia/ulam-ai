import { buildCatalogue } from "@/lib/catalogue";
import { dishes } from "./dishes";
import { allIngredients, baseIngredients } from "./ingredients";

/** The catalogue built into the app, used when no database is configured. */
export const builtInCatalogue = buildCatalogue(
  allIngredients,
  new Set(baseIngredients.map((ingredient) => ingredient.id)),
  dishes,
  "built-in",
);
