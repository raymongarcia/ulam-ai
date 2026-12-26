/** The public address, without a trailing slash. Set NEXT_PUBLIC_SITE_URL where the site is built. */
export const SITE_URL = (process.env.NEXT_PUBLIC_SITE_URL ?? "http://localhost:3000").replace(/\/$/, "");
export const SITE_NAME = "Anong Ulam?";
export const SITE_DESCRIPTION = "Swipe through Filipino dishes, see what each one costs, and get the shopping list.";

/** Where people can reach us, shown on the About page. Null until there is one. */
export const CONTACT: { label: string; href: string } | null = null;
