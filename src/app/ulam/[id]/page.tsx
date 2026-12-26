import type { Metadata } from "next";
import Link from "next/link";
import { notFound } from "next/navigation";
import DishArt from "@/components/DishArt";
import RecipeBody from "@/components/RecipeBody";
import { builtInCatalogue } from "@/data/catalogue";
import { dishPath, recipeJsonLd } from "@/lib/recipePage";

const { dishes, dishById, ingredientById } = builtInCatalogue;

/** Every built-in dish gets a page; any other address is a 404. */
export const dynamicParams = false;
export const generateStaticParams = () => dishes.map(({ id }) => ({ id }));

export async function generateMetadata({ params }: PageProps<"/ulam/[id]">): Promise<Metadata> {
  const dish = dishById[(await params).id];
  if (!dish) return {};
  const title = `${dish.name} recipe, about ₱${dish.estimatedTotalCost}`;
  const images = [{ url: `/share/${dish.id}.jpg`, width: 1200, height: 630, alt: dish.name }];
  return {
    title,
    description: dish.description,
    alternates: { canonical: dishPath(dish.id) },
    openGraph: { type: "article", title, description: dish.description, url: dishPath(dish.id), images },
    twitter: { card: "summary_large_image", title, description: dish.description, images },
  };
}

export default async function DishPage({ params }: PageProps<"/ulam/[id]">) {
  const dish = dishById[(await params).id];
  if (!dish) notFound();

  return (
    <main className="container dish-page">
      <script
        type="application/ld+json"
        dangerouslySetInnerHTML={{ __html: JSON.stringify(recipeJsonLd(dish, ingredientById)).replace(/</g, "\\u003c") }}
      />
      <Link href="/" className="link-btn">Anong Ulam?</Link>
      <h1 className="collection__title">{dish.name}</h1>
      <DishArt dishId={dish.id} className="dish-page__art" sizes="(max-width: 720px) 100vw, 720px" eager />
      <RecipeBody dish={dish} ingredientById={ingredientById} idPrefix="dish" heading="h2" />
      {/* A full page load on purpose: the app reads the dish from the address when it starts. */}
      <a href={`/?ulam=${dish.id}`} className="btn">Save it or add it to your list</a>
      <p className="note">
        The picture is a 3D render, not a photo. <Link href="/about">About this site</Link>
      </p>
    </main>
  );
}
