import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  // Plain files in out/, servable by any host (ADR 0008).
  output: "export",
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
