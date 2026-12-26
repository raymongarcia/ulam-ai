import type { Recipe } from "./types";
import { builtInCatalogue } from "@/data/catalogue";
import { dishPath } from "./recipePage";
import { copyText } from "./usePersistentState";

export type SharePayload = { title: string; text: string; url?: string };

/** Only built-in dishes have a page of their own; one added in the database opens inside the app. */
export const dishLink = (dishId: string, origin: string) =>
  dishId in builtInCatalogue.dishById ? `${origin}${dishPath(dishId)}` : `${origin}/?ulam=${encodeURIComponent(dishId)}`;

export const dishSharePayload = (dish: Recipe, origin: string): SharePayload => ({
  title: dish.name,
  text: `Anong ulam? ${dish.name}, about ₱${dish.estimatedTotalCost} for ${dish.servings}.`,
  url: dishLink(dish.id, origin),
});

/** Opens the phone's share sheet, or copies the text and link where there is none. */
export async function share(payload: SharePayload): Promise<"shared" | "copied" | "cancelled"> {
  if (typeof navigator.share === "function") {
    try {
      await navigator.share(payload);
      return "shared";
    } catch (error) {
      if (error instanceof DOMException && error.name === "AbortError") return "cancelled";
      // The sheet could not open: fall through to copying.
    }
  }
  await copyText([payload.text, payload.url].filter(Boolean).join("\n"));
  return "copied";
}
