-- Anong Ulam? dish catalogue: ingredients, price history, dishes and tags.
-- Run once in the Supabase SQL editor (or with `supabase db push`), then run seed.sql.
--
-- The app reads these tables with the public anon key. Row level security
-- allows reading only; edit data in the Supabase dashboard, which uses the
-- service role and bypasses RLS.

create table public.ingredients (
  id          text primary key,
  name        text not null,
  category    text not null check (category in ('Meat', 'Seafood', 'Vegetables', 'Other Ingredients')),
  -- The unit the market sells it in; prices are per one of these.
  unit        text not null,
  -- Shown in the Planner's "What's in your kitchen?" picker.
  in_picker   boolean not null default true
);

-- Every price ever recorded, so prices can be tracked over time.
create table public.prices (
  id             bigint generated always as identity primary key,
  ingredient_id  text not null references public.ingredients (id) on delete cascade,
  price          numeric(10, 2) not null check (price >= 0),
  market         text not null default '',
  recorded_on    date not null default current_date
);

create index prices_ingredient_recorded_idx on public.prices (ingredient_id, recorded_on desc, id desc);

-- The latest price of each ingredient; this is what the app reads.
create view public.current_prices
with (security_invoker = true) as
select distinct on (ingredient_id)
  ingredient_id, price, market, recorded_on
from public.prices
order by ingredient_id, recorded_on desc, id desc;

create table public.dishes (
  id             text primary key,
  name           text not null,
  description    text not null default '',
  image_url      text,
  meal           text not null check (meal in ('Breakfast', 'Lunch', 'Dinner', 'Merienda')),
  servings       integer not null check (servings > 0),
  prep_minutes   integer not null check (prep_minutes >= 0),
  cook_minutes   integer not null check (cook_minutes >= 0),
  difficulty     text not null check (difficulty in ('Easy', 'Moderate', 'Advanced')),
  -- A hand-set cost. Null means the app works the cost out from current prices.
  cost_override  numeric(10, 2) check (cost_override >= 0),
  steps          text[] not null default '{}',
  tips           text[] not null default '{}',
  sort_order     integer not null default 0
);

create table public.dish_ingredients (
  dish_id        text not null references public.dishes (id) on delete cascade,
  ingredient_id  text not null references public.ingredients (id),
  quantity       numeric(10, 3) not null check (quantity > 0),
  unit           text not null,
  position       integer not null default 0,
  primary key (dish_id, ingredient_id)
);

create table public.dish_tags (
  dish_id   text not null references public.dishes (id) on delete cascade,
  tag       text not null,
  position  integer not null default 0,
  primary key (dish_id, tag)
);

create index dish_tags_tag_idx on public.dish_tags (tag);

-- Read-only for everyone using the app.
alter table public.ingredients      enable row level security;
alter table public.prices           enable row level security;
alter table public.dishes           enable row level security;
alter table public.dish_ingredients enable row level security;
alter table public.dish_tags        enable row level security;

create policy "Anyone can read ingredients"      on public.ingredients      for select to anon, authenticated using (true);
create policy "Anyone can read prices"           on public.prices           for select to anon, authenticated using (true);
create policy "Anyone can read dishes"           on public.dishes           for select to anon, authenticated using (true);
create policy "Anyone can read dish ingredients" on public.dish_ingredients for select to anon, authenticated using (true);
create policy "Anyone can read dish tags"        on public.dish_tags        for select to anon, authenticated using (true);

grant select on public.ingredients, public.prices, public.current_prices,
  public.dishes, public.dish_ingredients, public.dish_tags to anon, authenticated;
