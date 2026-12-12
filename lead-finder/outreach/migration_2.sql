-- 2026-12-12 (owner): no manual work for the owner. Projects are answered by e-mail automatically,
-- but only where the request itself publishes an e-mail address for replies. The owner only sees replies.
alter table public.dop_projects add column if not exists contact_email text;
alter table public.dop_projects add column if not exists contact_found_on text;
alter table public.dop_projects add column if not exists reply_subject text;
alter table public.dop_projects add column if not exists sent_at timestamptz;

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
        select * from dop_projects p
        where status = 'new' and contact_email is not null and proposal is not null and reply_subject is not null
          and created_at > now() - interval '5 days'
          and not exists (select 1 from dop_suppression s where s.value in (lower(p.contact_email), '@' || split_part(lower(p.contact_email), '@', 2)))
        order by score desc nulls last limit 20) p)
  ) $$;

create or replace function public.dop_sync(events jsonb) returns int
language plpgsql security invoker set search_path = public as $$
declare e jsonb; n int := 0; begin
  for e in select * from jsonb_array_elements(events) loop
    if e->>'type' in ('notified','applied','skipped') and e ? 'id' then
      update dop_projects set status = e->>'type', sent_at = case when e->>'type' = 'applied' then now() else sent_at end
       where id = (e->>'id')::bigint;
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
grant execute on function public.dop_next_batch(int), public.dop_sync(jsonb) to service_role;

-- slow, steady start (owner: not 150 a day, no bursts). Raised step by step later.
update public.dop_country_rules set daily_cap = 10 where country = 'US';
update public.dop_country_rules set daily_cap = 7  where country = 'GB';
update public.dop_country_rules set daily_cap = 3  where country = 'IE';
