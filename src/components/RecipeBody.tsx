import type { Ingredient, Recipe } from "@/lib/types";
import { priceNote } from "@/lib/prices";

type RecipeBodyProps = {
  dish: Recipe;
  ingredientById: Record<string, Ingredient>;
  /** Keeps heading ids unique on the page. */
  idPrefix: string;
  /** One level below the dish name's own heading. */
  heading?: "h2" | "h3";
};

/** A recipe's facts, ingredients, steps and tips. Used in the recipe dialog and on the dish's own page. */
export default function RecipeBody({ dish, ingredientById, idPrefix, heading: Heading = "h3" }: RecipeBodyProps) {
  return (
    <>
      <p className="lot__desc">{dish.description}</p>

      <dl className="facts">
        <div>
          <dt>Est. cost</dt>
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
      <p className="note">{priceNote(dish, ingredientById)}</p>

      <section aria-labelledby={`${idPrefix}-ing`}>
        <Heading id={`${idPrefix}-ing`} className="sub-head">Ingredients</Heading>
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

      <section aria-labelledby={`${idPrefix}-steps`}>
        <Heading id={`${idPrefix}-steps`} className="sub-head">Paano lutuin</Heading>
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
    </>
  );
}
