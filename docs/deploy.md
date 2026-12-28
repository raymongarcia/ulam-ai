# Putting the app online

The app builds to plain files in `out/`, and Cloudflare Workers serves them (ADR 0008).
After the one-time setup, every merge to `master` goes live by itself.

## One-time setup (about 20 minutes)

**First, merge the pull requests** so `master` has `wrangler.jsonc`. Without it, Cloudflare builds the old app.

### 1. Create the Worker from GitHub

1. Sign in or sign up at <https://dash.cloudflare.com>. The free plan is enough. Read the agreement you accept,
   and check it allows a site that earns money.
2. Open **Workers & Pages**: <https://dash.cloudflare.com/?to=/:account/workers-and-pages>
3. Select **Create application**, then **GitHub**.
4. GitHub asks you to authorize and install **Cloudflare Workers and Pages**. Allow it for `ulam-ai`.
5. Pick `ulam-ai` from the list.
6. Fill in the project screen, then select **Save and Deploy**:

   | Field | Value |
   | --- | --- |
   | Name | `anong-ulam` (exactly this, or the build fails) |
   | Git branch | `master` |
   | Build command | `npm test && npm run build` |
   | Deploy command | `npx wrangler deploy` |
   | Anything else | leave as it is |

   The deploy command uses the `wrangler` version set in `package.json`. To update it, change it there.

7. When it finishes, open the address it shows, ending in `.workers.dev`, and try it on a phone.

**`ulam-ai` is not in the list?** Open <https://github.com/settings/installations>, select **Configure** next to
Cloudflare Workers and Pages, and add `ulam-ai` under **Repository access**. If your account is missing altogether,
select **Add GitHub account** in Cloudflare.

### 2. Tell the site its address

Link previews and the sitemap need the full address, which you only know after the first deploy.

1. In the Worker, open **Settings → Build → Build variables and secrets**.
2. Add `NEXT_PUBLIC_SITE_URL` with the address, such as `https://anong-ulam.YOUR-NAME.workers.dev`.
3. Run the build again.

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

## Pull requests

Cloudflare also builds every other branch, with `npx wrangler preview`, and posts the result on the pull request.
That command needs the `previews` block in `wrangler.jsonc`, even though it is empty. Only `master` changes the live site.

## If something goes wrong

- **A bad version went live:** in the Worker, open **Deployments** and roll back to the previous one.
- **Moving to another host:** run `npm run build` and upload `out/`. Nothing in the app depends on Cloudflare.
  Build on Linux or in the host's own build if you can: on Windows, Next 16.4 misnames a few preload files. Pages
  still open, only slightly slower, with 404s in the console.

## Trying the built site on your computer

    npm run build
    npm start
