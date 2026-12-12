-- 2026-12-12 late (owner): start at 35 a day, not 20; only companies with real potential.
update public.dop_ramp set steps = array[35,50,65,80], note = 'owner 2026-12-12: start 35/day, then 50, 65, 80 from one address' where id = 1;
alter table public.dop_leads add column if not exists fit_score int check (fit_score between 0 and 100);
alter table public.dop_leads add column if not exists fit_reason text;

create or replace function public.dop_next_batch(max_leads int default 200) returns jsonb
language sql security invoker set search_path = public as $$
  select jsonb_build_object(
    'rules', (select coalesce(jsonb_agg(to_jsonb(r) || jsonb_build_object('daily_cap', coalesce(e.daily_cap, r.daily_cap))), '[]')
              from dop_country_rules r left join dop_effective_caps() e on e.country = r.country where r.enabled),
    'suppression', (select coalesce(jsonb_agg(value), '[]') from dop_suppression),
    -- best potential first; below 70 is never sent
    'leads', (select coalesce(jsonb_agg(to_jsonb(l) order by l.fit_score desc, l.created_at), '[]') from (
        select l.* from dop_leads l join dop_country_rules r on r.country = l.country and r.enabled
        where l.status = 'ready' and l.legal_status = 'ok' and l.subject is not null and l.body is not null
          and l.fit_score >= 70
          and not exists (select 1 from dop_suppression s where s.value in (l.email, '@' || l.domain))
        order by l.fit_score desc, l.created_at limit max_leads) l),
    'projects', (select coalesce(jsonb_agg(to_jsonb(p) order by p.score desc nulls last), '[]') from (
        select * from dop_projects p
        where status = 'new' and contact_email is not null and proposal is not null and reply_subject is not null
          and created_at > now() - interval '5 days'
          and not exists (select 1 from dop_suppression s where s.value in (lower(p.contact_email), '@' || split_part(lower(p.contact_email), '@', 2)))
        order by score desc nulls last limit 20) p)
  ) $$;
revoke all on function public.dop_next_batch(int) from anon, authenticated, public;
grant execute on function public.dop_next_batch(int) to service_role;
