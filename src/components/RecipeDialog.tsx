"use client";

import { useEffect, useRef } from "react";
import { X } from "lucide-react";
import { dishSharePayload } from "@/lib/share";
import type { Recipe } from "@/lib/types";
import { useCatalogue } from "./CatalogueProvider";
import DishArt from "./DishArt";
import RecipeBody from "./RecipeBody";
import ShareButton from "./ShareButton";

type RecipeDialogProps = {
  dish: Recipe | null;
  onClose: () => void;
};

/** The full recipe in a modal sheet, opened from the feed, Saved or Listahan. */
export default function RecipeDialog({ dish, onClose }: RecipeDialogProps) {
  const { ingredientById } = useCatalogue();
  const ref = useRef<HTMLDialogElement>(null);

  useEffect(() => {
    const dialog = ref.current;
    if (!dialog) return;
    if (dish && !dialog.open) dialog.showModal();
    if (!dish && dialog.open) dialog.close();
  }, [dish]);

  return (
    <dialog
      ref={ref}
      className="recipe-dialog"
      aria-labelledby="recipe-dialog-title"
      onClose={onClose}
      onClick={(event) => {
        // A click on the backdrop lands on the dialog element itself.
        if (event.target === event.currentTarget) onClose();
      }}
    >
      {dish && (
        <div className="recipe-dialog__body">
          <div className="recipe-dialog__head">
            <h2 id="recipe-dialog-title">{dish.name}</h2>
            <div className="recipe-dialog__actions">
              <ShareButton
                className="icon-btn"
                label={`Share ${dish.name}`}
                payload={() => dishSharePayload(dish, window.location.origin)}
              />
              <button type="button" onClick={onClose} aria-label="Close recipe" className="icon-btn">
                <X aria-hidden="true" />
              </button>
            </div>
          </div>
          <DishArt dishId={dish.id} className="recipe-dialog__art" sizes="280px" eager />
          <RecipeBody dish={dish} ingredientById={ingredientById} idPrefix="recipe-dialog" />
        </div>
      )}
    </dialog>
  );
}
