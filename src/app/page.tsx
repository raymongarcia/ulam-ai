"use client";

import { useEffect, useMemo, useState } from "react";
import { ChefHat, Copy, Heart, Printer, Search, Wallet } from "lucide-react";

type IngredientCategory =
  | "Meat"
  | "Seafood"
  | "Vegetables"
  | "Other Ingredients";

type MealType = "Breakfast" | "Lunch" | "Dinner" | "Merienda";
type Difficulty = "Easy" | "Moderate" | "Advanced";
type SortMode = "lowest-price" | "highest-match" | "fastest-cook";

type Ingredient = {
  id: string;
  name: string;
  category: IngredientCategory;
  unit: string;
  estimatedPrice: number;
  lastUpdated: string;
  market: string;
};

type RecipeIngredient = {
  ingredientId: string;
  quantity: number;
  unit: string;
};

type Recipe = {
  id: string;
  name: string;
  description: string;
  image: string;
  meal: MealType;
  servings: number;
  prepMinutes: number;
  cookMinutes: number;
  difficulty: Difficulty;
  estimatedTotalCost: number;
  ingredients: RecipeIngredient[];
  steps: string[];
  tips: string[];
};

const budgetOptions = [50, 100, 150, 200, 300, 500];
const mealOptions: MealType[] = ["Breakfast", "Lunch", "Dinner", "Merienda"];
const difficultyOptions: Difficulty[] = ["Easy", "Moderate", "Advanced"];
const sortOptions: { value: SortMode; label: string }[] = [
  { value: "lowest-price", label: "Lowest price" },
  { value: "highest-match", label: "Highest ingredient match" },
  { value: "fastest-cook", label: "Fastest cooking time" },
];

const baseIngredients: Ingredient[] = [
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
];

