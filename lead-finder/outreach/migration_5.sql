-- 2026-12-12 night: more replies per e-mail at lower cost.
-- followup_body: the planner writes the (single) follow-up per lead, with a new, useful angle.
alter table public.dop_leads add column if not exists followup_body text;
-- dop_learnings: what the supervisor learned from replies; the planners read the newest ones.
create table if not exists public.dop_learnings (
  id         bigserial primary key,
  created_at timestamptz not null default now(),
  segment    text,
  lesson     text not null,
  source     text
);
alter table public.dop_learnings enable row level security;
revoke all on public.dop_learnings from anon, authenticated, public;
grant select, insert, update on public.dop_learnings to service_role;
grant usage on sequence public.dop_learnings_id_seq to service_role;
insert into public.dop_learnings (segment, lesson, source) values
 (null, 'Short wins: keep first e-mails at 50-100 words; the best-performing cold e-mails in large 2026 datasets are under about 80 words.', 'https://instantly.ai/cold-email-benchmark-report-2026'),
 (null, 'About four in ten replies come from follow-ups; a follow-up with a new, useful angle works better than "just checking in".', 'https://instantly.ai/cold-email-benchmark-report-2026; https://hunter.io/the-state-of-cold-email'),
 (null, 'Lead with something useful and free (a short written sketch for their exact workflow), ask for a tiny yes, not a call.', 'https://enterprisedna.co/resources/blog/real-estate-automate-property-owner-acquisition'),
 (null, 'Deep personalisation beats mail merge: one specific, true observation about their business in the first line.', 'https://firstsales.io/sales-guide/vacation-rental-cold-email/');
