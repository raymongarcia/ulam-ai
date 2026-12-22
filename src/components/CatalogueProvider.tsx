"use client";

import { createContext, useContext, useEffect, useState, type ReactNode } from "react";
import { builtInCatalogue } from "@/data/catalogue";
import type { Catalogue } from "@/lib/catalogue";
import { isDatabaseConfigured, loadCatalogueFromDatabase } from "@/lib/db/supabase";

const CatalogueContext = createContext<Catalogue>(builtInCatalogue);

/** Dishes, ingredients and prices: from the database when configured. */
export const useCatalogue = () => useContext(CatalogueContext);

type State =
  | { status: "loading" }
  | { status: "ready"; catalogue: Catalogue; failed: boolean };

export default function CatalogueProvider({ children }: { children: ReactNode }) {
  const [state, setState] = useState<State>(() =>
    isDatabaseConfigured
      ? { status: "loading" }
      : { status: "ready", catalogue: builtInCatalogue, failed: false },
  );

  useEffect(() => {
    if (!isDatabaseConfigured) return;
    let cancelled = false;
    loadCatalogueFromDatabase()
      .then((catalogue) => {
        if (!cancelled) setState({ status: "ready", catalogue, failed: false });
      })
      .catch((error: unknown) => {
        console.error("Could not load dishes from the database:", error);
        // Offline or misconfigured: the app still works with the built-in dishes.
        if (!cancelled) setState({ status: "ready", catalogue: builtInCatalogue, failed: true });
      });
    return () => {
      cancelled = true;
    };
  }, []);

  if (state.status === "loading") {
    return <p className="app-loading">Naghahanda ng ulam…</p>;
  }

  return (
    <CatalogueContext.Provider value={state.catalogue}>
      {state.failed && (
        <p className="db-notice" role="status">
          Couldn&apos;t reach the dish database, so you&apos;re seeing the built-in dishes.
        </p>
      )}
      {children}
    </CatalogueContext.Provider>
  );
}