const recipes: Recipe[] = [
  {
    id: "chicken-adobo",
    name: "Chicken Adobo",
    description: "Tender chicken simmered in soy sauce, vinegar, garlic, and bay leaves.",
    image: "https://images.unsplash.com/photo-1604908176997-125f25cc6f3d?auto=format&fit=crop&w=900&q=80",
    meal: "Lunch",
    servings: 4,
    prepMinutes: 15,
    cookMinutes: 30,
    difficulty: "Easy",
    estimatedTotalCost: 240,
    ingredients: [
      { ingredientId: "chicken", quantity: 1, unit: "kg" },
      { ingredientId: "soy-sauce", quantity: 3, unit: "tbsp" },
      { ingredientId: "vinegar", quantity: 3, unit: "tbsp" },
      { ingredientId: "garlic", quantity: 5, unit: "cloves" },
      { ingredientId: "onion", quantity: 1, unit: "pc" },
      { ingredientId: "water", quantity: 1, unit: "cup" },
    ],
    steps: [
      "Marinate chicken with soy sauce, vinegar, and crushed garlic.",
      "Heat oil and brown the chicken lightly on both sides.",
      "Add onion and remaining marinade to the pan.",
      "Simmer until the sauce reduces and chicken is tender.",
      "Serve hot with steamed rice.",
    ],
    tips: [
      "Add bay leaves for a richer adobo aroma.",
      "Balance the vinegar with a pinch of sugar if needed.",
    ],
  },
  {
    id: "ginisang-sardinas",
    name: "Ginisang Sardinas",
    description: "A quick, protein-packed, affordable dish made with sardines and vegetables.",
    image: "https://images.unsplash.com/photo-1547592180-85f173990554?auto=format&fit=crop&w=900&q=80",
    meal: "Dinner",
    servings: 3,
    prepMinutes: 10,
    cookMinutes: 15,
    difficulty: "Easy",
    estimatedTotalCost: 110,
    ingredients: [
      { ingredientId: "sardines", quantity: 2, unit: "cans" },
      { ingredientId: "tomato", quantity: 2, unit: "pcs" },
      { ingredientId: "onion", quantity: 1, unit: "pc" },
      { ingredientId: "garlic", quantity: 3, unit: "cloves" },
      { ingredientId: "bell-pepper", quantity: 1, unit: "pc" },
    ],
    steps: [
      "Sauté garlic and onion until fragrant.",
      "Add tomatoes and bell pepper until soft.",
      "Add sardines and simmer gently.",
      "Season with salt, pepper, and a splash of soy sauce.",
      "Serve with rice.",
    ],
    tips: [
      "Use a little vinegar for extra tang.",
      "Great with fried egg if you need a fuller meal.",
    ],
  },
  {
    id: "tortang-talong",
    name: "Tortang Talong",
    description: "Grilled eggplant topped with egg and pan-fried until golden and savory.",
    image: "https://images.unsplash.com/photo-1517248135467-4c7edcad34c4?auto=format&fit=crop&w=900&q=80",
    meal: "Breakfast",
    servings: 2,
    prepMinutes: 15,
    cookMinutes: 20,
    difficulty: "Easy",
    estimatedTotalCost: 95,
    ingredients: [
      { ingredientId: "eggplant", quantity: 2, unit: "pcs" },
      { ingredientId: "egg", quantity: 3, unit: "pcs" },
      { ingredientId: "onion", quantity: 1, unit: "pc" },
      { ingredientId: "garlic", quantity: 2, unit: "cloves" },
      { ingredientId: "flour", quantity: 1, unit: "tbsp" },
    ],
    steps: [
      "Roast eggplant until soft and charred.",
      "Peel and mash the roasted eggplant.",
      "Mix with beaten egg, onion, garlic, and flour.",
      "Pan-fry until golden on both sides.",
      "Serve with vinegar or tomato sauce.",
    ],
    tips: [
      "Add minced pork if you have extra budget.",
      "Use a non-stick pan to keep the omelet tender.",
    ],
  },
  {
    id: "tokwa-sisig",
    name: "Tokwa with Soy Garlic Sauce",
    description: "Crispy tofu with a garlicky soy glaze that is easy on the budget and palate.",
    image: "https://images.unsplash.com/photo-1559847844-5315695dadae?auto=format&fit=crop&w=900&q=80",
    meal: "Dinner",
    servings: 3,
    prepMinutes: 15,
    cookMinutes: 25,
    difficulty: "Moderate",
    estimatedTotalCost: 150,
    ingredients: [
      { ingredientId: "tofu", quantity: 2, unit: "blocks" },
      { ingredientId: "soy-sauce", quantity: 2, unit: "tbsp" },
      { ingredientId: "garlic", quantity: 4, unit: "cloves" },
      { ingredientId: "onion", quantity: 1, unit: "pc" },
      { ingredientId: "vinegar", quantity: 1, unit: "tbsp" },
    ],
    steps: [
      "Press tofu and cube it before frying.",
      "Brown tofu in a shallow pan until crisp.",
      "Sauté garlic and onion until fragrant.",
      "Add soy sauce and vinegar, then toss in the tofu.",
      "Serve with chili or steamed rice.",
    ],
    tips: [
      "A sprinkle of pepper adds a nice warm finish.",
      "Add sliced mushrooms if you have them on hand.",
    ],
  },
  {
    id: "ginataang-kalabasa",
    name: "Ginataang Kalabasa with Shrimp",
    description: "A creamy coconut dish with squash, shrimp, and leafy greens.",
    image: "https://images.unsplash.com/photo-1544025162-d76694265947?auto=format&fit=crop&w=900&q=80",
    meal: "Lunch",
    servings: 4,
    prepMinutes: 20,
    cookMinutes: 25,
    difficulty: "Moderate",
    estimatedTotalCost: 260,
    ingredients: [
      { ingredientId: "squash", quantity: 1, unit: "pc" },
      { ingredientId: "shrimp", quantity: 0.5, unit: "kg" },
      { ingredientId: "coconut-milk", quantity: 1, unit: "can" },
      { ingredientId: "garlic", quantity: 4, unit: "cloves" },
      { ingredientId: "onion", quantity: 1, unit: "pc" },
    ],
    steps: [
      "Sauté garlic and onion until aromatic.",
      "Add squash and cook until lightly softened.",
      "Pour in coconut milk and simmer gently.",
      "Add shrimp and continue cooking until pink.",
      "Season and serve with rice.",
    ],
    tips: [
      "Try adding malunggay for extra nutrition.",
      "Use a bit of fish sauce to deepen the savory notes.",
    ],
  },
];

const safeCopy = (value: string) =>
  typeof navigator !== "undefined" && navigator.clipboard
    ? navigator.clipboard.writeText(value)
    : Promise.resolve();

