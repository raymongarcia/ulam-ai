# Dish database (Supabase)

The app's dishes, ingredients and prices can live in a Supabase (Postgres)
database, so they can be edited without changing code. Without a database the
app uses the built-in dishes in `src/data/`, so nothing breaks before you set it up.

## One-time setup (about 10 minutes)

1. **Create the project.** Sign in at <https://supabase.com>, click
   **New project**, pick a name (e.g. `anong-ulam`), a database password (keep it
   somewhere safe) and the region closest to your users (Singapore for the Philippines).
2. **Create the tables.** In the project, open **SQL Editor → New query**, paste
   the whole of `supabase/migrations/20261222000000_catalogue.sql`, and click **Run**.
3. **Load the dishes.** New query again, paste the whole of `supabase/seed.sql`,
   and click **Run**. Check **Table Editor → dishes**: there should be 46 rows.
4. **Connect the app.** In **Project Settings → API**, copy the **Project URL** and
   the **anon / public** key. Create a file named `.env.local` in the project root:

   ```
   NEXT_PUBLIC_SUPABASE_URL=https://YOUR-PROJECT.supabase.co
   NEXT_PUBLIC_SUPABASE_ANON_KEY=your-anon-public-key
   ```

   (`supabase/env.example` has the same template.) `.env.local` is git-ignored.
   Never put the **service_role** key here: it can change anything.
5. **Restart** `npm run dev`, or rebuild with `npm run build`: Next.js bakes these
   values in at build time. When you deploy (e.g. Vercel), add the same two
   variables in the host's environment settings.

If the app cannot reach the database, it shows the built-in dishes and a red
notice at the top of the screen.

## Everyday use

- **Change a price:** add a row to the `prices` table (ingredient, price, market,
  date). The app uses the newest price per ingredient, and dish costs follow
  automatically. Old prices stay as history.
- **Add a dish:** add a row to `dishes`, its ingredients to `dish_ingredients`
  (quantities in the ingredient's market unit: kg, pc, pack, can, bottle…) and its
  tags to `dish_tags`. Use tags the feed knows (see `TAG_LABELS` in
  `src/lib/ranking.ts`). Leave `cost_override` empty so the cost is calculated.
- Edits in the Supabase dashboard take effect the next time the app is opened.

The anon key is public by design. The tables are read-only to it (row level
security), so app users can read dishes but cannot change them.

## Keeping the built-in data and the database in step

`src/data/` is the built-in copy and the source of `supabase/seed.sql`. If you
change dishes there, run `npm run db:seed` and re-run `seed.sql` in the SQL
editor. **Running `seed.sql` replaces the whole catalogue**, so it overwrites
anything edited only in the dashboard. Once you start editing in the dashboard,
treat the database as the source and stop re-seeding.

`npm test` loads the migration and seed into a local Postgres (PGlite) and
checks they give back exactly the built-in catalogue.

## Not in the database yet

User data (hearts, Saved, Listahan, taste profile) still lives in each browser.
Moving it to the database needs sign-in (Supabase Auth) and is the next step
toward "people who liked what you liked also liked…" recommendations.
