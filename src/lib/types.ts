export type IngredientCategory = "Meat" | "Seafood" | "Vegetables" | "Other Ingredients";

export type MealType = "Breakfast" | "Lunch" | "Dinner" | "Merienda";
export type Difficulty = "Easy" | "Moderate" | "Advanced";

export type Ingredient = {
  id: string;
  name: string;
  category: IngredientCategory;
  /** The unit the market sells it in; estimatedPrice is per one of these. */
  unit: string;
  estimatedPrice: number;
  lastUpdated: string;
  market: string;
};

export type RecipeIngredient = {
  ingredientId: string;
  quantity: number;
  unit: string;
};

/**
 * Tags drive the feed's ranking. Use the vocabulary in `src/lib/ranking.ts`
 * (TAG_LABELS); `budget`, `quick` and the meal tag are derived, not written here.
 */
export type Recipe = {
  id: string;
  name: string;
  description: string;
  image?: string;
  meal: MealType;
  servings: number;
  prepMinutes: number;
  cookMinutes: number;
  difficulty: Difficulty;
  estimatedTotalCost: number;
  ingredients: RecipeIngredient[];
  steps: string[];
  tips: string[];
  tags: string[];
};

/** What one user action tells the feed about their taste. */
export type Signal = "like" | "save" | "list" | "dwell" | "skip" | "quick-skip";

/** Tag → learned preference score. Positive means "show me more". */
export type TasteProfile = Record<string, number>;
