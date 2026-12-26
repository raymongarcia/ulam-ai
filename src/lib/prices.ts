import type { Ingredient, Recipe } from "./types";

const month = (date: string) =>
  new Date(`${date}T00:00:00Z`).toLocaleDateString("en-PH", { month: "short", year: "numeric", timeZone: "UTC" });

/** Says plainly that a cost is an estimate, and how old the prices behind it are. */
export function priceNote(dish: Recipe, ingredientById: Record<string, Ingredient>): string {
  const dates = dish.ingredients
    .map((item) => ingredientById[item.ingredientId]?.lastUpdated)
    .filter((date) => date !== undefined)
    .sort();
  if (dates.length === 0) return "Estimated cost.";
  const [from, to] = [month(dates[0]), month(dates[dates.length - 1])];
  return `Estimated cost, using prices from ${from === to ? from : `${from} to ${to}`}.`;
}
