"use client";

import { useEffect, useEffectEvent, useRef, useState, type KeyboardEvent } from "react";
import { BookOpen, Bookmark, ChevronDown, Heart, ListChecks, ListPlus } from "lucide-react";
import { FEED_VIDEO_INDEX } from "@/lib/feedVideo";
import { prefersReducedMotion } from "@/lib/motion";
import { nextBatch, signalForLeave, tagLabel, type FeedItem } from "@/lib/ranking";
import { dishSharePayload } from "@/lib/share";
import type { Signal, TasteProfile } from "@/lib/types";
import { useCatalogue } from "./CatalogueProvider";
import DishArt from "./DishArt";
import FeedVideo from "./FeedVideo";
import ShareButton from "./ShareButton";

/** Cards added each time the user nears the end of the feed. */
const BATCH = 6;
/** When every dish has been shown, these most recent ones wait a round. */
const RECENT = 6;
const TONES = ["paper", "ink", "deep"] as const;

type FeedProps = {
  profile: TasteProfile;
  liked: string[];
  saved: string[];
  listed: string[];
  onToggleLike: (dishId: string) => void;
  onToggleSave: (dishId: string) => void;
  onToggleList: (dishId: string) => void;
  /** Called once per card the user swipes past without acting on it. */
  onLeave: (dishId: string, signal: Signal) => void;
  onOpenRecipe: (dishId: string) => void;
};

