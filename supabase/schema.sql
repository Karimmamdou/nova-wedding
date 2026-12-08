-- Nova Wedding: shared invitation publishing (Template 02 pilot)
-- Run once in Supabase SQL Editor for a fresh project.

create table if not exists public.invitations (
  slug text primary key,
  owner_id uuid not null default auth.uid() references auth.users(id) on delete cascade,
  template_id text not null default 'template-02',
  data jsonb not null,
  status text not null default 'published' check (status in ('draft','published')),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

alter table public.invitations enable row level security;
grant usage on schema public to anon, authenticated;
grant select on public.invitations to anon, authenticated;
grant insert, update, delete on public.invitations to authenticated;

drop policy if exists "Authenticated editors can read invitations" on public.invitations;
drop policy if exists "Authenticated editors can insert invitations" on public.invitations;
drop policy if exists "Authenticated editors can update invitations" on public.invitations;
drop policy if exists "Authenticated editors can delete invitations" on public.invitations;
drop policy if exists "Public can read published invitations" on public.invitations;
drop policy if exists "Owners can read their invitations" on public.invitations;
drop policy if exists "Public can read published or owned invitations" on public.invitations;
drop policy if exists "Owners can insert invitations" on public.invitations;
drop policy if exists "Owners can update invitations" on public.invitations;
drop policy if exists "Owners can delete invitations" on public.invitations;

create policy "Public can read published or owned invitations"
on public.invitations for select
to anon, authenticated
using (status = 'published' or owner_id = (select auth.uid()));

create policy "Owners can insert invitations"
on public.invitations for insert
to authenticated
with check (owner_id = (select auth.uid()));

create policy "Owners can update invitations"
on public.invitations for update
to authenticated
using (owner_id = (select auth.uid()))
with check (owner_id = (select auth.uid()));

create policy "Owners can delete invitations"
on public.invitations for delete
to authenticated
using (owner_id = (select auth.uid()));

create index if not exists invitations_owner_id_idx on public.invitations(owner_id);

insert into storage.buckets (id, name, public, file_size_limit)
values ('invitation-media', 'invitation-media', true, 52428800)
on conflict (id) do update
set public = true, file_size_limit = 52428800;

drop policy if exists "Authenticated editors upload invitation media" on storage.objects;
drop policy if exists "Authenticated editors read invitation media" on storage.objects;
drop policy if exists "Authenticated editors update invitation media" on storage.objects;
drop policy if exists "Authenticated editors delete invitation media" on storage.objects;
drop policy if exists "Owners can upload invitation media" on storage.objects;
drop policy if exists "Owners can read invitation media metadata" on storage.objects;
drop policy if exists "Owners can update invitation media" on storage.objects;
drop policy if exists "Owners can delete invitation media" on storage.objects;

create policy "Owners can upload invitation media"
on storage.objects for insert
to authenticated
with check (
  bucket_id = 'invitation-media'
  and exists (
    select 1 from public.invitations i
    where i.slug = (storage.foldername(name))[1]
      and i.owner_id = (select auth.uid())
  )
);

create policy "Owners can read invitation media metadata"
on storage.objects for select
to authenticated
using (
  bucket_id = 'invitation-media'
  and exists (
    select 1 from public.invitations i
    where i.slug = (storage.foldername(name))[1]
      and i.owner_id = (select auth.uid())
  )
);

create policy "Owners can update invitation media"
on storage.objects for update
to authenticated
using (
  bucket_id = 'invitation-media'
  and exists (
    select 1 from public.invitations i
    where i.slug = (storage.foldername(name))[1]
      and i.owner_id = (select auth.uid())
  )
)
with check (
  bucket_id = 'invitation-media'
  and exists (
    select 1 from public.invitations i
    where i.slug = (storage.foldername(name))[1]
      and i.owner_id = (select auth.uid())
  )
);

create policy "Owners can delete invitation media"
on storage.objects for delete
to authenticated
using (
  bucket_id = 'invitation-media'
  and exists (
    select 1 from public.invitations i
    where i.slug = (storage.foldername(name))[1]
      and i.owner_id = (select auth.uid())
  )
);

grant select, insert, update, delete on storage.objects to authenticated;

do $$
begin
  if to_regprocedure('public.rls_auto_enable()') is not null then
    execute 'revoke execute on function public.rls_auto_enable() from public, anon, authenticated';
  end if;
end $$;
