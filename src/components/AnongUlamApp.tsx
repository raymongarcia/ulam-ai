"use client";

import { useEffect, useState } from "react";
import { Bookmark, Flame, ListChecks, SlidersHorizontal } from "lucide-react";
import { findDish } from "@/lib/catalogue";
import { applySignal, dishTags } from "@/lib/ranking";
import type { Signal, TasteProfile } from "@/lib/types";
import { usePersistentState } from "@/lib/usePersistentState";
import CatalogueProvider, { useCatalogue } from "./CatalogueProvider";
import Feed from "./Feed";
import ListView from "./ListView";
import Planner from "./Planner";
import RecipeDialog from "./RecipeDialog";
import SavedView from "./SavedView";

type Tab = "feed" | "saved" | "list" | "planner";

const TABS: { id: Tab; label: string; Icon: typeof Flame }[] = [
  { id: "feed", label: "Para sa iyo", Icon: Flame },
  { id: "saved", label: "Saved", Icon: Bookmark },
  { id: "list", label: "Listahan", Icon: ListChecks },
  { id: "planner", label: "Planner", Icon: SlidersHorizontal },
];

/** Adds the id if missing, removes it if present. */
const toggleId = (ids: string[], id: string) =>
  ids.includes(id) ? ids.filter((item) => item !== id) : [...ids, id];

export default function AnongUlamApp() {
  return (
    <CatalogueProvider>
      <AppShell />
    </CatalogueProvider>
  );
}

function AppShell() {
  const { dishById } = useCatalogue();
  const [tab, setTab] = usePersistentState<Tab>("ulam-tab", "feed");
  const [profile, setProfile] = usePersistentState<TasteProfile>("ulam-taste", {});
  const [liked, setLiked] = usePersistentState<string[]>("ulam-likes", []);
  // Same key the planner used for favorites, so earlier favorites carry over.
  const [saved, setSaved] = usePersistentState<string[]>("ulam-favorites", []);
  const [listed, setListed] = usePersistentState<string[]>("ulam-list", []);
  const [ticked, setTicked] = usePersistentState<string[]>("ulam-ticked", []);
  // A shared link such as /?ulam=kare-kare opens the app at that recipe.
  const [recipeId, setRecipeId] = useState(() => new URLSearchParams(window.location.search).get("ulam"));
  const [toast, setToast] = useState<{ id: number; message: string } | null>(null);

  // Clear the link's dish once it has opened, so a reload does not reopen it.
  useEffect(() => {
    if (window.location.search) window.history.replaceState(null, "", window.location.pathname);
  }, []);

  useEffect(() => {
    if (!toast) return;
    const timer = window.setTimeout(() => setToast(null), 1800);
    return () => window.clearTimeout(timer);
  }, [toast]);

  const notify = (message: string) => setToast({ id: Date.now(), message });

  /** Feeds one action into the taste profile; direction -1 takes it back. */
  const learn = (dishId: string, signal: Signal, direction: 1 | -1 = 1) => {
    const dish = dishById[dishId];
    if (dish) setProfile((current) => applySignal(current, dishTags(dish), signal, direction));
  };

  const toggleLike = (dishId: string) => {
    const isOn = liked.includes(dishId);
    setLiked(toggleId(liked, dishId));
    learn(dishId, "like", isOn ? -1 : 1);
  };

  const toggleSave = (dishId: string) => {
    const isOn = saved.includes(dishId);
    setSaved(toggleId(saved, dishId));
    learn(dishId, "save", isOn ? -1 : 1);
    notify(isOn ? "Removed from Saved" : "Saved");
  };

  const toggleList = (dishId: string) => {
    const isOn = listed.includes(dishId);
    setListed(toggleId(listed, dishId));
    learn(dishId, "list", isOn ? -1 : 1);
    notify(isOn ? "Removed from Listahan" : "Added to Listahan");
  };

  const openRecipe = (dishId: string) => {
    setRecipeId(dishId);
    learn(dishId, "dwell");
  };

  return (
    <div className={`shell shell--${tab}`}>
      <div className="shell__view">
        {tab === "feed" && (
          <Feed
            profile={profile}
            liked={liked}
            saved={saved}
            listed={listed}
            onToggleLike={toggleLike}
            onToggleSave={toggleSave}
            onToggleList={toggleList}
            onLeave={(dishId, signal) => learn(dishId, signal)}
            onOpenRecipe={openRecipe}
          />
        )}
        {tab === "saved" && (
          <SavedView
            saved={saved}
            listed={listed}
            onToggleSave={toggleSave}
            onToggleList={toggleList}
            onOpenRecipe={openRecipe}
          />
        )}
        {tab === "list" && (
          <ListView
            listed={listed}
            ticked={ticked}
            onToggleList={toggleList}
            onToggleTick={(ingredientId) => setTicked(toggleId(ticked, ingredientId))}
            onClearTicks={() => setTicked([])}
            onOpenRecipe={openRecipe}
            onNotify={notify}
          />
        )}
        {tab === "planner" && <Planner favorites={saved} onToggleFavorite={toggleSave} />}
      </div>

      <nav className="tabbar" aria-label="Main">
        {TABS.map(({ id, label, Icon }) => (
          <button
            key={id}
            type="button"
            className="tabbar__btn"
            aria-current={tab === id ? "page" : undefined}
            onClick={() => setTab(id)}
          >
            <Icon aria-hidden="true" />
            <span>{label}</span>
            {id === "list" && listed.length > 0 && (
              <span className="tabbar__count" aria-label={`${listed.length} dishes`}>
                {listed.length}
              </span>
            )}
          </button>
        ))}
      </nav>

      <p className="toast" role="status" aria-live="polite">
        {toast && <span key={toast.id}>{toast.message}</span>}
      </p>

      <RecipeDialog dish={findDish(dishById, recipeId)} onClose={() => setRecipeId(null)} />
    </div>
  );
}
