"use client";

import dynamic from "next/dynamic";

// Likes, saves, the list and the taste profile live in localStorage, so the
// app renders only in the browser; prerendering it would show a blank feed
// and then a different one.
const AnongUlamApp = dynamic(() => import("@/components/AnongUlamApp"), {
  ssr: false,
  loading: () => <p className="app-loading">Naghahanda ng ulam…</p>,
});

export default function Home() {
  return <AnongUlamApp />;
}
