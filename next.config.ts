import { createHash } from "node:crypto";
import { readdirSync, readFileSync } from "node:fs";
import type { NextConfig } from "next";

/** Changes when any file in the folder does, so browsers fetch the new ones instead of their saved copies. */
const versionOf = (folder: string) => {
  const hash = createHash("md5");
  for (const file of readdirSync(folder).sort()) hash.update(file).update(readFileSync(`${folder}/${file}`));
  return hash.digest("hex").slice(0, 8);
};

const nextConfig: NextConfig = {
  // Plain files in out/, servable by any host (ADR 0008).
  output: "export",
  env: { NEXT_PUBLIC_PICTURES_VERSION: versionOf("public/dish-renders"), NEXT_PUBLIC_REEL_VERSION: versionOf("public/reel") },
  images: {
    loader: "custom",
    loaderFile: "./src/lib/imageLoader.ts",
    deviceSizes: [400, 800, 1080],
    imageSizes: [160],
  },
  turbopack: {
    rules: {
      "*.css": {
        loaders: ["@tailwindcss/turbopack"],
        as: "*.css",
      },
    },
  },
};

export default nextConfig;
