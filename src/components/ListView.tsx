"use client";

import { useMemo } from "react";
import { Copy } from "lucide-react";
import { buildShoppingList, formatQuantity, type ShoppingItem } from "@/lib/shopping";
import type { IngredientCategory } from "@/lib/types";
import { copyText } from "@/lib/usePersistentState";
import { useCatalogue } from "./CatalogueProvider";
import DishRow from "./DishRow";
import ShareButton from "./ShareButton";

const SECTION_LABELS: Record<IngredientCategory, string> = {
  Meat: "Karne",
  Seafood: "Isda at seafood",
  Vegetables: "Gulay at prutas",
  "Other Ingredients": "Grocery",
};

type ListViewProps = {
  listed: string[];
  /** Ingredient ids ticked off as already owned or bought. */
  ticked: string[];
  onToggleList: (dishId: string) => void;
  onToggleTick: (ingredientId: string) => void;
  onClearTicks: () => void;
  onOpenRecipe: (dishId: string) => void;
  onNotify: (message: string) => void;
};

export default function ListView({
  listed,
  ticked,
  onToggleList,
  onToggleTick,
  onClearTicks,
  onOpenRecipe,
  onNotify,
}: ListViewProps) {
  const { dishById, ingredientById } = useCatalogue();
  const dishes = useMemo(
    () => listed.map((id) => dishById[id]).filter((dish) => dish !== undefined),
    [dishById, listed],
  );
  const shopping = useMemo(() => buildShoppingList(dishes, ingredientById), [dishes, ingredientById]);
  // buildShoppingList already orders items by market section.
  const sections = useMemo(() => {
    const grouped = new Map<IngredientCategory, ShoppingItem[]>();
    for (const item of shopping) grouped.set(item.category, [...(grouped.get(item.category) ?? []), item]);
    return Array.from(grouped);
  }, [shopping]);
  const total = dishes.reduce((sum, dish) => sum + dish.estimatedTotalCost, 0);
  const stillToBuy = shopping
    .filter((item) => !ticked.includes(item.ingredientId))
    .reduce((sum, item) => sum + item.cost, 0);

  const listText = () => {
    const lines = shopping
      .filter((item) => !ticked.includes(item.ingredientId))
      .map((item) => `- ${item.name}: ${formatQuantity(item.buy)} ${item.unit} (≈ ₱${item.cost})`);
    return [
      "Listahan ng mga bibilhin",
      `Para sa: ${dishes.map((dish) => dish.name).join(", ")}`,
      ...lines,
      `Kabuuan: ≈ ₱${stillToBuy}`,
    ].join("\n");
  };

  const copyList = async () => {
    await copyText(listText());
    onNotify("Listahan copied");
  };

  return (
    <section className="container collection" aria-labelledby="list-title">
      <div className="block block__head collection__head">
        <div>
          <h1 id="list-title" className="collection__title">Listahan</h1>
          <p className="note">Dishes you plan to cook, and everything to buy for them.</p>
        </div>
      </div>

      {dishes.length === 0 ? (
        <p className="empty-state">
          Your list is empty. Tap Listahan on a dish in the feed, or Add to Listahan in Saved.
        </p>
      ) : (
        <div className="collection__grid">
          <section aria-labelledby="lulutuin-head">
            <div className="block__head">
              <h2 id="lulutuin-head">Lulutuin</h2>
              <p className="collection__sum">≈ ₱{total.toLocaleString("en-PH")}</p>
            </div>
            <ul className="dish-list">
              {dishes.map((dish) => (
                <DishRow key={dish.id} dish={dish}>
                  <button type="button" className="link-btn" onClick={() => onOpenRecipe(dish.id)}>
                    Recipe
                  </button>
                  <button
                    type="button"
                    className="link-btn"
                    onClick={() => onToggleList(dish.id)}
                    aria-label={`Remove ${dish.name} from Listahan`}
                  >
                    Remove
                  </button>
                </DishRow>
              ))}
            </ul>
          </section>

          <section className="board" aria-labelledby="bibilhin-head">
            <div className="block__head shop-head">
              <div>
                <h2 id="bibilhin-head">Listahan ng mga bibilhin</h2>
                <p className="note">Tick what you already have or have bought.</p>
              </div>
              <div className="recipe-dialog__actions">
                <ShareButton
                  className="icon-btn"
                  label="Share shopping list"
                  payload={() => ({ title: "Listahan ng mga bibilhin", text: listText() })}
                />
                <button type="button" onClick={copyList} aria-label="Copy shopping list" className="icon-btn">
                  <Copy aria-hidden="true" />
                </button>
              </div>
            </div>

            {sections.map(([category, items]) => (
              <div key={category} className="shop-section">
                <h3 className="shop-section__head">{SECTION_LABELS[category]}</h3>
                <ul className="shop">
                  {items.map((item) => {
                    const isTicked = ticked.includes(item.ingredientId);
                    return (
                      <li key={item.ingredientId} className={isTicked ? "is-checked" : undefined}>
                        <label>
                          <input
                            type="checkbox"
                            checked={isTicked}
                            onChange={() => onToggleTick(item.ingredientId)}
                          />
                          <span className="shop__item">
                            <span className="shop__name">{item.name}</span>
                            <span className="shop__qty">
                              {formatQuantity(item.buy)} {item.unit}
                            </span>
                          </span>
                        </label>
                        <span className="shop__price">₱{item.cost}</span>
                      </li>
                    );
                  })}
                </ul>
              </div>
            ))}

            <dl className="total">
              <dt>Still to buy</dt>
              <dd>₱{stillToBuy.toLocaleString("en-PH")}</dd>
            </dl>
            {ticked.length > 0 && (
              <button type="button" className="link-btn collection__reset" onClick={onClearTicks}>
                Untick all
              </button>
            )}
          </section>
        </div>
      )}
    </section>
  );
}
