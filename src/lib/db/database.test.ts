import { readFileSync, readdirSync } from "node:fs";
import { PGlite } from "@electric-sql/pglite";
import { beforeAll, describe, expect, it } from "vitest";
import { builtInCatalogue } from "@/data/catalogue";
import { seedSql } from "../../../scripts/seed-sql";
import { rowsToCatalogue, type CatalogueRows } from "./rows";

/**
 * Runs the real migration and seed in PGlite (Postgres compiled to WebAssembly)
 * and reads the catalogue back, as the app does through Supabase.
 */

const migrationsDir = "supabase/migrations";
let db: PGlite;

const readAll = async (): Promise<CatalogueRows> => {
  const select = async <T,>(sql: string) => (await db.query<T>(sql)).rows;
  return {
    ingredients: await select("select * from public.ingredients"),
    // PostgREST returns dates as text; PGlite would return Date objects.
    prices: await select("select ingredient_id, price, market, recorded_on::text as recorded_on from public.current_prices"),
    dishes: await select("select * from public.dishes"),
    dishIngredients: await select("select * from public.dish_ingredients"),
    dishTags: await select("select * from public.dish_tags"),
  };
};

beforeAll(async () => {
  db = new PGlite();
  // Supabase creates these roles; plain Postgres does not have them.
  await db.exec("create role anon; create role authenticated;");
  for (const file of readdirSync(migrationsDir).sort()) {
    await db.exec(readFileSync(`${migrationsDir}/${file}`, "utf8"));
  }
  await db.exec(readFileSync("supabase/seed.sql", "utf8"));
}, 30_000);

describe("database", () => {
  it("has a seed.sql that matches src/data (run npm run db:seed if this fails)", () => {
    expect(readFileSync("supabase/seed.sql", "utf8").replace(/\r\n/g, "\n")).toBe(seedSql());
  });

  it("gives back exactly the built-in catalogue", async () => {
    const fromDb = rowsToCatalogue(await readAll());
    expect(fromDb.source).toBe("database");
    expect(fromDb.ingredients).toEqual(builtInCatalogue.ingredients);
    expect(fromDb.pickerIngredients.map((i) => i.id)).toEqual(builtInCatalogue.pickerIngredients.map((i) => i.id));
    expect(fromDb.dishes).toEqual(builtInCatalogue.dishes);
  });

  it("uses the newest price and reprices dishes from it", async () => {
    await db.exec(
      "insert into public.prices (ingredient_id, price, market, recorded_on) values ('hamon', 600, 'Test', '2027-01-15')",
    );
    const fromDb = rowsToCatalogue(await readAll());
    expect(fromDb.ingredientById.hamon.estimatedPrice).toBe(600);
    expect(fromDb.ingredientById.hamon.lastUpdated).toBe("2027-01-15");
    const ham = fromDb.dishById["pineapple-glazed-ham"];
    expect(ham.estimatedTotalCost).toBe(builtInCatalogue.dishById["pineapple-glazed-ham"].estimatedTotalCost + 50);
    // Dishes without the repriced ingredient keep their cost.
    expect(fromDb.dishById["chicken-adobo"].estimatedTotalCost).toBe(builtInCatalogue.dishById["chicken-adobo"].estimatedTotalCost);
    await db.exec("delete from public.prices where market = 'Test'");
  });

  it("lets the public anon role read but not write", async () => {
    await db.exec("set role anon");
    try {
      const { rows } = await db.query<{ count: number }>("select count(*)::int as count from public.dishes");
      expect(rows[0].count).toBe(builtInCatalogue.dishes.length);
      await expect(
        db.exec("insert into public.dishes (id, name, meal, servings, prep_minutes, cook_minutes, difficulty) values ('x', 'X', 'Lunch', 1, 0, 0, 'Easy')"),
      ).rejects.toThrow();
      await expect(db.exec("delete from public.prices")).rejects.toThrow();
    } finally {
      await db.exec("reset role");
    }
  });

  it("rejects bad data", async () => {
    await expect(
      db.exec("insert into public.dish_ingredients (dish_id, ingredient_id, quantity, unit) values ('adobong-kangkong', 'no-such-thing', 1, 'pc')"),
    ).rejects.toThrow();
    await expect(
      db.exec("insert into public.dishes (id, name, meal, servings, prep_minutes, cook_minutes, difficulty) values ('y', 'Y', 'Brunch', 1, 0, 0, 'Easy')"),
    ).rejects.toThrow();
  });
});
