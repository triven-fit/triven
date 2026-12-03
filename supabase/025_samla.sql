-- Samla (Qatar multi-stage race: swim, run, MTB, kayak, MTB, run) as a multisport type.
-- Kayak legs stay sport 'other', labelled by summary.env = 'kayak', so no sport lists change.
alter table public.activities drop constraint if exists activities_multisport_profile_check;
alter table public.activities add constraint activities_multisport_profile_check
  check (multisport_profile in ('triathlon','duathlon','aquathlon','aquabike','swimrun','brick','samla','other'));
