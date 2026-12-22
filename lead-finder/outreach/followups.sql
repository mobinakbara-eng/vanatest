-- Reference matcher + follow-ups for conversations the OTHER side started (plan items 3 and 4, 2026-12-22).
-- Same protection as the other dop_ tables: RLS on, no policies, no rights for anon/authenticated.
create table if not exists public.dop_references (
  id text primary key, sort int not null, fits text not null, proof_de text not null, proof_en text not null, link_de text, link_en text, note text);
alter table public.dop_references enable row level security;
revoke all on public.dop_references from anon, authenticated;
insert into public.dop_references (id, sort, fits, proof_de, proof_en, link_de, link_en, note) values
('immocare', 1, 'holiday lets, Smoobu/PMS, property management, hospitality, guest messages, WhatsApp, n8n/Make/Zapier automation, AI assistants, process automation of any kind',
 'unsere eigene Ferienwohnungs-Firma ImmoCare4U, deren Gäste-Kommunikation mit Smoobu, Booking.com, Airbnb, WhatsApp und E-Mail automatisch läuft',
 'our own short-term rental business ImmoCare4U, where Smoobu is connected with Booking.com, Airbnb, WhatsApp and e-mail',
 'dop-agency.com/smoobu-automatisierung/', 'dop-agency.com/en/vacation-rental-automation/', 'our OWN business, never "a client"; no numbers'),
('erkan', 2, 'lawyers, tax advisers, doctors, practices, consultants, several languages, 3D or animated websites, fast mobile sites, websites without cookie banner',
 'die Website der Kanzlei Erkan (dreisprachig, mit 3D-Justitia, ohne Cookies)', 'the website of lawyer Ali Erkan in Berlin (three languages, 3D scene, no cookies)',
 'dop-agency.com/referenz-kanzlei-erkan/', 'dop-agency.com/referenz-kanzlei-erkan/', null),
('vana', 3, 'trades, construction, renovation, local services, company websites, relaunch, landing pages, enquiry forms',
 'die Firmenwebsite von VANA Management, einem Berliner Sanierungsbetrieb (Leistungen, Ablauf, Anfrageformular mit sofortiger Bestätigung)',
 'the company website of VANA Management, a Berlin renovation firm (services, process, enquiry form with instant confirmation)',
 'dop-agency.com/referenz-vana-management/', 'dop-agency.com/referenz-vana-management/', null),
('aora', 4, 'web apps, portals, dashboards, SaaS, internal tools, staff planning, databases', 'die Web-App AORA, ein Betriebs-Workspace', 'the AORA web app, a workspace for daily operations',
 'dop-agency.com', 'dop-agency.com/en/', 'say no more than this about the features'),
('maxim', 5, 'restaurants, cafés, food, packaging, branding, logos, menus', 'das Verpackungsdesign der Matcha-Dosen für die Maxim Café Bar und das Branding für Goodtime Coffee',
 'the matcha tin packaging for Maxim Café Bar and the branding for Goodtime Coffee', 'dop-agency.com', 'dop-agency.com/en/', null),
('mouazzen', 6, 'personal brands, coaches, artists, social media', 'das Personal Branding für Omid Mouazzen', 'the personal branding for Omid Mouazzen', 'dop-agency.com', 'dop-agency.com/en/', null)
on conflict (id) do update set sort=excluded.sort, fits=excluded.fits, proof_de=excluded.proof_de, proof_en=excluded.proof_en, link_de=excluded.link_de, link_en=excluded.link_en, note=excluded.note;

-- Who is due for a reminder: we answered (status 'sent') a message that a person sent us, and nothing came back.
-- Stage 1 after 3 days, stage 2 after 7 days, never more. Not for: applications ('apply:'), cold leads, tests,
-- people on the stop list, conversations handed to the owner, and anyone who wrote again or asked to stop.
create or replace view public.dop_followups_due with (security_invoker = true) as
with conv as (
  select i.*, coalesce(nullif(lower(i.from_addr), ''), i.channel || ':' || i.thread_id) as person
  from public.dop_inbox i),
last_sent as (
  select distinct on (person) * from conv
  where status = 'sent' and sent_at is not null and ext_id not like 'fu_:%' and ext_id not like 'apply:%'
  order by person, sent_at desc)
select s.id, s.channel, s.thread_id, s.from_addr, s.from_name, s.subject, s.body, s.answer, s.sent_at, st.stage
from last_sent s
cross join lateral (select case
    when not exists (select 1 from public.dop_inbox f where f.ext_id = 'fu1:' || s.id) and now() >= s.sent_at + interval '3 days' and now() < s.sent_at + interval '6 days' then 1
    when exists (select 1 from public.dop_inbox f where f.ext_id = 'fu1:' || s.id and f.status = 'sent' and f.sent_at < now() - interval '3 days')
     and not exists (select 1 from public.dop_inbox f where f.ext_id = 'fu2:' || s.id) and now() >= s.sent_at + interval '7 days' and now() < s.sent_at + interval '14 days' then 2
  end as stage) st
where st.stage is not null
  and s.channel in ('email', 'form', 'kleinanzeigen')
  and coalesce(s.from_addr, '') not like '%@dop-agency.com'
  and not exists (select 1 from conv n where n.person = s.person and n.id <> s.id and n.ext_id not like 'fu_:%' and coalesce(n.received_at, n.created_at) > s.sent_at)
  and not exists (select 1 from conv o where o.person = s.person and o.status = 'owner')
  -- 'replied' only stops cold mail to people who are already talking to us; every other reason stops reminders too
  and not exists (select 1 from public.dop_suppression x where coalesce(x.reason, '') <> 'replied' and lower(x.value) in (lower(coalesce(s.from_addr, '')), split_part(lower(coalesce(s.from_addr, '')), '@', 2)))
  and not exists (select 1 from public.dop_leads l where lower(l.email) = lower(s.from_addr) and l.status in ('stop', 'bounced'));
revoke all on public.dop_followups_due from anon, authenticated;

-- The only way to queue a reminder: refuses anything that is not due right now. n8n sends it like every other answer.
create or replace function public.dop_followup_add(p_id bigint, p_text text) returns text
language plpgsql set search_path to 'public' as $f$
declare r record;
begin
  select * into r from dop_followups_due where id = p_id;
  if not found then return 'not due'; end if;
  if length(trim(coalesce(p_text, ''))) not between 100 and 900 then return 'text must have 100-900 characters'; end if;
  if r.channel = 'kleinanzeigen' and p_text ~* '(https?:|www\.|@|\.(de|com)\y)' then return 'no links or contact data on Kleinanzeigen'; end if;
  if p_text ~ '\d\s?(€|EUR|Euro|\$|£)' then return 'no prices'; end if;
  insert into dop_inbox (channel, ext_id, thread_id, message_id_header, from_addr, from_name, subject, body, received_at, status, answer, answer_subject, note)
  select i.channel, 'fu' || r.stage || ':' || i.id, i.thread_id, i.message_id_header, i.from_addr, i.from_name, i.subject, i.body, i.received_at, 'answered', trim(p_text), i.answer_subject, 'Erinnerung ' || r.stage
  from dop_inbox i where i.id = p_id on conflict (ext_id) do nothing;
  return 'queued stage ' || r.stage;
end $f$;
revoke all on function public.dop_followup_add(bigint, text) from public, anon, authenticated;
