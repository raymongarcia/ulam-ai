import { createClient } from "@supabase/supabase-js";
import type { Catalogue } from "../catalogue";
import { rowsToCatalogue } from "./rows";

// Written out in full so Next.js inlines them into the browser bundle at build time.
const url = process.env.NEXT_PUBLIC_SUPABASE_URL;
const anonKey = process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY;

const LOAD_TIMEOUT_MS = 8000;

export const isDatabaseConfigured = Boolean(url && anonKey);

/**
 * Reads the whole catalogue from Supabase with the public (anon) key; the
 * tables are read-only to it. Throws if any table cannot be read.
 */
export async function loadCatalogueFromDatabase(): Promise<Catalogue> {
  if (!url || !anonKey) throw new Error("Supabase is not configured");
  const supabase = createClient(url, anonKey, { auth: { persistSession: false } });

  // Supabase returns at most 1,000 rows per request by default; the catalogue
  // is well under that (about 350 dish-ingredient rows).
  // No retries (they back off for up to 7 s) and a time limit: if the database
  // is slow or down, the app falls back to the built-in dishes quickly.
  const signal = AbortSignal.timeout(LOAD_TIMEOUT_MS);
  const readTable = (table: string) =>
    supabase.from(table).select("*").retry(false).abortSignal(signal);
  const [ingredients, prices, dishes, dishIngredients, dishTags] = await Promise.all([
    readTable("ingredients"),
    readTable("current_prices"),
    readTable("dishes"),
    readTable("dish_ingredients"),
    readTable("dish_tags"),
  ]);
  for (const result of [ingredients, prices, dishes, dishIngredients, dishTags]) {
    if (result.error) throw new Error(result.error.message);
  }

  return rowsToCatalogue({
    ingredients: ingredients.data ?? [],
    prices: prices.data ?? [],
    dishes: dishes.data ?? [],
    dishIngredients: dishIngredients.data ?? [],
    dishTags: dishTags.data ?? [],
  });
}
