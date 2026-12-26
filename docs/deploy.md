# Putting the app online

The app builds to plain files in `out/`, and Cloudflare Workers serves them (ADR 0008).
After the one-time setup, every merge to `master` goes live by itself.

## One-time setup (about 20 minutes)

1. **Create a Cloudflare account** at <https://dash.cloudflare.com/sign-up>. The free plan is enough. Read the
   agreement you accept, and check it allows a site that earns money.
2. **Create the Worker from GitHub.** Go to **Workers & Pages → Create → Import a repository**, connect GitHub,
   and pick `ulam-ai`. Name it exactly `anong-ulam`: it must match `name` in `wrangler.jsonc` or the build fails.
3. **Set the commands.**
   - Build command: `npm test && npm run build`
   - Deploy command: `npx wrangler deploy`
   - Production branch: `master`
4. **Add a build variable** (under the build settings, not the runtime ones):
   `NEXT_PUBLIC_SITE_URL` = the address people will use, such as `https://anong-ulam.YOUR-NAME.workers.dev`.
   Shared links and their pictures use it. The build stops with a message if it is missing.
5. **Deploy**, then open the address and try it on a phone.

## Your own domain

1. Buy the domain. If you buy it elsewhere, add it to Cloudflare first (**Add a domain**).
2. In the Worker, open **Settings → Domains & Routes → Add → Custom domain**.
3. Change `NEXT_PUBLIC_SITE_URL` to the new address and run the build again.

## After it is live

- **Preview pictures:** send yourself a link such as `/ulam/kare-kare` in Messenger. If an old preview sticks,
  refresh it at <https://developers.facebook.com/tools/debug/>.
- **Google:** add the site at <https://search.google.com/search-console> and submit `/sitemap.xml`. Test one dish at
  <https://search.google.com/test/rich-results>.
- **Visitor counts:** in Cloudflare, open **Web Analytics**. A domain that runs through Cloudflare is usually counted
  automatically. If nothing shows after a day, add the site by hand, copy the token from its snippet, and set it as
  the build variable `NEXT_PUBLIC_CF_ANALYTICS_TOKEN`. Use one way or the other, or visits count twice.

## If something goes wrong

- **A bad version went live:** in the Worker, open **Deployments** and roll back to the previous one.
- **Moving to another host:** run `npm run build` and upload `out/`. Nothing in the app depends on Cloudflare.
  Build on Linux or in the host's own build if you can: on Windows, Next 16.4 misnames a few preload files. Pages
  still open, only slightly slower, with 404s in the console.

## Trying the built site on your computer

    npm run build
    npm start
