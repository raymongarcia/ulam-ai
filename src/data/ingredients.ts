import type { Ingredient } from "@/lib/types";

// Planning prices, not live market data. `market` says where each one comes from:
// averages of Department of Agriculture price monitoring, or "Estimate" when there is no source.
// Prices per piece, head or bundle are worked out from the price per kilo with an assumed weight:
// potato 150 g, onion 80 g, tomato 80 g, garlic head 40 g, ginger 60 g, eggplant 120 g, ampalaya 200 g,
// bell pepper 80 g, sayote 300 g, cabbage 700 g, carrots, sitaw and pechay 250 g a bundle, siling labuyo 50 g a pack.

// Shown in the Planner's ingredient picker ("What's in your kitchen?").
export const baseIngredients: Ingredient[] = [
  { id: "pork", name: "Pork", category: "Meat", unit: "kg", estimatedPrice: 317, lastUpdated: "2026-12-20", market: "Metro Manila, kasim" },
  { id: "chicken", name: "Chicken", category: "Meat", unit: "kg", estimatedPrice: 206, lastUpdated: "2026-12-02", market: "Metro Manila average" },
  { id: "beef", name: "Beef", category: "Meat", unit: "kg", estimatedPrice: 445, lastUpdated: "2026-12-02", market: "Metro Manila average" },
  { id: "ground-pork", name: "Ground pork", category: "Meat", unit: "kg", estimatedPrice: 317, lastUpdated: "2026-12-26", market: "Estimate" },
  { id: "ground-beef", name: "Ground beef", category: "Meat", unit: "kg", estimatedPrice: 445, lastUpdated: "2026-12-26", market: "Estimate" },
  { id: "hotdog", name: "Hotdog", category: "Meat", unit: "pack", estimatedPrice: 65, lastUpdated: "2026-11-01", market: "Estimate" },
  { id: "ham", name: "Ham", category: "Meat", unit: "pack", estimatedPrice: 95, lastUpdated: "2026-11-01", market: "Estimate" },
  { id: "bacon", name: "Bacon", category: "Meat", unit: "pack", estimatedPrice: 120, lastUpdated: "2026-11-01", market: "Estimate" },
  { id: "tilapia", name: "Tilapia", category: "Seafood", unit: "kg", estimatedPrice: 171, lastUpdated: "2026-12-02", market: "National average" },
  { id: "bangus", name: "Bangus", category: "Seafood", unit: "kg", estimatedPrice: 244, lastUpdated: "2026-12-02", market: "Metro Manila average" },
  { id: "galunggong", name: "Galunggong", category: "Seafood", unit: "kg", estimatedPrice: 301, lastUpdated: "2026-12-02", market: "Metro Manila average" },
  { id: "shrimp", name: "Shrimp", category: "Seafood", unit: "kg", estimatedPrice: 540, lastUpdated: "2026-12-06", market: "Middle of the DA holiday range" },
  { id: "squid", name: "Squid", category: "Seafood", unit: "kg", estimatedPrice: 220, lastUpdated: "2026-11-01", market: "Estimate" },
  { id: "tuna", name: "Tuna", category: "Seafood", unit: "can", estimatedPrice: 60, lastUpdated: "2026-11-01", market: "Estimate" },
  { id: "sardines", name: "Sardines", category: "Seafood", unit: "can", estimatedPrice: 24, lastUpdated: "2026-11-01", market: "Estimate" },
  { id: "potato", name: "Potato", category: "Vegetables", unit: "pc", estimatedPrice: 26, lastUpdated: "2026-12-02", market: "Metro Manila average" },
  { id: "carrots", name: "Carrots", category: "Vegetables", unit: "bundle", estimatedPrice: 32, lastUpdated: "2026-12-02", market: "National average" },
  { id: "cabbage", name: "Cabbage", category: "Vegetables", unit: "head", estimatedPrice: 72, lastUpdated: "2026-12-02", market: "National average" },
  { id: "sayote", name: "Sayote", category: "Vegetables", unit: "pc", estimatedPrice: 14, lastUpdated: "2026-12-02", market: "National average" },
  { id: "eggplant", name: "Eggplant", category: "Vegetables", unit: "pc", estimatedPrice: 10, lastUpdated: "2026-12-02", market: "National average" },
  { id: "kangkong", name: "Kangkong", category: "Vegetables", unit: "bundle", estimatedPrice: 25, lastUpdated: "2026-11-01", market: "Estimate" },
  { id: "pechay", name: "Pechay", category: "Vegetables", unit: "bundle", estimatedPrice: 21, lastUpdated: "2026-12-02", market: "National average" },
  { id: "malunggay", name: "Malunggay", category: "Vegetables", unit: "bundle", estimatedPrice: 22, lastUpdated: "2026-11-01", market: "Estimate" },
  { id: "tomato", name: "Tomato", category: "Vegetables", unit: "pc", estimatedPrice: 7, lastUpdated: "2026-12-02", market: "National average" },
  { id: "onion", name: "Onion", category: "Vegetables", unit: "pc", estimatedPrice: 11, lastUpdated: "2026-12-02", market: "National average" },
  { id: "garlic", name: "Garlic", category: "Vegetables", unit: "head", estimatedPrice: 6, lastUpdated: "2026-12-02", market: "Metro Manila average" },
  { id: "bell-pepper", name: "Bell pepper", category: "Vegetables", unit: "pc", estimatedPrice: 20, lastUpdated: "2026-12-02", market: "National average" },
  { id: "squash", name: "Squash", category: "Vegetables", unit: "pc", estimatedPrice: 28, lastUpdated: "2026-11-01", market: "Estimate" },
  { id: "string-beans", name: "String beans", category: "Vegetables", unit: "bundle", estimatedPrice: 31, lastUpdated: "2026-12-02", market: "Metro Manila average" },
  { id: "egg", name: "Eggs", category: "Other Ingredients", unit: "pc", estimatedPrice: 8, lastUpdated: "2026-12-02", market: "National average" },
  { id: "tofu", name: "Tofu", category: "Other Ingredients", unit: "block", estimatedPrice: 28, lastUpdated: "2026-11-01", market: "Estimate" },
  { id: "cheese", name: "Cheese", category: "Other Ingredients", unit: "pack", estimatedPrice: 55, lastUpdated: "2026-11-01", market: "Estimate" },
  { id: "coconut-milk", name: "Coconut milk", category: "Other Ingredients", unit: "can", estimatedPrice: 35, lastUpdated: "2026-11-01", market: "Estimate" },
  { id: "soy-sauce", name: "Soy sauce", category: "Other Ingredients", unit: "bottle", estimatedPrice: 30, lastUpdated: "2026-11-01", market: "Estimate" },
  { id: "vinegar", name: "Vinegar", category: "Other Ingredients", unit: "bottle", estimatedPrice: 22, lastUpdated: "2026-11-01", market: "Estimate" },
  { id: "fish-sauce", name: "Fish sauce", category: "Other Ingredients", unit: "bottle", estimatedPrice: 34, lastUpdated: "2026-11-01", market: "Estimate" },
  { id: "oyster-sauce", name: "Oyster sauce", category: "Other Ingredients", unit: "bottle", estimatedPrice: 38, lastUpdated: "2026-11-01", market: "Estimate" },
  { id: "tomato-sauce", name: "Tomato sauce", category: "Other Ingredients", unit: "bottle", estimatedPrice: 27, lastUpdated: "2026-11-01", market: "Estimate" },
  { id: "flour", name: "Flour", category: "Other Ingredients", unit: "pack", estimatedPrice: 40, lastUpdated: "2026-11-01", market: "Estimate" },
  { id: "cornstarch", name: "Cornstarch", category: "Other Ingredients", unit: "pack", estimatedPrice: 28, lastUpdated: "2026-11-01", market: "Estimate" },
  // Everyday staples added with the swipe feed
  { id: "rice", name: "Rice", category: "Other Ingredients", unit: "kg", estimatedPrice: 50, lastUpdated: "2026-12-01", market: "Estimate" },
  { id: "ginger", name: "Ginger", category: "Vegetables", unit: "pc", estimatedPrice: 12, lastUpdated: "2026-12-02", market: "Metro Manila average" },
  { id: "calamansi", name: "Calamansi", category: "Vegetables", unit: "pack", estimatedPrice: 20, lastUpdated: "2026-12-01", market: "Estimate" },
  { id: "saba", name: "Saba banana", category: "Vegetables", unit: "pc", estimatedPrice: 8, lastUpdated: "2026-12-01", market: "Estimate" },
  { id: "monggo", name: "Monggo (mung beans)", category: "Other Ingredients", unit: "pack", estimatedPrice: 35, lastUpdated: "2026-12-01", market: "Estimate" },
  { id: "bagoong", name: "Bagoong (shrimp paste)", category: "Other Ingredients", unit: "jar", estimatedPrice: 60, lastUpdated: "2026-12-01", market: "Estimate" },
  { id: "sinigang-mix", name: "Sinigang mix", category: "Other Ingredients", unit: "pack", estimatedPrice: 22, lastUpdated: "2026-12-01", market: "Estimate" },
  { id: "peanut-butter", name: "Peanut butter", category: "Other Ingredients", unit: "jar", estimatedPrice: 85, lastUpdated: "2026-12-01", market: "Estimate" },
  { id: "bihon", name: "Bihon noodles", category: "Other Ingredients", unit: "pack", estimatedPrice: 45, lastUpdated: "2026-12-01", market: "Estimate" },
  { id: "siling-haba", name: "Siling haba", category: "Vegetables", unit: "pack", estimatedPrice: 20, lastUpdated: "2026-12-01", market: "Estimate" },
  { id: "siling-labuyo", name: "Siling labuyo", category: "Vegetables", unit: "pack", estimatedPrice: 16, lastUpdated: "2026-12-02", market: "Metro Manila average" },
  { id: "ampalaya", name: "Ampalaya", category: "Vegetables", unit: "pc", estimatedPrice: 23, lastUpdated: "2026-12-02", market: "Metro Manila average" },
  { id: "dried-gabi-leaves", name: "Dried gabi leaves", category: "Vegetables", unit: "pack", estimatedPrice: 60, lastUpdated: "2026-12-01", market: "Estimate" },
  { id: "miki", name: "Miki noodles", category: "Other Ingredients", unit: "pack", estimatedPrice: 45, lastUpdated: "2026-12-01", market: "Estimate" },
  { id: "curry-powder", name: "Curry powder", category: "Other Ingredients", unit: "pack", estimatedPrice: 20, lastUpdated: "2026-12-01", market: "Estimate" },
  { id: "liver-spread", name: "Liver spread", category: "Other Ingredients", unit: "can", estimatedPrice: 35, lastUpdated: "2026-12-01", market: "Estimate" },
  { id: "malagkit", name: "Malagkit (glutinous rice)", category: "Other Ingredients", unit: "kg", estimatedPrice: 80, lastUpdated: "2026-12-01", market: "Estimate" },
  { id: "tablea", name: "Tablea (cacao tablets)", category: "Other Ingredients", unit: "pack", estimatedPrice: 60, lastUpdated: "2026-12-01", market: "Estimate" },
];