export default function Feed({
  profile,
  liked,
  saved,
  listed,
  onToggleLike,
  onToggleSave,
  onToggleList,
  onLeave,
  onOpenRecipe,
}: FeedProps) {
  const { dishes, dishById } = useCatalogue();
  // Dishes already hearted, saved or listed are not shown again in a round,
  // the way a feed does not re-show posts you have already liked.
  const actedOn = () => new Set([...liked, ...saved, ...listed]);

  const [queue, setQueue] = useState<FeedItem[]>(() => {
    const pick = (exclude: Set<string>) =>
      nextBatch({ dishes, profile, exclude, size: BATCH, startIndex: 0, date: new Date(), random: Math.random });
    const first = pick(actedOn());
    // If nearly everything has been acted on, start over with all dishes.
    return first.length === BATCH ? first : pick(new Set());
  });
  const scroller = useRef<HTMLDivElement>(null);
  const activeIndex = useRef(FEED_VIDEO_INDEX);
  const enteredAt = useRef(0);
  /** Cards already judged (acted on, or swiped past), so they count once. */
  const judged = useRef(new Set<string>());
  /** Feed position where the current round of dishes began. */
  const roundStart = useRef(0);

  /** Appends the next batch, ranked by what the user has shown us so far. */
  const extendQueue = (current: FeedItem[]) => {
    const pick = (exclude: Set<string>, size: number, startIndex: number) =>
      nextBatch({ dishes, profile, exclude, size, startIndex, date: new Date(), random: Math.random });

    const shownThisRound = actedOn();
    current.slice(roundStart.current).forEach((item) => shownThisRound.add(item.dishId));
    let batch = pick(shownThisRound, BATCH, current.length);
    if (batch.length < BATCH) {
      // Every dish has been shown: start a new round, holding back the latest few.
      roundStart.current = current.length + batch.length;
      const holdBack = new Set([...current, ...batch].slice(-RECENT).map((item) => item.dishId));
      batch = [...batch, ...pick(holdBack, BATCH - batch.length, current.length + batch.length)];
    }
    return [...current, ...batch];
  };

  const handleCardVisible = useEffectEvent((index: number) => {
    if (index === activeIndex.current) return;
    const now = performance.now();
    const previous = queue[activeIndex.current];
    if (previous && index > activeIndex.current && !judged.current.has(previous.key)) {
      judged.current.add(previous.key);
      onLeave(previous.dishId, signalForLeave(now - enteredAt.current));
    }
    activeIndex.current = index;
    enteredAt.current = now;
    if (index >= queue.length - 3) setQueue(extendQueue(queue));
  });

  useEffect(() => {
    const root = scroller.current;
    if (!root) return;
    const observer = new IntersectionObserver(
      (entries) => {
        for (const entry of entries) {
          if (entry.isIntersecting) {
            handleCardVisible(Number((entry.target as HTMLElement).dataset.index));
          }
        }
      },
      { root, threshold: 0.6 },
    );
    root.querySelectorAll("[data-index]").forEach((card) => observer.observe(card));
    return () => observer.disconnect();
  }, [queue.length]);

  const scrollByCard = (direction: 1 | -1) => {
    const root = scroller.current;
    if (!root) return;
    root.scrollBy({
      top: root.clientHeight * direction,
      behavior: prefersReducedMotion() ? "auto" : "smooth",
    });
  };

  const handleKeyDown = (event: KeyboardEvent<HTMLDivElement>) => {
    if (event.target !== event.currentTarget) return;
    if (event.key === "ArrowDown" || event.key === "PageDown" || event.key === "j") {
      event.preventDefault();
      scrollByCard(1);
    } else if (event.key === "ArrowUp" || event.key === "PageUp" || event.key === "k") {
      event.preventDefault();
      scrollByCard(-1);
    }
  };

  /** Any action on a card means the user did not just swipe past it. */
  const act = (item: FeedItem, action: (dishId: string) => void) => {
    judged.current.add(item.key);
    action(item.dishId);
  };

  return (
    <div
      ref={scroller}
      className="feed"
      role="feed"
      aria-label="Ulam feed. Swipe up, scroll, or press the down arrow for the next dish."
      tabIndex={0}
      onKeyDown={handleKeyDown}
    >
      <FeedVideo onNext={() => scrollByCard(1)} />
      {queue.map((item, index) => {
        const dish = dishById[item.dishId];
        if (!dish) return null;
        const isLiked = liked.includes(dish.id);
        const isSaved = saved.includes(dish.id);
        const isListed = listed.includes(dish.id);
        const totalMinutes = dish.prepMinutes + dish.cookMinutes;
        const titleId = `reel-${item.key}`;

        return (
          <article
            key={item.key}
            data-index={index}
            className={`reel reel--${TONES[index % TONES.length]}`}
            aria-labelledby={titleId}
            aria-posinset={index + 2}
            aria-setsize={-1}
            onDoubleClick={() => {
              if (!isLiked) act(item, onToggleLike);
            }}
          >
            <div className="reel__main">
              <p className="reel__reason">{item.reason}</p>
              <DishArt dishId={dish.id} className="reel__art" sizes="(max-width: 760px) 100vw, 760px" eager />
              <h2 id={titleId} className="reel__name">{dish.name}</h2>
              <p className="reel__desc">{dish.description}</p>

              <dl className="reel__facts">
                <div>
                  <dt>Est. cost</dt>
                  <dd>₱{dish.estimatedTotalCost}</dd>
                </div>
                <div>
                  <dt>Per serving</dt>
                  <dd>₱{Math.round(dish.estimatedTotalCost / dish.servings)}</dd>
                </div>
                <div>
                  <dt>Time</dt>
                  <dd>{totalMinutes}m</dd>
                </div>
                <div>
                  <dt>Level</dt>
                  <dd>{dish.difficulty}</dd>
                </div>
              </dl>

              <ul className="reel__tags" aria-label="Tags">
                {dish.tags.map((tag) => (
                  <li key={tag}>{tagLabel(tag)}</li>
                ))}
              </ul>

              {index === 0 && (
                <p className="reel__hint">Swipe up for the next ulam. Double-tap to heart it.</p>
              )}
            </div>

            <div className="reel__rail">
              <button
                type="button"
                className="rail-btn rail-btn--heart"
                aria-pressed={isLiked}
                aria-label={`Heart ${dish.name}`}
                onClick={() => act(item, onToggleLike)}
              >
                <Heart aria-hidden="true" />
                <span aria-hidden="true">Heart</span>
              </button>
              <button
                type="button"
                className="rail-btn"
                aria-pressed={isSaved}
                aria-label={`Save ${dish.name}`}
                onClick={() => act(item, onToggleSave)}
              >
                <Bookmark aria-hidden="true" />
                <span aria-hidden="true">{isSaved ? "Saved" : "Save"}</span>
              </button>
              <button
                type="button"
                className="rail-btn"
                aria-pressed={isListed}
                aria-label={`Add ${dish.name} to Listahan`}
                onClick={() => act(item, onToggleList)}
              >
                {isListed ? <ListChecks aria-hidden="true" /> : <ListPlus aria-hidden="true" />}
                <span aria-hidden="true">Listahan</span>
              </button>
              <button
                type="button"
                className="rail-btn"
                aria-label={`Recipe for ${dish.name}`}
                onClick={() => act(item, onOpenRecipe)}
              >
                <BookOpen aria-hidden="true" />
                <span aria-hidden="true">Recipe</span>
              </button>
              <ShareButton
                className="rail-btn"
                label={`Share ${dish.name}`}
                payload={() => dishSharePayload(dish, window.location.origin)}
                showText
              />
              <button
                type="button"
                className="rail-btn rail-btn--next"
                aria-label="Next dish"
                onClick={() => scrollByCard(1)}
              >
                <ChevronDown aria-hidden="true" />
                <span aria-hidden="true">Next</span>
              </button>
            </div>
          </article>
        );
      })}
    </div>
  );
}
