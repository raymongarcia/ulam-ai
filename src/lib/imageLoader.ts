/** Widths made by scripts/resize-renders.mjs. Keep in step with images in next.config.ts. */
export const RENDER_WIDTHS = [160, 400, 800, 1080] as const;

/**
 * The site is plain files, so nothing can resize a picture on request.
 * Points next/image at the ready-made size instead; other files are served as they are.
 */
export default function imageLoader({ src, width }: { src: string; width: number }): string {
  const render = /^\/dish-renders\/([a-z0-9-]+)\.jpg$/.exec(src);
  if (!render) return src;
  const best = RENDER_WIDTHS.find((candidate) => candidate >= width) ?? RENDER_WIDTHS[RENDER_WIDTHS.length - 1];
  const version = process.env.NEXT_PUBLIC_PICTURES_VERSION;
  return `/pictures/${render[1]}-${best}.webp${version ? `?v=${version}` : ""}`;
}
