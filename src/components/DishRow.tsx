"use client";

import type { ReactNode } from "react";
import type { Recipe } from "@/lib/types";

/** One dish in the Saved and Listahan collections. */
export default function DishRow({ dish, children }: { dish: Recipe; children: ReactNode }) {
  return (
    <li className="dish-row">
      <div className="dish-row__text">
        <h3>{dish.name}</h3>
        <p className="dish-row__meta">
          <span>₱{dish.estimatedTotalCost}</span>
          <span>{dish.prepMinutes + dish.cookMinutes}m</span>
          <span>Serves {dish.servings}</span>
        </p>
      </div>
      <div className="dish-row__actions">{children}</div>
    </li>
  );
}
