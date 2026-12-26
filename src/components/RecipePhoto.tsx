import type { Recipe } from "@/lib/types";
import { dishArt } from "@/lib/dishArt";
import DishArt from "./DishArt";

type RecipePhotoProps = { recipe: Recipe; variant: "lot" | "sheet"; sizes: string };

/** A dish's picture in the Planner. A dish known only to the database falls back to its own image link. */
export default function RecipePhoto({ recipe, variant, sizes }: RecipePhotoProps) {
  if (dishArt(recipe.id)) {
    return (
      <figure className={`photo photo--${variant}`}>
        <DishArt dishId={recipe.id} className="photo__art" sizes={sizes} />
      </figure>
    );
  }
  if (!recipe.image) return null;
  return (
    <figure className={`photo photo--${variant}`} data-slot={`${variant}-${recipe.id}`}>
      {/* eslint-disable-next-line @next/next/no-img-element -- any host may appear in the database */}
      <img src={recipe.image} alt={recipe.name} width={900} height={675} loading="lazy" />
    </figure>
  );
}
