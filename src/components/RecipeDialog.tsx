"use client";

import { useEffect, useRef } from "react";
import { X } from "lucide-react";
import type { Recipe } from "@/lib/types";
import { useCatalogue } from "./CatalogueProvider";
import DishArt from "./DishArt";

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
            <button type="button" onClick={onClose} aria-label="Close recipe" className="icon-btn">
              <X aria-hidden="true" />
            </button>
          </div>
          <DishArt dishId={dish.id} className="recipe-dialog__art" sizes="280px" eager />
          <p className="lot__desc">{dish.description}</p>

          <dl className="facts">
            <div>
              <dt>Cost</dt>
              <dd>₱{dish.estimatedTotalCost}</dd>
            </div>
            <div>
              <dt>Servings</dt>
              <dd>{dish.servings}</dd>
            </div>
            <div>
              <dt>Prep</dt>
              <dd>{dish.prepMinutes}m</dd>
            </div>
            <div>
              <dt>Cook</dt>
              <dd>{dish.cookMinutes}m</dd>
            </div>
          </dl>

          <section aria-labelledby="recipe-dialog-ing">
            <h3 id="recipe-dialog-ing" className="sub-head">Ingredients</h3>
            <div className="table-wrap">
              <table className="ledger">
                <thead>
                  <tr>
                    <th scope="col">Ingredient</th>
                    <th scope="col">Qty</th>
                    <th scope="col">Unit</th>
                  </tr>
                </thead>
                <tbody>
                  {dish.ingredients.map((item) => (
                    <tr key={item.ingredientId}>
                      <td>{ingredientById[item.ingredientId]?.name ?? item.ingredientId}</td>
                      <td>{item.quantity}</td>
                      <td>{item.unit}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </section>

          <section aria-labelledby="recipe-dialog-steps">
            <h3 id="recipe-dialog-steps" className="sub-head">Paano lutuin</h3>
            <ol className="steps">
              {dish.steps.map((step, index) => (
                <li key={step}>
                  <span className="steps__n" aria-hidden="true">{index + 1}</span>
                  <span>{step}</span>
                </li>
              ))}
            </ol>
          </section>

          <ul className="tips">
            {dish.tips.map((tip) => (
              <li key={tip}>{tip}</li>
            ))}
          </ul>
        </div>
      )}
    </dialog>
  );
}
