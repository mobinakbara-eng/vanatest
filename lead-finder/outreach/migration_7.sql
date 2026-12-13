-- migration_7: Kleinanzeigen requests are sent by the n8n bot, so they leave the owner digest
create or replace function public.dop_next_batch(max_leads integer default 200)
 returns jsonb language sql set search_path to 'public' as $function$
  select jsonb_build_object(
    'rules', (select coalesce(jsonb_agg(to_jsonb(r) || jsonb_build_object('daily_cap', coalesce(e.daily_cap, r.daily_cap))), '[]')
              from dop_country_rules r left join dop_effective_caps() e on e.country = r.country where r.enabled),
    'suppression', (select coalesce(jsonb_agg(value), '[]') from dop_suppression),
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
        order by score desc nulls last limit 20) p),
    -- platform requests (Kleinanzeigen, Upwork, Freelancer ...): the owner answers them in the app, so they come as a digest
    'digest', (select coalesce(jsonb_agg(to_jsonb(p) order by p.score desc nulls last), '[]') from (
        select id, platform, url, title, country, budget, score, summary, proposal from dop_projects p
        where status = 'new' and contact_email is null and proposal is not null and score >= 60
          and platform <> 'kleinanzeigen.de'
          and created_at > now() - interval '3 days'
        order by score desc nulls last limit 12) p)
  ) $function$;
