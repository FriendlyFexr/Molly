-- Brimstone lineup packs — one-time Supabase setup (safe to run again).
-- Supabase dashboard → SQL Editor → New query → paste this whole file → Run.
--
-- Owner account email is set below (jonniechuah12@gmail.com).
-- The owner can mark packs "Fexr Verified" and delete any pack.
-- Everyone else needs an account to upload; the name on a pack is their account username
-- and the database enforces that it matches. Users can delete only their own packs.

create or replace function public.is_owner() returns boolean
language sql stable as $$
  select coalesce(auth.jwt() ->> 'email', '') = 'jonniechuah12@gmail.com'
$$;

-- usernames ------------------------------------------------------------
create table if not exists public.profiles (
  user_id    uuid primary key default auth.uid() references auth.users(id) on delete cascade,
  username   text not null,
  created_at timestamptz not null default now()
);
-- username rules: 3-20 chars, only letters/numbers/_/-, at most 4 digits
alter table public.profiles drop constraint if exists profiles_username_check;
alter table public.profiles drop constraint if exists profiles_username_rules;
alter table public.profiles add constraint profiles_username_rules check (
  username ~ '^[A-Za-z0-9_-]{3,20}$' and char_length(regexp_replace(username, '[^0-9]', '', 'g')) <= 4);
create unique index if not exists profiles_username_lower on public.profiles (lower(username));
alter table public.profiles enable row level security;
drop policy if exists "read profiles"    on public.profiles;
drop policy if exists "create own profile" on public.profiles;
create policy "read profiles" on public.profiles for select using (true);
-- one username per account, never editable; only "FriendlyFexr" (also with _ or - in it) is reserved for the owner
create policy "create own profile" on public.profiles for insert to authenticated
  with check (user_id = auth.uid() and (lower(username) !~ '^friendly[_-]*fexr$' or public.is_owner()));
grant select on public.profiles to anon, authenticated;
grant insert on public.profiles to authenticated;

-- packs ----------------------------------------------------------------
create table if not exists public.packs (
  id          uuid primary key default gen_random_uuid(),
  created_at  timestamptz not null default now(),
  title       text not null check (char_length(title)  between 1 and 80),
  author      text not null check (char_length(author) between 1 and 40),
  description text not null default '' check (char_length(description) <= 500),
  agents      text[] not null default '{}' check (cardinality(agents) <= 12),
  maps        text[] not null default '{}' check (cardinality(maps)   <= 20),
  lineups     jsonb  not null check (
                jsonb_typeof(lineups) = 'array'
                and jsonb_array_length(lineups) between 1 and 100
                and octet_length(lineups::text) < 300000),
  lineup_count int generated always as (jsonb_array_length(lineups)) stored,
  verified    boolean not null default false,
  downloads   int not null default 0
);
alter table public.packs add column if not exists user_id uuid default auth.uid() references auth.users(id) on delete set null;
alter table public.packs enable row level security;

drop policy if exists "anyone can read packs"    on public.packs;
drop policy if exists "anyone can upload packs"  on public.packs;
drop policy if exists "members can upload packs" on public.packs;
drop policy if exists "owner can edit packs"     on public.packs;
drop policy if exists "owner can delete packs"   on public.packs;
drop policy if exists "delete own or owner"      on public.packs;
drop policy if exists "authors can edit own packs" on public.packs;

create policy "anyone can read packs" on public.packs for select using (true);
-- must be signed in, author must equal your username, always starts unverified
create policy "members can upload packs" on public.packs for insert to authenticated
  with check (
    verified = false and downloads = 0 and user_id = auth.uid()
    and author = (select p.username from public.profiles p where p.user_id = auth.uid())
  );
create policy "owner can edit packs"  on public.packs for update to authenticated using (public.is_owner()) with check (public.is_owner());
-- authors may edit their own packs (e.g. swap in more accurate lineups); the row must end up unverified
create policy "authors can edit own packs" on public.packs for update to authenticated
  using (user_id = auth.uid()) with check (user_id = auth.uid() and verified = false);
create policy "delete own or owner"   on public.packs for delete to authenticated using (public.is_owner() or user_id = auth.uid());

revoke insert on public.packs from anon;
grant select on public.packs to anon, authenticated;
grant insert, update, delete on public.packs to authenticated;

-- guard on edits: only the owner may change verified/downloads/author/owner; any edit by an author removes the verified tag
create or replace function public.packs_guard() returns trigger language plpgsql as $$
begin
  if current_setting('app.bump', true) = '1' then return new; end if;   -- the download counter below
  if public.is_owner() then return new; end if;
  new.id := old.id; new.user_id := old.user_id; new.author := old.author;
  new.created_at := old.created_at; new.downloads := old.downloads;
  new.verified := false;
  return new;
end $$;
drop trigger if exists packs_guard on public.packs;
create trigger packs_guard before update on public.packs for each row execute function public.packs_guard();

-- download counter: anyone can bump it, nothing else
create or replace function public.bump_downloads(p uuid) returns void
language plpgsql security definer set search_path = public as $$
begin
  perform set_config('app.bump', '1', true);
  update public.packs set downloads = downloads + 1 where id = p;
  perform set_config('app.bump', '', true);
end $$;
grant execute on function public.bump_downloads(uuid) to anon, authenticated;
