import drawn from "@/data/dish-art.json";

const drawnIds = new Set<string>(drawn);

/** The dish's illustration, or null when none has been drawn (e.g. a dish added only in the database). */
export const dishArt = (dishId: string): string | null =>
  drawnIds.has(dishId) ? `/dishes/${dishId}.svg` : null;
