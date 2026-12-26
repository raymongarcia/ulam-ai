import drawn from "@/data/dish-art.json";
import rendered from "@/data/dish-renders.json";

const drawnIds = new Set<string>(drawn);
const renderedIds = new Set<string>(rendered);

export type DishPicture = { src: string; kind: "render" | "drawing" };

/**
 * The dish's picture: the realistic render if there is one, otherwise the drawing.
 * Null when there is neither (e.g. a dish added only in the database).
 */
export const dishArt = (dishId: string): DishPicture | null => {
  if (renderedIds.has(dishId)) return { src: `/dish-renders/${dishId}.jpg`, kind: "render" };
  if (drawnIds.has(dishId)) return { src: `/dishes/${dishId}.svg`, kind: "drawing" };
  return null;
};