// Used only to price holiday dishes; kept out of the ingredient picker.
export const holidayIngredients: Ingredient[] = [
  { id: "hamon", name: "Christmas ham (hamon)", category: "Meat", unit: "kg", estimatedPrice: 550, lastUpdated: "2026-12-01", market: "Estimate" },
  { id: "pork-belly", name: "Pork belly (liempo)", category: "Meat", unit: "kg", estimatedPrice: 371, lastUpdated: "2026-12-20", market: "Metro Manila, liempo" },
  { id: "spaghetti", name: "Spaghetti pasta", category: "Other Ingredients", unit: "pack", estimatedPrice: 85, lastUpdated: "2026-12-01", market: "Estimate" },
  { id: "macaroni", name: "Elbow macaroni", category: "Other Ingredients", unit: "pack", estimatedPrice: 75, lastUpdated: "2026-12-01", market: "Estimate" },
  { id: "pancit-canton", name: "Pancit canton noodles", category: "Other Ingredients", unit: "pack", estimatedPrice: 70, lastUpdated: "2026-12-01", market: "Estimate" },
  { id: "lumpia-wrapper", name: "Lumpia wrapper", category: "Other Ingredients", unit: "pack", estimatedPrice: 45, lastUpdated: "2026-12-01", market: "Estimate" },
  { id: "all-purpose-cream", name: "All-purpose cream", category: "Other Ingredients", unit: "pack", estimatedPrice: 65, lastUpdated: "2026-12-01", market: "Estimate" },
  { id: "condensed-milk", name: "Condensed milk", category: "Other Ingredients", unit: "can", estimatedPrice: 60, lastUpdated: "2026-12-01", market: "Estimate" },
  { id: "evaporated-milk", name: "Evaporated milk", category: "Other Ingredients", unit: "can", estimatedPrice: 38, lastUpdated: "2026-12-01", market: "Estimate" },
  { id: "fruit-cocktail", name: "Fruit cocktail", category: "Other Ingredients", unit: "can", estimatedPrice: 120, lastUpdated: "2026-12-01", market: "Estimate" },
  { id: "pineapple-juice", name: "Pineapple juice", category: "Other Ingredients", unit: "can", estimatedPrice: 45, lastUpdated: "2026-12-01", market: "Estimate" },
  { id: "brown-sugar", name: "Brown sugar", category: "Other Ingredients", unit: "pack", estimatedPrice: 40, lastUpdated: "2026-12-01", market: "Estimate" },
  { id: "mayonnaise", name: "Mayonnaise", category: "Other Ingredients", unit: "jar", estimatedPrice: 95, lastUpdated: "2026-12-01", market: "Estimate" },
];

export const allIngredients: Ingredient[] = [...baseIngredients, ...holidayIngredients];

export const ingredientById: Record<string, Ingredient> = Object.fromEntries(
  allIngredients.map((ingredient) => [ingredient.id, ingredient]),
);
