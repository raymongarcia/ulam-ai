import type { Metadata } from "next";
import Link from "next/link";
import { isDatabaseConfigured } from "@/lib/db/supabase";
import { CONTACT } from "@/lib/site";
import credits from "@/data/picture-credits.json";

export const metadata: Metadata = {
  title: "About and privacy",
  description: "What Anong Ulam? keeps on your phone, where its prices come from, and how to reach us.",
  alternates: { canonical: "/about" },
};

export default function AboutPage() {
  return (
    <main className="container dish-page">
      <Link href="/" className="link-btn">Anong Ulam?</Link>
      <h1 className="collection__title">About and privacy</h1>

      <section>
        <h2 className="sub-head">Your data stays with you</h2>
        <p>
          There is no account. Your hearts, saved dishes, shopping list and what the feed has learned about your taste
          are kept only in this browser, on this device. We never receive them. Clearing the site&apos;s data in your
          browser erases them.
        </p>
        <p>
          We count visits with Cloudflare Web Analytics: which pages are opened, from which country and kind of device,
          and which site the visitor came from.
        </p>
        {isDatabaseConfigured && (
          <p>
            Dishes and prices load from our database, which Supabase hosts. Like any web host, it sees your internet
            address when the app opens. We do not send it your hearts, saved dishes or shopping list.
          </p>
        )}
      </section>

      <section>
        <h2 className="sub-head">Prices are estimates</h2>
        <p>
          Costs are for planning. Prices differ between markets and change every week, so check your own palengke before
          you budget.
        </p>
        <p>
          Meat, fish and most vegetables use published averages of Department of Agriculture price monitoring from
          December 2026. Prices per piece or bundle are worked out from the price per kilo. Canned, bottled and packed
          goods are our own estimates.
        </p>
      </section>

      <section>
        <h2 className="sub-head">The pictures are 3D renders</h2>
        <p>
          They are put together on a computer from each recipe&apos;s ingredients. They are not photos of real cooking, so
          your plate may look different.
        </p>
        <p>
          Much of the food in them comes from 3D scans of real dishes, shared by the people below. We cut the scans into
          pieces, changed their colours and combined them. The makers have no part in this app.
        </p>
        <ul className="credits">
          {credits.map((c) => (
            <li key={c.scan}>
              <a href={c.url}>{c.title}</a> by {c.by} (
              <a href={c.license.url}>{c.license.name}</a>)
            </li>
          ))}
        </ul>
      </section>

      {CONTACT && (
        <section>
          <h2 className="sub-head">Tell us what is wrong</h2>
          <p>
            A wrong price, a missing step, a dish you want to see: <a href={CONTACT.href}>{CONTACT.label}</a>.
          </p>
        </section>
      )}
    </main>
  );
}