export default function Home() {
  const [ingredients, setIngredients] = useState<Ingredient[]>(baseIngredients);
  const [selectedIngredientIds, setSelectedIngredientIds] = useState<string[]>(() => {
    if (typeof window === "undefined") {
      return ["onion", "garlic", "tomato", "egg", "sardines"];
    }

    try {
      const saved = window.localStorage.getItem("ulam-selected-ingredients");
      if (!saved) {
        return ["onion", "garlic", "tomato", "egg", "sardines"];
      }
      const parsed = JSON.parse(saved) as string[];
      return Array.isArray(parsed) && parsed.length > 0 ? parsed : ["onion", "garlic", "tomato", "egg", "sardines"];
    } catch {
      return ["onion", "garlic", "tomato", "egg", "sardines"];
    }
  });
  const [inventory, setInventory] = useState<Record<string, number>>({
    onion: 2,
    garlic: 3,
    tomato: 2,
    egg: 6,
    sardines: 2,
  });
  const [searchTerm, setSearchTerm] = useState("");
  const [customIngredientName, setCustomIngredientName] = useState("");
  const [customIngredientCategory, setCustomIngredientCategory] =
    useState<IngredientCategory>("Other Ingredients");
  const [budget, setBudget] = useState<number>(() => {
    if (typeof window === "undefined") return 150;
    const saved = window.localStorage.getItem("ulam-budget");
    if (!saved) return 150;
    const parsed = Number.parseInt(saved, 10);
    return Number.isNaN(parsed) ? 150 : parsed;
  });
  const [customBudget, setCustomBudget] = useState("");
  const [servings, setServings] = useState(3);
  const [meal, setMeal] = useState<MealType>("Lunch");
  const [prepTimeLimit, setPrepTimeLimit] = useState(45);
  const [difficulty, setDifficulty] = useState<Difficulty>("Moderate");
  const [sortMode, setSortMode] = useState<SortMode>("highest-match");
  const [selectedRecipeId, setSelectedRecipeId] = useState("chicken-adobo");
  const [favorites, setFavorites] = useState<string[]>(() => {
    if (typeof window === "undefined") return [];
    try {
      const saved = window.localStorage.getItem("ulam-favorites");
      return saved ? JSON.parse(saved) : [];
    } catch {
      return [];
    }
  });
  const [cookingHistory, setCookingHistory] = useState<string[]>(() => {
    if (typeof window === "undefined") return [];
    try {
      const saved = window.localStorage.getItem("ulam-history");
      return saved ? JSON.parse(saved) : [];
    } catch {
      return [];
    }
  });
  const [checkedItems, setCheckedItems] = useState<Record<string, boolean>>({});

  useEffect(() => {
    window.localStorage.setItem("ulam-favorites", JSON.stringify(favorites));
  }, [favorites]);

  useEffect(() => {
    window.localStorage.setItem("ulam-history", JSON.stringify(cookingHistory));
  }, [cookingHistory]);

  useEffect(() => {
    window.localStorage.setItem("ulam-budget", String(budget));
  }, [budget]);

  useEffect(() => {
    window.localStorage.setItem(
      "ulam-selected-ingredients",
      JSON.stringify(selectedIngredientIds),
    );
  }, [selectedIngredientIds]);

  const ingredientMap = useMemo(
    () => Object.fromEntries(ingredients.map((ingredient) => [ingredient.id, ingredient])),
    [ingredients],
  );

  const filteredIngredients = useMemo(() => {
    const query = searchTerm.trim().toLowerCase();
    return ingredients.filter((ingredient) => {
      const matchesQuery =
        query.length === 0 ||
        ingredient.name.toLowerCase().includes(query) ||
        ingredient.category.toLowerCase().includes(query);
      return matchesQuery;
    });
  }, [ingredients, searchTerm]);

  const toggleIngredient = (ingredientId: string) => {
    setSelectedIngredientIds((current) =>
      current.includes(ingredientId)
        ? current.filter((id) => id !== ingredientId)
        : [...current, ingredientId],
    );
  };

  const handleSelectCategory = (category: IngredientCategory, mode: "all" | "clear") => {
    const categoryIds = ingredients
      .filter((ingredient) => ingredient.category === category)
      .map((ingredient) => ingredient.id);

    setSelectedIngredientIds((current) => {
      const next = new Set(current);
      if (mode === "all") {
        categoryIds.forEach((id) => next.add(id));
      } else {
        categoryIds.forEach((id) => next.delete(id));
      }
      return Array.from(next);
    });
  };

  const addCustomIngredient = () => {
    const value = customIngredientName.trim();
    if (!value) return;

    const nextId = value.toLowerCase().replace(/[^a-z0-9]+/g, "-");
    const alreadyExists = ingredients.some((ingredient) => ingredient.id === nextId);
    if (alreadyExists) {
      setSelectedIngredientIds((current) =>
        current.includes(nextId) ? current : [...current, nextId],
      );
      setCustomIngredientName("");
      return;
    }

    const customIngredient: Ingredient = {
      id: nextId,
      name: value,
      category: customIngredientCategory,
      unit: "pc",
      estimatedPrice: 30,
      lastUpdated: "2026-11-11",
      market: "User-added",
    };

    setIngredients((current) => [...current, customIngredient]);
    setSelectedIngredientIds((current) => [...current, customIngredient.id]);
    setCustomIngredientName("");
  };

  const recommendationResults = useMemo(() => {
    const selectedSet = new Set(selectedIngredientIds);

    return [...recipes]
      .map((recipe) => {
        const ownedIngredients = recipe.ingredients.filter((item) => selectedSet.has(item.ingredientId));
        const missingIngredients = recipe.ingredients.filter((item) => !selectedSet.has(item.ingredientId));
        const matchPercentage = Math.round(
          (ownedIngredients.length / recipe.ingredients.length) * 100,
        );
        const additionalCost = missingIngredients.reduce((total, item) => {
          const ingredient = ingredientMap[item.ingredientId];
          const price = ingredient?.estimatedPrice ?? 0;
          return total + Math.max(price * item.quantity, 0);
        }, 0);
        const totalCost = recipe.estimatedTotalCost;
        const fitsBudget = totalCost <= budget;
        const worksForTime = recipe.prepMinutes + recipe.cookMinutes <= prepTimeLimit;
        const difficultyEnough =
          (difficulty === "Easy" && recipe.difficulty === "Easy") ||
          (difficulty === "Moderate" && recipe.difficulty !== "Advanced") ||
          (difficulty === "Advanced" && recipe.difficulty !== "Easy");

        const score =
          matchPercentage * 2 +
          (fitsBudget ? 18 : 0) +
          (worksForTime ? 10 : 0) +
          (difficultyEnough ? 8 : 0) -
          Math.min(totalCost / 10, 40);

        return {
          ...recipe,
          ownedIngredients,
          missingIngredients,
          matchPercentage,
          additionalCost,
          fitsBudget,
          worksForTime,
          difficultyEnough,
          score,
        };
      })
      .sort((a, b) => {
        if (sortMode === "lowest-price") {
          return a.estimatedTotalCost - b.estimatedTotalCost;
        }
        if (sortMode === "fastest-cook") {
          return a.cookMinutes + a.prepMinutes - (b.cookMinutes + b.prepMinutes);
        }
        return b.matchPercentage - a.matchPercentage || a.estimatedTotalCost - b.estimatedTotalCost;
      });
  }, [budget, difficulty, ingredientMap, prepTimeLimit, selectedIngredientIds, sortMode]);

  const isCustomBudgetMode = customBudget.trim() !== "";
  const activeBudget = isCustomBudgetMode ? Number.parseInt(customBudget, 10) || 0 : budget;

  const selectedRecipe =
    recipes.find((recipe) => recipe.id === selectedRecipeId) ?? recommendationResults[0] ?? recipes[0];

  const shoppingList = selectedRecipe.ingredients.filter((item) => {
    const neededCount = inventory[item.ingredientId] ?? 0;
    return neededCount < item.quantity;
  });

  const remainingShoppingCost = shoppingList.reduce((total, item) => {
    const ingredient = ingredientMap[item.ingredientId];
    const estimatedPrice = ingredient?.estimatedPrice ?? 0;
    const neededQuantity = Math.max(item.quantity - (inventory[item.ingredientId] ?? 0), 0);
    return total + estimatedPrice * neededQuantity;
  }, 0);

  const toggleFavorite = (recipeId: string) => {
    setFavorites((current) =>
      current.includes(recipeId)
        ? current.filter((id) => id !== recipeId)
        : [...current, recipeId],
    );
  };

  const handleRecipeSelect = (recipeId: string) => {
    setSelectedRecipeId(recipeId);
    setCookingHistory((current) => [recipeId, ...current.filter((id) => id !== recipeId)].slice(0, 5));
  };

  const copyShoppingList = async () => {
    const lines = shoppingList.map((item) => {
      const ingredient = ingredientMap[item.ingredientId];
      return `${ingredient?.name ?? item.ingredientId}: ${item.quantity} ${item.unit}`;
    });
    await safeCopy(["Anong Ulam? shopping list", ...lines].join("\n"));
  };

  const totalSelected = selectedIngredientIds.length;

  return (
    <div className="app">
      <header className="topbar">
        <div className="container topbar__inner">
          <div className="brand">
            <ChefHat className="brand__icon" aria-hidden="true" />
            <div>
              <h1 className="wordmark">Anong Ulam?</h1>
              <p className="tagline">Filipino meal planner</p>
            </div>
          </div>
          <dl className="tallies" role="status" aria-live="polite">
            <div>
              <dt>Ingredients selected</dt>
              <dd>{totalSelected}</dd>
            </div>
            <div>
              <dt>Budget</dt>
              <dd>₱{budget}</dd>
            </div>
            <div>
              <dt>Servings</dt>
              <dd>{servings}</dd>
            </div>
          </dl>
        </div>
      </header>

      <main className="container">
        <div className="workbench">
          <div className="stack">
            <section className="block" aria-labelledby="kitchen-head">
              <div className="block__head">
                <h2 id="kitchen-head">What&apos;s in your kitchen?</h2>
                <button
                  type="button"
                  onClick={() => setSelectedIngredientIds([])}
                  className="btn btn--frame"
                >
                  Clear all
                </button>
              </div>

              <label className="search">
                <span className="visually-hidden">Search ingredients</span>
                <Search aria-hidden="true" />
                <input
                  type="search"
                  value={searchTerm}
                  onChange={(event) => setSearchTerm(event.target.value)}
                  placeholder="Search ingredients"
                  className="input"
                />
              </label>

              {(["Meat", "Seafood", "Vegetables", "Other Ingredients"] as IngredientCategory[]).map((category) => {
                const categoryItems = filteredIngredients.filter((ingredient) => ingredient.category === category);
                if (categoryItems.length === 0) return null;

                return (
                  <div key={category} className="category">
                    <div className="category__head">
                      <h3>{category}</h3>
                      <div className="category__actions">
                        <button
                          type="button"
                          onClick={() => handleSelectCategory(category, "all")}
                          className="link-btn"
                        >
                          Select all
                        </button>
                        <button
                          type="button"
                          onClick={() => handleSelectCategory(category, "clear")}
                          className="link-btn"
                        >
                          Clear
                        </button>
                      </div>
                    </div>

                    <div className="ing-grid">
                      {categoryItems.map((ingredient) => {
                        const isSelected = selectedIngredientIds.includes(ingredient.id);
                        const stock = inventory[ingredient.id] ?? 0;

                        return (
                          <div
                            key={ingredient.id}
                            className={`ing${isSelected ? " is-selected" : ""}`}
                          >
                            <button
                              type="button"
                              onClick={() => toggleIngredient(ingredient.id)}
                              aria-pressed={isSelected}
                              className="ing__toggle"
                            >
                              <span className="ing__row">
                                <span className="ing__name">{ingredient.name}</span>
                                {isSelected && <span className="ing__mark">Selected</span>}
                              </span>
                              <span className="ing__price">≈ ₱{ingredient.estimatedPrice}/{ingredient.unit}</span>
                            </button>
                            <div className="ing__have">
                              <label htmlFor={`have-${ingredient.id}`}>Have</label>
                              <input
                                id={`have-${ingredient.id}`}
                                type="number"
                                min={0}
                                value={stock}
                                onChange={(event) =>
                                  setInventory((current) => ({
                                    ...current,
                                    [ingredient.id]: Number.parseInt(event.target.value, 10) || 0,
                                  }))
                                }
                                className="input input--narrow"
                              />
                            </div>
                          </div>
                        );
                      })}
                    </div>
                  </div>
                );
              })}

              <div className="well">
                <div className="field">
                  <label htmlFor="custom-ingredient" className="field__label">
                    Custom ingredient
                  </label>
                  <input
                    id="custom-ingredient"
                    value={customIngredientName}
                    onChange={(event) => setCustomIngredientName(event.target.value)}
                    placeholder="Add your own ingredient"
                    className="input"
                  />
                </div>
                <div className="field">
                  <label htmlFor="custom-category" className="field__label">
                    Category
                  </label>
                  <select
                    id="custom-category"
                    value={customIngredientCategory}
                    onChange={(event) =>
                      setCustomIngredientCategory(event.target.value as IngredientCategory)
                    }
                    className="input"
                  >
                    {(["Meat", "Seafood", "Vegetables", "Other Ingredients"] as IngredientCategory[]).map((category) => (
                      <option key={category} value={category}>
                        {category}
                      </option>
                    ))}
                  </select>
                </div>
                <button
                  type="button"
                  onClick={addCustomIngredient}
                  className="btn btn--frame"
                >
                  Add item
                </button>
              </div>
            </section>

            <section className="block" aria-labelledby="plan-head">
              <div className="block__head">
                <h2 id="plan-head">Plan your meal</h2>
                <p className="budget-figure">
                  <Wallet aria-hidden="true" />
                  ₱{activeBudget || 0}
                </p>
              </div>

              <div className="plan-grid">
                <fieldset className="group span-2">
                  <legend>Available budget</legend>
                  <div className="seg">
                    {budgetOptions.map((option) => (
                      <button
                        key={option}
                        type="button"
                        onClick={() => {
                          setBudget(option);
                          setCustomBudget("");
                        }}
                        aria-pressed={budget === option && customBudget === ""}
                      >
                        ₱{option}
                      </button>
                    ))}
                  </div>
                  <div className="budget-custom">
                    <input
                      type="number"
                      min={0}
                      value={customBudget}
                      onChange={(event) => {
                        setCustomBudget(event.target.value);
                        const value = Number.parseInt(event.target.value, 10);
                        if (!Number.isNaN(value)) setBudget(value);
                      }}
                      placeholder="Custom budget"
                      aria-label="Custom budget"
                      className="input"
                    />
                  </div>
                </fieldset>

                <div className="field">
                  <label htmlFor="servings" className="field__label">Servings</label>
                  <input
                    id="servings"
                    type="number"
                    min={1}
                    max={10}
                    value={servings}
                    onChange={(event) => setServings(Number.parseInt(event.target.value, 10) || 1)}
                    className="input"
                  />
                </div>

                <div className="field">
                  <label htmlFor="meal" className="field__label">Meal</label>
                  <select
                    id="meal"
                    value={meal}
                    onChange={(event) => setMeal(event.target.value as MealType)}
                    className="input"
                  >
                    {mealOptions.map((option) => (
                      <option key={option} value={option}>
                        {option}
                      </option>
                    ))}
                  </select>
                </div>

                <div className="field">
                  <label htmlFor="max-time" className="field__label">Max cooking time</label>
                  <input
                    id="max-time"
                    type="number"
                    min={15}
                    max={120}
                    value={prepTimeLimit}
                    onChange={(event) => setPrepTimeLimit(Number.parseInt(event.target.value, 10) || 30)}
                    className="input"
                  />
                </div>

                <fieldset className="group span-2">
                  <legend>Cooking difficulty</legend>
                  <div className="seg">
                    {difficultyOptions.map((option) => (
                      <button
                        key={option}
                        type="button"
                        onClick={() => setDifficulty(option)}
                        aria-pressed={difficulty === option}
                      >
                        {option}
                      </button>
                    ))}
                  </div>
                </fieldset>
              </div>
            </section>
          </div>

          <aside className="side">
            <section className="board" aria-labelledby="picks-head">
              <h2 id="picks-head">Best picks for you</h2>

              <dl className="board__lead">
                <div>
                  <dt>Current match</dt>
                  <dd className="match-figure">{recommendationResults[0]?.matchPercentage ?? 0}%</dd>
                </div>
                <div>
                  <dt>Budget fit</dt>
                  <dd className="board__fit">
                    {recommendationResults.some((item) => item.fitsBudget) ? "Within budget" : "Tight on budget"}
                  </dd>
                </div>
              </dl>

              <ol className="picks">
                {recommendationResults.slice(0, 4).map((recipe, index) => (
                  <li key={recipe.id}>
                    <button
                      type="button"
                      onClick={() => handleRecipeSelect(recipe.id)}
                      aria-current={selectedRecipe.id === recipe.id ? "true" : undefined}
                      className={`pick${selectedRecipe.id === recipe.id ? " is-active" : ""}`}
                    >
                      <span className="pick__name">
                        {index === 0 ? "Best Budget Choice" : recipe.name}
                        <span className="pick__tag">{index === 0 ? "Top pick" : recipe.meal}</span>
                      </span>
                      <span className="pick__match">{recipe.matchPercentage}% ingredient match</span>
                      <span className="pick__cost">₱{recipe.estimatedTotalCost}</span>
                    </button>
                  </li>
                ))}
              </ol>
            </section>

            <section className="block" aria-labelledby="saved-head">
              <div className="block__head">
                <h2 id="saved-head">Favorites &amp; history</h2>
                <Heart className="head-icon" aria-hidden="true" />
              </div>
              <dl className="saved">
                <div>
                  <dt>Favorites</dt>
                  <dd>
                    {favorites.length > 0 ? favorites.map((id) => recipes.find((recipe) => recipe.id === id)?.name || "").filter(Boolean).join(", ") : "No favorites saved yet"}
                  </dd>
                </div>
                <div>
                  <dt>Cooking history</dt>
                  <dd>
                    {cookingHistory.length > 0 ? cookingHistory.map((id) => recipes.find((recipe) => recipe.id === id)?.name || "").filter(Boolean).join(", ") : "No recent dishes yet"}
                  </dd>
                </div>
              </dl>
            </section>
          </aside>
        </div>

        <section className="block block--page block--lots" aria-labelledby="board-head">
          <div className="block__head">
            <h2 id="board-head">Top ulam suggestions</h2>
            <div className="sort">
              <label htmlFor="sort-mode" className="field__label">Sort by</label>
              <select
                id="sort-mode"
                value={sortMode}
                onChange={(event) => setSortMode(event.target.value as SortMode)}
                className="input"
              >
                {sortOptions.map((option) => (
                  <option key={option.value} value={option.value}>
                    {option.label}
                  </option>
                ))}
              </select>
            </div>
          </div>

          <div className="lots">
            {recommendationResults.map((recipe, index) => {
              const isFavorite = favorites.includes(recipe.id);
              const totalTime = recipe.prepMinutes + recipe.cookMinutes;
              const badges = [
                index === 0 ? "Best Budget Choice" : null,
                recipe.matchPercentage >= 70 ? "Best Ingredient Match" : null,
                totalTime <= 35 ? "Quickest to Cook" : null,
                recipe.servings >= 4 ? "Best for Family" : null,
              ].filter(Boolean) as string[];

              return (
                <article
                  key={recipe.id}
                  className={`lot${selectedRecipe.id === recipe.id ? " is-active" : ""}`}
                >
                  <figure className="photo photo--lot" data-slot={`recipe-${recipe.id}`}>
                    <img src={recipe.image} alt={recipe.name} width={900} height={675} loading="lazy" />
                  </figure>
                  <div className="lot__head">
                    <div>
                      <h3>{recipe.name}</h3>
                      <p className="lot__desc">{recipe.description}</p>
                    </div>
                    <button
                      type="button"
                      onClick={() => toggleFavorite(recipe.id)}
                      aria-pressed={isFavorite}
                      aria-label={`Favorite ${recipe.name}`}
                      className="icon-btn"
                    >
                      <Heart aria-hidden="true" />
                    </button>
                  </div>

                  <p className="lot__match">{recipe.matchPercentage}% match</p>

                  {badges.length > 0 && (
                    <ul className="tags">
                      {badges.map((badge) => (
                        <li key={badge}>{badge}</li>
                      ))}
                    </ul>
                  )}

                  <dl className="facts">
                    <div>
                      <dt>Cost</dt>
                      <dd>₱{recipe.estimatedTotalCost}</dd>
                    </div>
                    <div>
                      <dt>Per serving</dt>
                      <dd>₱{Math.round(recipe.estimatedTotalCost / recipe.servings)}</dd>
                    </div>
                    <div>
                      <dt>Prep</dt>
                      <dd>{recipe.prepMinutes}m</dd>
                    </div>
                    <div>
                      <dt>Cook</dt>
                      <dd>{recipe.cookMinutes}m</dd>
                    </div>
                  </dl>

                  <div className="lot__foot">
                    <p className="lot__need">
                      Need {recipe.missingIngredients.length} extra ingredients
                    </p>
                    <button
                      type="button"
                      onClick={() => handleRecipeSelect(recipe.id)}
                      className="btn"
                    >
                      View recipe
                    </button>
                  </div>
                </article>
              );
            })}
          </div>
        </section>

        <section className="block block--page" aria-labelledby="recipe-head">
          <div className="sheet">
            <div className="sheet__main">
              <div className="block__head">
                <h2 id="recipe-head">{selectedRecipe.name}</h2>
                <button
                  type="button"
                  onClick={() => handleRecipeSelect(selectedRecipe.id)}
                  className="btn btn--frame"
                >
                  Save to history
                </button>
              </div>

              <figure className="photo photo--sheet" data-slot={`sheet-${selectedRecipe.id}`}>
                <img src={selectedRecipe.image} alt={selectedRecipe.name} width={900} height={506} />
              </figure>

              <dl className="facts facts--3">
                <div>
                  <dt>Servings</dt>
                  <dd>{selectedRecipe.servings}</dd>
                </div>
                <div>
                  <dt>Prep</dt>
                  <dd>{selectedRecipe.prepMinutes} mins</dd>
                </div>
                <div>
                  <dt>Cook</dt>
                  <dd>{selectedRecipe.cookMinutes} mins</dd>
                </div>
              </dl>

              <div>
                <h3 className="sub-head">Ingredient breakdown</h3>
                <div className="table-wrap">
                  <table className="ledger">
                    <thead>
                      <tr>
                        <th scope="col">Ingredient</th>
                        <th scope="col">Qty</th>
                        <th scope="col">Unit</th>
                        <th scope="col">Status</th>
                        <th scope="col" className="num">Price</th>
                      </tr>
                    </thead>
                    <tbody>
                      {selectedRecipe.ingredients.map((item) => {
                        const ingredient = ingredientMap[item.ingredientId];
                        const alreadyOwned = (inventory[item.ingredientId] ?? 0) >= item.quantity;
                        return (
                          <tr key={`${selectedRecipe.id}-${item.ingredientId}`}>
                            <td>{ingredient?.name ?? item.ingredientId}</td>
                            <td>{item.quantity}</td>
                            <td>{item.unit}</td>
                            <td className={alreadyOwned ? "status--owned" : "status--buy"}>
                              {alreadyOwned ? "Owned" : "Buy"}
                            </td>
                            <td className="num">₱{ingredient?.estimatedPrice ?? 0}</td>
                          </tr>
                        );
                      })}
                    </tbody>
                  </table>
                </div>
              </div>

              <div>
                <h3 className="sub-head">Cooking instructions</h3>
                <ol className="steps">
                  {selectedRecipe.steps.map((step, index) => (
                    <li key={`${selectedRecipe.id}-step-${index}`}>
                      <span className="steps__n" aria-hidden="true">{index + 1}</span>
                      <span>{step}</span>
                    </li>
                  ))}
                </ol>
              </div>

              <ul className="tips">
                {selectedRecipe.tips.map((tip) => (
                  <li key={tip}>{tip}</li>
                ))}
              </ul>
            </div>

            <div className="stack">
              <section aria-labelledby="shop-head">
                <div className="block__head">
                  <h2 id="shop-head">Next purchases</h2>
                  <div className="shop-actions">
                    <button type="button" onClick={copyShoppingList} aria-label="Copy shopping list" className="icon-btn">
                      <Copy aria-hidden="true" />
                    </button>
                    <button type="button" onClick={() => window.print()} aria-label="Print shopping list" className="icon-btn">
                      <Printer aria-hidden="true" />
                    </button>
                  </div>
                </div>

                <ul className="shop">
                  {shoppingList.length > 0 ? (
                    shoppingList.map((item) => {
                      const ingredient = ingredientMap[item.ingredientId];
                      const key = `${selectedRecipe.id}-${item.ingredientId}`;
                      const isChecked = checkedItems[key] ?? false;
                      const neededQuantity = Math.max(item.quantity - (inventory[item.ingredientId] ?? 0), 0);

                      return (
                        <li key={key} className={isChecked ? "is-checked" : undefined}>
                          <label>
                            <input
                              type="checkbox"
                              checked={isChecked}
                              onChange={() =>
                                setCheckedItems((current) => ({
                                  ...current,
                                  [key]: !isChecked,
                                }))
                              }
                            />
                            <span className="shop__item">
                              <span className="shop__name">{ingredient?.name ?? item.ingredientId}</span>
                              <span className="shop__qty">{neededQuantity} {item.unit}</span>
                            </span>
                          </label>
                          <span className="shop__price">₱{ingredient?.estimatedPrice ?? 0}</span>
                        </li>
                      );
                    })
                  ) : (
                    <li className="empty">
                      You already have everything needed for this recipe.
                    </li>
                  )}
                </ul>

                <dl className="total">
                  <dt>Remaining shopping cost</dt>
                  <dd>₱{remainingShoppingCost}</dd>
                </dl>
              </section>

              <section className="block" aria-labelledby="market-head">
                <h2 id="market-head" className="sub-head">Philippine market estimates</h2>
                <p className="note">
                  Pricing reflects estimated local market ranges for planning, not live API data.
                </p>
                <div className="table-wrap">
                  <table className="ledger">
                    <thead>
                      <tr>
                        <th scope="col">Ingredient</th>
                        <th scope="col" className="num">Price</th>
                      </tr>
                    </thead>
                    <tbody>
                      {ingredients.slice(0, 6).map((ingredient) => (
                        <tr key={ingredient.id}>
                          <td>{ingredient.name}</td>
                          <td className="num">₱{ingredient.estimatedPrice}/{ingredient.unit}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </section>
            </div>
          </div>
        </section>

        {activeBudget > 0 && activeBudget < 100 && (
          <section className="alert" role="status">
            <Wallet aria-hidden="true" />
            <div>
              <p className="alert__title">Budget warning</p>
              <p>
                Your budget is tight. Try affordable dishes like Ginisang Sardinas, Tortang Talong, or Tokwa with Soy Garlic Sauce first.
              </p>
            </div>
          </section>
        )}
      </main>
    </div>
  );
}
