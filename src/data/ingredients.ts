import type { Ingredient } from "@/lib/types";

// Prices are rough planning estimates, not live market data.

// Shown in the Planner's ingredient picker ("What's in your kitchen?").
export const baseIngredients: Ingredient[] = [
  { id: "pork", name: "Pork", category: "Meat", unit: "kg", estimatedPrice: 220, lastUpdated: "2026-11-01", market: "Divisoria" },
  { id: "chicken", name: "Chicken", category: "Meat", unit: "kg", estimatedPrice: 180, lastUpdated: "2026-11-01", market: "Baclaran" },
  { id: "beef", name: "Beef", category: "Meat", unit: "kg", estimatedPrice: 280, lastUpdated: "2026-11-01", market: "Quiapo" },
  { id: "ground-pork", name: "Ground pork", category: "Meat", unit: "kg", estimatedPrice: 220, lastUpdated: "2026-11-01", market: "Talipapa" },
  { id: "ground-beef", name: "Ground beef", category: "Meat", unit: "kg", estimatedPrice: 310, lastUpdated: "2026-11-01", market: "Libis" },
  { id: "hotdog", name: "Hotdog", category: "Meat", unit: "pack", estimatedPrice: 65, lastUpdated: "2026-11-01", market: "Metro Supermarket" },
  { id: "ham", name: "Ham", category: "Meat", unit: "pack", estimatedPrice: 95, lastUpdated: "2026-11-01", market: "SM Hypermarket" },
  { id: "bacon", name: "Bacon", category: "Meat", unit: "pack", estimatedPrice: 120, lastUpdated: "2026-11-01", market: "Talipapa" },
  { id: "tilapia", name: "Tilapia", category: "Seafood", unit: "kg", estimatedPrice: 150, lastUpdated: "2026-11-01", market: "Navotas" },
  { id: "bangus", name: "Bangus", category: "Seafood", unit: "kg", estimatedPrice: 170, lastUpdated: "2026-11-01", market: "Navotas" },
  { id: "galunggong", name: "Galunggong", category: "Seafood", unit: "kg", estimatedPrice: 120, lastUpdated: "2026-11-01", market: "Navotas" },
  { id: "shrimp", name: "Shrimp", category: "Seafood", unit: "kg", estimatedPrice: 260, lastUpdated: "2026-11-01", market: "Navotas" },
  { id: "squid", name: "Squid", category: "Seafood", unit: "kg", estimatedPrice: 220, lastUpdated: "2026-11-01", market: "Navotas" },
  { id: "tuna", name: "Tuna", category: "Seafood", unit: "can", estimatedPrice: 60, lastUpdated: "2026-11-01", market: "Meralco Market" },
  { id: "sardines", name: "Sardines", category: "Seafood", unit: "can", estimatedPrice: 24, lastUpdated: "2026-11-01", market: "Meralco Market" },
  { id: "potato", name: "Potato", category: "Vegetables", unit: "pc", estimatedPrice: 12, lastUpdated: "2026-11-01", market: "Public Market" },
  { id: "carrots", name: "Carrots", category: "Vegetables", unit: "bundle", estimatedPrice: 20, lastUpdated: "2026-11-01", market: "Public Market" },
  { id: "cabbage", name: "Cabbage", category: "Vegetables", unit: "head", estimatedPrice: 35, lastUpdated: "2026-11-01", market: "Public Market" },
  { id: "sayote", name: "Sayote", category: "Vegetables", unit: "pc", estimatedPrice: 25, lastUpdated: "2026-11-01", market: "Public Market" },
  { id: "eggplant", name: "Eggplant", category: "Vegetables", unit: "pc", estimatedPrice: 18, lastUpdated: "2026-11-01", market: "Public Market" },
  { id: "kangkong", name: "Kangkong", category: "Vegetables", unit: "bundle", estimatedPrice: 25, lastUpdated: "2026-11-01", market: "Bayani Market" },
  { id: "pechay", name: "Pechay", category: "Vegetables", unit: "bundle", estimatedPrice: 30, lastUpdated: "2026-11-01", market: "Public Market" },
  { id: "malunggay", name: "Malunggay", category: "Vegetables", unit: "bundle", estimatedPrice: 22, lastUpdated: "2026-11-01", market: "Public Market" },
  { id: "tomato", name: "Tomato", category: "Vegetables", unit: "pc", estimatedPrice: 10, lastUpdated: "2026-11-01", market: "Public Market" },
  { id: "onion", name: "Onion", category: "Vegetables", unit: "pc", estimatedPrice: 8, lastUpdated: "2026-11-01", market: "Public Market" },
  { id: "garlic", name: "Garlic", category: "Vegetables", unit: "head", estimatedPrice: 12, lastUpdated: "2026-11-01", market: "Public Market" },
  { id: "bell-pepper", name: "Bell pepper", category: "Vegetables", unit: "pc", estimatedPrice: 25, lastUpdated: "2026-11-01", market: "SM Hypermarket" },
  { id: "squash", name: "Squash", category: "Vegetables", unit: "pc", estimatedPrice: 28, lastUpdated: "2026-11-01", market: "Public Market" },
  { id: "string-beans", name: "String beans", category: "Vegetables", unit: "bundle", estimatedPrice: 35, lastUpdated: "2026-11-01", market: "Public Market" },
  { id: "egg", name: "Eggs", category: "Other Ingredients", unit: "pc", estimatedPrice: 6, lastUpdated: "2026-11-01", market: "Sari-sari" },
  { id: "tofu", name: "Tofu", category: "Other Ingredients", unit: "block", estimatedPrice: 28, lastUpdated: "2026-11-01", market: "SM Hypermarket" },
  { id: "cheese", name: "Cheese", category: "Other Ingredients", unit: "pack", estimatedPrice: 55, lastUpdated: "2026-11-01", market: "SM Hypermarket" },
  { id: "coconut-milk", name: "Coconut milk", category: "Other Ingredients", unit: "can", estimatedPrice: 35, lastUpdated: "2026-11-01", market: "SM Hypermarket" },
  { id: "soy-sauce", name: "Soy sauce", category: "Other Ingredients", unit: "bottle", estimatedPrice: 30, lastUpdated: "2026-11-01", market: "SM Hypermarket" },
  { id: "vinegar", name: "Vinegar", category: "Other Ingredients", unit: "bottle", estimatedPrice: 22, lastUpdated: "2026-11-01", market: "SM Hypermarket" },
  { id: "fish-sauce", name: "Fish sauce", category: "Other Ingredients", unit: "bottle", estimatedPrice: 34, lastUpdated: "2026-11-01", market: "SM Hypermarket" },
  { id: "oyster-sauce", name: "Oyster sauce", category: "Other Ingredients", unit: "bottle", estimatedPrice: 38, lastUpdated: "2026-11-01", market: "SM Hypermarket" },
  { id: "tomato-sauce", name: "Tomato sauce", category: "Other Ingredients", unit: "bottle", estimatedPrice: 27, lastUpdated: "2026-11-01", market: "SM Hypermarket" },
  { id: "flour", name: "Flour", category: "Other Ingredients", unit: "pack", estimatedPrice: 40, lastUpdated: "2026-11-01", market: "SM Hypermarket" },
  { id: "cornstarch", name: "Cornstarch", category: "Other Ingredients", unit: "pack", estimatedPrice: 28, lastUpdated: "2026-11-01", market: "SM Hypermarket" },
  // Everyday staples added with the swipe feed
  { id: "rice", name: "Rice", category: "Other Ingredients", unit: "kg", estimatedPrice: 50, lastUpdated: "2026-12-01", market: "Public Market" },
  { id: "ginger", name: "Ginger", category: "Vegetables", unit: "pc", estimatedPrice: 10, lastUpdated: "2026-12-01", market: "Public Market" },
  { id: "calamansi", name: "Calamansi", category: "Vegetables", unit: "pack", estimatedPrice: 20, lastUpdated: "2026-12-01", market: "Public Market" },
  { id: "saba", name: "Saba banana", category: "Vegetables", unit: "pc", estimatedPrice: 8, lastUpdated: "2026-12-01", market: "Public Market" },
  { id: "monggo", name: "Monggo (mung beans)", category: "Other Ingredients", unit: "pack", estimatedPrice: 35, lastUpdated: "2026-12-01", market: "Public Market" },
  { id: "bagoong", name: "Bagoong (shrimp paste)", category: "Other Ingredients", unit: "jar", estimatedPrice: 60, lastUpdated: "2026-12-01", market: "Public Market" },
  { id: "sinigang-mix", name: "Sinigang mix", category: "Other Ingredients", unit: "pack", estimatedPrice: 22, lastUpdated: "2026-12-01", market: "Sari-sari" },
  { id: "peanut-butter", name: "Peanut butter", category: "Other Ingredients", unit: "jar", estimatedPrice: 85, lastUpdated: "2026-12-01", market: "SM Hypermarket" },
  { id: "bihon", name: "Bihon noodles", category: "Other Ingredients", unit: "pack", estimatedPrice: 45, lastUpdated: "2026-12-01", market: "Public Market" },
  { id: "siling-haba", name: "Siling haba", category: "Vegetables", unit: "pack", estimatedPrice: 20, lastUpdated: "2026-12-01", market: "Public Market" },
  { id: "siling-labuyo", name: "Siling labuyo", category: "Vegetables", unit: "pack", estimatedPrice: 15, lastUpdated: "2026-12-01", market: "Public Market" },
  { id: "ampalaya", name: "Ampalaya", category: "Vegetables", unit: "pc", estimatedPrice: 30, lastUpdated: "2026-12-01", market: "Public Market" },
  { id: "dried-gabi-leaves", name: "Dried gabi leaves", category: "Vegetables", unit: "pack", estimatedPrice: 60, lastUpdated: "2026-12-01", market: "Public Market" },
  { id: "miki", name: "Miki noodles", category: "Other Ingredients", unit: "pack", estimatedPrice: 45, lastUpdated: "2026-12-01", market: "Public Market" },
  { id: "curry-powder", name: "Curry powder", category: "Other Ingredients", unit: "pack", estimatedPrice: 20, lastUpdated: "2026-12-01", market: "SM Hypermarket" },
  { id: "liver-spread", name: "Liver spread", category: "Other Ingredients", unit: "can", estimatedPrice: 35, lastUpdated: "2026-12-01", market: "Sari-sari" },
  { id: "malagkit", name: "Malagkit (glutinous rice)", category: "Other Ingredients", unit: "kg", estimatedPrice: 80, lastUpdated: "2026-12-01", market: "Public Market" },
  { id: "tablea", name: "Tablea (cacao tablets)", category: "Other Ingredients", unit: "pack", estimatedPrice: 60, lastUpdated: "2026-12-01", market: "Public Market" },
];

