"use client";

import { useCatalogue } from "./CatalogueProvider";
import DishRow from "./DishRow";

type SavedViewProps = {
  saved: string[];
  listed: string[];
  onToggleSave: (dishId: string) => void;
  onToggleList: (dishId: string) => void;
  onOpenRecipe: (dishId: string) => void;
};

export default function SavedView({ saved, listed, onToggleSave, onToggleList, onOpenRecipe }: SavedViewProps) {
  const { dishById } = useCatalogue();
  const dishes = saved.map((id) => dishById[id]).filter((dish) => dish !== undefined);

  return (
    <section className="container collection" aria-labelledby="saved-title">
      <div className="block block__head collection__head">
        <div>
          <h1 id="saved-title" className="collection__title">Saved</h1>
          <p className="note">Your favourite dishes, to come back to anytime.</p>
        </div>
      </div>

      {dishes.length === 0 ? (
        <p className="empty-state">Nothing saved yet. Tap Save on a dish in the feed to keep it here.</p>
      ) : (
        <ul className="dish-list">
          {dishes.map((dish) => {
            const isListed = listed.includes(dish.id);
            return (
              <DishRow key={dish.id} dish={dish}>
                <button type="button" className="link-btn" onClick={() => onOpenRecipe(dish.id)}>
                  Recipe
                </button>
                <button
                  type="button"
                  className="link-btn"
                  aria-pressed={isListed}
                  onClick={() => onToggleList(dish.id)}
                >
                  {isListed ? "In Listahan" : "Add to Listahan"}
                </button>
                <button
                  type="button"
                  className="link-btn"
                  onClick={() => onToggleSave(dish.id)}
                  aria-label={`Remove ${dish.name} from Saved`}
                >
                  Remove
                </button>
              </DishRow>
            );
          })}
        </ul>
      )}
    </section>
  );
}
