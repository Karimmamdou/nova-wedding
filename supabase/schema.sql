-- Nova Wedding: shared invitation publishing
-- Run this once in Supabase Dashboard > SQL Editor.
create table if not exists public.invitations (
  slug text primary key,
  template_id text not null default 'template-02',
  data jsonb not null,
  status text not null default 'published' check (status in ('draft','published')),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

alter table public.invitations enable row level security;

drop policy if exists "Public can read published invitations" on public.invitations;
create policy "Public can read published invitations"
on public.invitations for select
to anon, authenticated
using (status = 'published');

drop policy if exists "Authenticated editors can insert invitations" on public.invitations;
create policy "Authenticated editors can insert invitations"
on public.invitations for insert
to authenticated
with check (auth.uid() is not null);

drop policy if exists "Authenticated editors can update invitations" on public.invitations;
create policy "Authenticated editors can update invitations"
on public.invitations for update
to authenticated
using (auth.uid() is not null)
with check (auth.uid() is not null);

drop policy if exists "Authenticated editors can delete invitations" on public.invitations;
create policy "Authenticated editors can delete invitations"
on public.invitations for delete
to authenticated
using (auth.uid() is not null);

insert into storage.buckets (id, name, public, file_size_limit)
values ('invitation-media', 'invitation-media', true, 52428800)
on conflict (id) do update set public = true, file_size_limit = 52428800;

drop policy if exists "Authenticated editors upload invitation media" on storage.objects;
create policy "Authenticated editors upload invitation media"
on storage.objects for insert
to authenticated
with check (bucket_id = 'invitation-media' and auth.uid() is not null);

drop policy if exists "Authenticated editors update invitation media" on storage.objects;
create policy "Authenticated editors update invitation media"
on storage.objects for update
to authenticated
using (bucket_id = 'invitation-media' and auth.uid() is not null)
with check (bucket_id = 'invitation-media' and auth.uid() is not null);

drop policy if exists "Authenticated editors delete invitation media" on storage.objects;
create policy "Authenticated editors delete invitation media"
on storage.objects for delete
to authenticated
using (bucket_id = 'invitation-media' and auth.uid() is not null);
