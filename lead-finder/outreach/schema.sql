-- DOP outreach: what the Claude planners find and what n8n ("DOP – Daily Run") sends.
-- Tables live in "public" but are closed: RLS on, no policies, no grants for anon/authenticated.
-- Only the service key (n8n) and the Supabase management API (planners) can read or write them.

create table if not exists public.dop_country_rules (
  country      text primary key,              -- ISO code: US, GB, IE …
  name         text not null,
  status       text not null check (status in ('allowed','corporate_only','conditional','blocked')),
  enabled      boolean not null default false, -- only enabled countries are searched and mailed
  law          text not null,
  conditions   text not null,
  send_window  text,                          -- Berlin time, e.g. '10:00-15:30'
  daily_cap    int not null default 0,
  verified_on  date,
  note         text
);

create table if not exists public.dop_segments (
  id           text primary key,
  name         text not null,
  who          text not null,                 -- whom we look for
  offer        text not null,                 -- what we offer them
  proof        text not null,                 -- only real work, no invented numbers
  enabled      boolean not null default true
);

create table if not exists public.dop_sources (
  id           bigint generated always as identity primary key,
  segment      text not null references public.dop_segments(id),
  kind         text not null check (kind in ('search','directory','job_board','rss','forum','tender','register','other')),
  value        text not null,                 -- search query (with {city}/{country}) or URL
  countries    text[] not null default '{}',
  note         text,
  status       text not null default 'active' check (status in ('active','paused','proposed','rejected')),
  added_by     text not null default 'owner',
  added_at     timestamptz not null default now(),
  last_used    timestamptz,
  found_total  int not null default 0,
  unique (segment, value)
);

create table if not exists public.dop_leads (
  id              bigint generated always as identity primary key,
  segment         text not null references public.dop_segments(id),
  country         text not null references public.dop_country_rules(country),
  company         text not null,
  entity_type     text,                       -- Ltd, LLC, Inc, LLP, plc …
  company_reg     text,                       -- e.g. UK company number, checked at Companies House
  website         text not null,
  domain          text not null,
  email           text not null unique,
  email_found_on  text not null,              -- page on the company's own site that shows the address
  city            text,
  facts           text,                       -- what we really saw on their site (tools, size, focus)
  subject         text,
  body            text,                       -- written by the planner, without footer (n8n adds it)
  legal_status    text not null check (legal_status in ('ok','blocked')),
  legal_reason    text not null,
  source_id       bigint references public.dop_sources(id),
  status          text not null default 'ready' check (status in ('ready','sent','followed','replied','stop','bounced','blocked','skipped')),
  created_at      timestamptz not null default now(),
  sent_at         timestamptz,
  updated_at      timestamptz not null default now(),
  constraint body_len check (body is null or length(body) between 200 and 1500)
);
create index if not exists dop_leads_status on public.dop_leads(status);
create index if not exists dop_leads_domain on public.dop_leads(domain);

create table if not exists public.dop_projects (
  id           bigint generated always as identity primary key,
  platform     text not null,
  url          text not null unique,
  title        text not null,
  country      text,
  budget       text,
  posted_at    timestamptz,
  segment      text,
  score        int,
  summary      text,
  proposal     text,                          -- ready-to-paste reply, the owner sends it himself
  status       text not null default 'new' check (status in ('new','notified','applied','skipped')),
  created_at   timestamptz not null default now()
);

create table if not exists public.dop_suppression (
  value   text primary key,                   -- e-mail address or '@domain'
  reason  text not null,                      -- stop, replied, bounced, owner
  at      timestamptz not null default now()
);

do $$ declare t text; begin
  foreach t in array array['dop_country_rules','dop_segments','dop_sources','dop_leads','dop_projects','dop_suppression'] loop
    execute format('alter table public.%I enable row level security', t);
    execute format('revoke all on public.%I from anon, authenticated, public', t);
  end loop;
end $$;

-- n8n: one call a day gets what is ready
create or replace function public.dop_next_batch(max_leads int default 80) returns jsonb
language sql security invoker set search_path = public as $$
  select jsonb_build_object(
    'rules', (select coalesce(jsonb_agg(to_jsonb(r)), '[]') from dop_country_rules r where enabled),
    'suppression', (select coalesce(jsonb_agg(value), '[]') from dop_suppression),
    'leads', (select coalesce(jsonb_agg(to_jsonb(l) order by l.created_at), '[]') from (
        select l.* from dop_leads l join dop_country_rules r on r.country = l.country and r.enabled
        where l.status = 'ready' and l.legal_status = 'ok' and l.subject is not null and l.body is not null
          and not exists (select 1 from dop_suppression s where s.value in (l.email, '@' || l.domain))
        order by l.created_at limit max_leads) l),
    'projects', (select coalesce(jsonb_agg(to_jsonb(p) order by p.score desc nulls last), '[]') from (
        select * from dop_projects where status = 'new' order by created_at limit 40) p)
  ) $$;

-- n8n: report what happened (sent, followed, replied, stop, bounced, blocked, notified)
create or replace function public.dop_sync(events jsonb) returns int
language plpgsql security invoker set search_path = public as $$
declare e jsonb; n int := 0; begin
  for e in select * from jsonb_array_elements(events) loop
    if e->>'type' = 'notified' then
      update dop_projects set status = 'notified' where id = (e->>'id')::bigint and status = 'new';
    else
      update dop_leads set status = e->>'type', updated_at = now(),
             sent_at = case when e->>'type' = 'sent' then now() else sent_at end
       where email = lower(e->>'email');
      if e->>'type' in ('stop','replied','bounced') then
        insert into dop_suppression(value, reason) values (lower(e->>'email'), e->>'type'),
               ('@' || split_part(lower(e->>'email'), '@', 2), e->>'type') on conflict do nothing;
      end if;
    end if;
    n := n + 1;
  end loop;
  return n;
end $$;
revoke all on function public.dop_next_batch(int), public.dop_sync(jsonb) from anon, authenticated, public;

-- Datenschutz section 6: delete after 12 months without cooperation (suppression list stays)
select cron.unschedule('dop-outreach-retention') where exists (select 1 from cron.job where jobname = 'dop-outreach-retention');
select cron.schedule('dop-outreach-retention', '17 3 * * *', $$
  delete from public.dop_leads where updated_at < now() - interval '12 months';
  delete from public.dop_leads where status in ('skipped','blocked') and updated_at < now() - interval '3 months';
  delete from public.dop_projects where created_at < now() - interval '12 months';
$$);