// Used only to price holiday dishes; kept out of the ingredient picker.
export const holidayIngredients: Ingredient[] = [
  { id: "hamon", name: "Christmas ham (hamon)", category: "Meat", unit: "kg", estimatedPrice: 550, lastUpdated: "2026-12-01", market: "SM Hypermarket" },
  { id: "pork-belly", name: "Pork belly (liempo)", category: "Meat", unit: "kg", estimatedPrice: 360, lastUpdated: "2026-12-01", market: "Public Market" },
  { id: "spaghetti", name: "Spaghetti pasta", category: "Other Ingredients", unit: "pack", estimatedPrice: 85, lastUpdated: "2026-12-01", market: "SM Hypermarket" },
  { id: "macaroni", name: "Elbow macaroni", category: "Other Ingredients", unit: "pack", estimatedPrice: 75, lastUpdated: "2026-12-01", market: "SM Hypermarket" },
  { id: "pancit-canton", name: "Pancit canton noodles", category: "Other Ingredients", unit: "pack", estimatedPrice: 70, lastUpdated: "2026-12-01", market: "Public Market" },
  { id: "lumpia-wrapper", name: "Lumpia wrapper", category: "Other Ingredients", unit: "pack", estimatedPrice: 45, lastUpdated: "2026-12-01", market: "Public Market" },
  { id: "all-purpose-cream", name: "All-purpose cream", category: "Other Ingredients", unit: "pack", estimatedPrice: 65, lastUpdated: "2026-12-01", market: "SM Hypermarket" },
  { id: "condensed-milk", name: "Condensed milk", category: "Other Ingredients", unit: "can", estimatedPrice: 60, lastUpdated: "2026-12-01", market: "SM Hypermarket" },
  { id: "evaporated-milk", name: "Evaporated milk", category: "Other Ingredients", unit: "can", estimatedPrice: 38, lastUpdated: "2026-12-01", market: "SM Hypermarket" },
  { id: "fruit-cocktail", name: "Fruit cocktail", category: "Other Ingredients", unit: "can", estimatedPrice: 120, lastUpdated: "2026-12-01", market: "SM Hypermarket" },
  { id: "pineapple-juice", name: "Pineapple juice", category: "Other Ingredients", unit: "can", estimatedPrice: 45, lastUpdated: "2026-12-01", market: "SM Hypermarket" },
  { id: "brown-sugar", name: "Brown sugar", category: "Other Ingredients", unit: "pack", estimatedPrice: 40, lastUpdated: "2026-12-01", market: "Public Market" },
  { id: "mayonnaise", name: "Mayonnaise", category: "Other Ingredients", unit: "jar", estimatedPrice: 95, lastUpdated: "2026-12-01", market: "SM Hypermarket" },
];

export const allIngredients: Ingredient[] = [...baseIngredients, ...holidayIngredients];

export const ingredientById: Record<string, Ingredient> = Object.fromEntries(
  allIngredients.map((ingredient) => [ingredient.id, ingredient]),
);
