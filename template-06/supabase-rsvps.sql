-- Nova Wedding — Template 06 RSVP responses
-- Run this file ONCE in the Supabase SQL Editor for the same project
-- that already contains public.invitations (see the shared schema).
-- All template-06 code changes stay inside the template-06 folder;
-- this script only creates the RSVP table and its row-level policies.

create table if not exists public.rsvps (
  id uuid primary key default gen_random_uuid(),
  invite_slug text not null references public.invitations(slug) on delete cascade,
  template_id text not null default 'template-06'
    check (template_id = 'template-06'),
  guest_name text not null
    check (char_length(btrim(guest_name)) between 1 and 120),
  attending boolean not null,
  guests_count integer not null default 1
    check (guests_count between 0 and 20),
  note text
    check (note is null or char_length(note) <= 1000),
  created_at timestamptz not null default now(),
  check (
    (attending and guests_count between 1 and 20)
    or (not attending and guests_count = 0)
  )
);

alter table public.rsvps enable row level security;

grant usage on schema public to anon, authenticated;
grant insert on public.rsvps to anon, authenticated;
grant select, delete on public.rsvps to authenticated;

drop policy if exists "Guests can RSVP to a published template-06 invitation" on public.rsvps;
drop policy if exists "Owners can read RSVPs for their invitations" on public.rsvps;
drop policy if exists "Owners can delete RSVPs for their invitations" on public.rsvps;

-- Guests (anon) may only insert a reply for a published template-06
-- invitation. They cannot read, update, or delete any replies.
create policy "Guests can RSVP to a published template-06 invitation"
on public.rsvps for insert
to anon, authenticated
with check (
  template_id = 'template-06'
  and exists (
    select 1
    from public.invitations i
    where i.slug = invite_slug
      and i.template_id = 'template-06'
      and i.status = 'published'
  )
);

-- The signed-in invitation owner can view replies in fulla-editor.html.
create policy "Owners can read RSVPs for their invitations"
on public.rsvps for select
to authenticated
using (
  exists (
    select 1
    from public.invitations i
    where i.slug = invite_slug
      and i.owner_id = (select auth.uid())
  )
);

create policy "Owners can delete RSVPs for their invitations"
on public.rsvps for delete
to authenticated
using (
  exists (
    select 1
    from public.invitations i
    where i.slug = invite_slug
      and i.owner_id = (select auth.uid())
  )
);

create index if not exists rsvps_invite_slug_created_at_idx
  on public.rsvps (invite_slug, created_at desc);
