/** The reel that opens the feed. Made by scripts/render-dishes/. */
const version = process.env.NEXT_PUBLIC_REEL_VERSION ? `?v=${process.env.NEXT_PUBLIC_REEL_VERSION}` : "";
export const FEED_VIDEO = { src: `/reel/anong-ulam.mp4${version}`, poster: `/reel/anong-ulam.jpg${version}` };

/** The video sits in front of dish 0, so time spent on it never counts towards a dish. */
export const FEED_VIDEO_INDEX = -1;
