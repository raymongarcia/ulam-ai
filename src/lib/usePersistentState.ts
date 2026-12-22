"use client";

import { useEffect, useState } from "react";

/**
 * useState that is kept in localStorage. The app renders only in the browser
 * (see src/app/page.tsx), so reading storage in the initializer is safe.
 */
export function usePersistentState<T>(key: string, initial: T) {
  const [value, setValue] = useState<T>(() => {
    try {
      const raw = window.localStorage.getItem(key);
      return raw === null ? initial : (JSON.parse(raw) as T);
    } catch {
      return initial;
    }
  });

  useEffect(() => {
    try {
      window.localStorage.setItem(key, JSON.stringify(value));
    } catch {
      // Storage full or blocked (private mode): the app still works for this visit.
    }
  }, [key, value]);

  return [value, setValue] as const;
}

export const copyText = (value: string) =>
  typeof navigator !== "undefined" && navigator.clipboard
    ? navigator.clipboard.writeText(value)
    : Promise.resolve();
