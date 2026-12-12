-- 2026-12-12 (owner): reach 80 e-mails a day from ONE address (contact@dop-agency.com), step by step,
-- with an automatic brake. No splitting over several addresses/domains.
-- Week 1 (from Mon 2026-12-14): 20/day, week 2: 40, week 3: 60, from week 4: 80.
-- Brake: if in the last 3 days more than 3 % of sent e-mails bounced or got "stop", the cap is halved.
create table if not exists public.dop_ramp (
  id          int primary key default 1 check (id = 1),
  start_date  date not null,
  steps       int[] not null,          -- total e-mails per day for week 1, 2, 3 …; the last value stays
  brake_rate  numeric not null default 0.03,
  note        text
);
alter table public.dop_ramp enable row level security;
revoke all on public.dop_ramp from anon, authenticated, public;
grant select, insert, update on public.dop_ramp to service_role;
insert into public.dop_ramp (id, start_date, steps, note)
values (1, date '2026-12-14', array[20,40,60,80], 'owner 2026-12-12: 80/day from one address, ramped')
on conflict (id) do update set start_date = excluded.start_date, steps = excluded.steps, note = excluded.note;

alter table public.dop_country_rules add column if not exists ramp_share numeric;
update public.dop_country_rules set ramp_share = 0.50 where country = 'US';
update public.dop_country_rules set ramp_share = 0.35 where country = 'GB';
update public.dop_country_rules set ramp_share = 0.15 where country = 'IE';

-- effective cap per enabled country for today
create or replace function public.dop_effective_caps() returns table(country text, daily_cap int, total int, brake boolean)
language sql stable security invoker set search_path = public as $$
  with r as (select * from dop_ramp where id = 1),
  t as (select case when current_date < r.start_date then r.steps[1]
                    else r.steps[least(array_length(r.steps,1), 1 + ((current_date - r.start_date) / 7))] end as total,
               r.brake_rate from r),
  q as (select count(*) filter (where sent_at > now() - interval '3 days') as sent,
               count(*) filter (where status in ('bounced','stop') and updated_at > now() - interval '3 days') as bad
        from dop_leads),
  b as (select (q.sent >= 10 and q.bad::numeric / greatest(q.sent,1) > t.brake_rate) as brake, t.total from q, t)
  select c.country,
         greatest(1, round(b.total * coalesce(c.ramp_share, 0) * case when b.brake then 0.5 else 1 end))::int,
         b.total, b.brake
  from dop_country_rules c, b where c.enabled and coalesce(c.ramp_share, 0) > 0 $$;

create or replace function public.dop_next_batch(max_leads int default 200) returns jsonb
language sql security invoker set search_path = public as $$
  select jsonb_build_object(
    'rules', (select coalesce(jsonb_agg(to_jsonb(r) || jsonb_build_object('daily_cap', coalesce(e.daily_cap, r.daily_cap))), '[]')
              from dop_country_rules r left join dop_effective_caps() e on e.country = r.country where r.enabled),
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
revoke all on function public.dop_next_batch(int), public.dop_effective_caps() from anon, authenticated, public;
grant execute on function public.dop_next_batch(int), public.dop_effective_caps() to service_role;
