import type { MetadataRoute } from "next";
import { builtInCatalogue } from "@/data/catalogue";
import { dishPath } from "@/lib/recipePage";
import { SITE_URL } from "@/lib/site";

export const dynamic = "force-static";

export default function sitemap(): MetadataRoute.Sitemap {
  return [
    { url: `${SITE_URL}/` },
    { url: `${SITE_URL}/about` },
    ...builtInCatalogue.dishes.map(({ id }) => ({
      url: `${SITE_URL}${dishPath(id)}`,
      images: [`${SITE_URL}/dish-renders/${id}.jpg`],
    })),
  ];
}
