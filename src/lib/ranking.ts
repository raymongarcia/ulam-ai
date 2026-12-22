import type { Recipe, Signal, TasteProfile } from "./types";

/**
 * The feed's "algorithm", modelled on how short-video apps rank posts, but run
 * entirely in the browser:
 *
 * 1. Every dish carries tags (its "hashtags").
 * 2. Each action is a signal with a weight. Hearts, saves and list-adds push
 *    the dish's tags up; swiping past pushes them down, a fast swipe more so.
 * 3. A dish's score is the sum of its tags' scores, plus a seasonal boost
 *    (Noche Buena dishes before Christmas, Media Noche dishes after).
 * 4. Every EXPLORE_EVERY-th card is picked from the lower half on purpose, so
 *    the feed does not narrow to one kind of dish.
 *
 * There is no "people like you" step: that needs a server and many users.
 */

export const SIGNAL_WEIGHTS: Record<Signal, number> = {
  like: 3,
  save: 4,
  list: 5,
  dwell: 1,
  skip: -1,
  "quick-skip": -2,
};

/** Leaving a card faster than this is a strong "not interested". */
export const QUICK_SKIP_MS = 1500;
/** Staying at least this long without acting still counts as mild interest. */
export const DWELL_MS = 4000;
export const BUDGET_LIMIT = 150;
export const QUICK_LIMIT_MINUTES = 30;
export const EXPLORE_EVERY = 5;
export const SEASON_BOOST = 4;
/** Keeps one tag from drowning out everything else. */
const SCORE_MIN = -20;
const SCORE_MAX = 30;

export const TAG_LABELS: Record<string, string> = {
  pork: "pork",
  chicken: "chicken",
  beef: "beef",
  seafood: "seafood",
  gulay: "gulay",
  egg: "egg dishes",
  tofu: "tokwa",
  sabaw: "sabaw",
  prito: "prito",
  inihaw: "inihaw",
  gata: "ginataan",
  maanghang: "maanghang",
  pansit: "pansit",
  pasta: "pasta",
  panghimagas: "panghimagas",
  almusal: "almusal",
  "de-lata": "de-lata",
  "pang-bata": "kid favourites",
  "ulam-classic": "classic ulam",
  tipid: "tipid meals",
  budget: "budget meals",
  quick: "quick meals",
  handaan: "handaan dishes",
  "noche-buena": "Noche Buena",
  "media-noche": "Media Noche",
};

export const tagLabel = (tag: string) => TAG_LABELS[tag] ?? tag;

/** The dish's own tags plus the ones worked out from its cost and time. */
export function dishTags(dish: Recipe): string[] {
  const tags = new Set(dish.tags);
  if (dish.estimatedTotalCost <= BUDGET_LIMIT) tags.add("budget");
  if (dish.prepMinutes + dish.cookMinutes <= QUICK_LIMIT_MINUTES) tags.add("quick");
  return Array.from(tags);
}

/** What leaving a card without acting on it says, by how long it was on screen. */
export function signalForLeave(dwellMs: number): Signal {
  if (dwellMs < QUICK_SKIP_MS) return "quick-skip";
  if (dwellMs >= DWELL_MS) return "dwell";
  return "skip";
}

/**
 * Applies a signal to every tag. direction -1 undoes an earlier signal,
 * e.g. when a heart is taken back.
 */
export function applySignal(
  profile: TasteProfile,
  tags: string[],
  signal: Signal,
  direction: 1 | -1 = 1,
): TasteProfile {
  const next = { ...profile };
  const change = SIGNAL_WEIGHTS[signal] * direction;
  for (const tag of tags) {
    const value = (next[tag] ?? 0) + change;
    next[tag] = Math.min(SCORE_MAX, Math.max(SCORE_MIN, value));
  }
  return next;
}

/**
 * Tags that are in season on a date, most specific first: the occasion itself
 * (Noche Buena, Media Noche), then handaan dishes in general.
 */
export function seasonTags(date: Date): string[] {
  const month = date.getMonth();
  const day = date.getDate();
  if (month === 11 && day <= 25) return ["noche-buena", "handaan"];
  if (month === 11) return ["media-noche", "handaan"];
  if (month === 0 && day === 1) return ["media-noche", "handaan"];
  if (month === 0 && day <= 6) return ["handaan"];
  return [];
}

/** Full boost for the occasion itself, half for any other in-season tag. */
function seasonBoost(tags: string[], season: string[]): number {
  const index = season.findIndex((tag) => tags.includes(tag));
  if (index === -1) return 0;
  return index === 0 ? SEASON_BOOST : SEASON_BOOST / 2;
}

export function scoreDish(dish: Recipe, profile: TasteProfile, season: string[]): number {
  const tags = dishTags(dish);
  const learned = tags.reduce((total, tag) => total + (profile[tag] ?? 0), 0);
  return learned + seasonBoost(tags, season);
}

/** One sentence on why a dish is shown, like "Because you liked pork". */
export function explain(dish: Recipe, profile: TasteProfile, season: string[]): string {
  const tags = dishTags(dish);
  const favourite = tags
    .filter((tag) => (profile[tag] ?? 0) > 0)
    .sort((a, b) => (profile[b] ?? 0) - (profile[a] ?? 0))[0];
  if (favourite) return `Because you liked ${tagLabel(favourite)}`;
  // The specific occasion reads better than the general "handaan".
  const seasonal = season.find((tag) => tags.includes(tag));
  if (seasonal) return `In season: ${tagLabel(seasonal)}`;
  if (tags.includes("budget")) return "Budget-friendly pick";
  if (tags.includes("quick")) return "Ready in 30 minutes";
  return "Popular ulam";
}

export type FeedItem = {
  /** Unique per position; the same dish can come back in a later round. */
  key: string;
  dishId: string;
  reason: string;
};

export type BatchOptions = {
  dishes: Recipe[];
  profile: TasteProfile;
  /** Dish ids that must not be picked (already shown this round). */
  exclude: Set<string>;
  size: number;
  /** Feed position of the first card in this batch; sets the explore slots. */
  startIndex: number;
  date: Date;
  /** Injected so tests are repeatable. */
  random: () => number;
};

/** Picks the next cards for the feed. */
export function nextBatch({
  dishes,
  profile,
  exclude,
  size,
  startIndex,
  date,
  random,
}: BatchOptions): FeedItem[] {
  const season = seasonTags(date);
  // A little noise breaks ties, so equal dishes do not always come in file order.
  const ranked = dishes
    .filter((dish) => !exclude.has(dish.id))
    .map((dish) => ({ dish, score: scoreDish(dish, profile, season) + random() * 0.5 }))
    .sort((a, b) => b.score - a.score);

  const batch: FeedItem[] = [];
  for (let i = 0; i < size && ranked.length > 0; i += 1) {
    const position = startIndex + i;
    const isExploreSlot = (position + 1) % EXPLORE_EVERY === 0 && ranked.length > 1;
    let index = 0;
    if (isExploreSlot) {
      const lowerHalfStart = Math.floor(ranked.length / 2);
      index = lowerHalfStart + Math.floor(random() * (ranked.length - lowerHalfStart));
    }
    const [{ dish }] = ranked.splice(index, 1);
    batch.push({
      key: `${dish.id}-${position}`,
      dishId: dish.id,
      reason: isExploreSlot ? "Something new for you" : explain(dish, profile, season),
    });
  }
  return batch;
}
