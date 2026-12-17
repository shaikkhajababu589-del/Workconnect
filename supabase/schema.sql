-- Work Connect Supabase Schema & Seed Data
-- Run this once in your Supabase Dashboard -> SQL Editor -> New Query

-- 1. Workers table
create table if not exists public.workers (
    id uuid primary key default gen_random_uuid(),
    user_id uuid references auth.users(id) on delete set null,
    name text not null,
    trade text not null,
    category text not null,
    experience integer not null default 1,
    hourly_rate integer not null default 300,
    location text not null,
    radius_km integer not null default 10,
    available boolean not null default true,
    rating numeric(2,1) not null default 5.0,
    jobs_completed integer not null default 1,
    phone text not null,
    alt_phone text default '',
    skills jsonb not null default '[]'::jsonb,
    verified boolean not null default false,
    bio text default '',
    avatar_url text default '',
    id_proof_url text default '',
    name_i18n jsonb default '{}'::jsonb,
    trade_i18n jsonb default '{}'::jsonb,
    location_i18n jsonb default '{}'::jsonb,
    created_at timestamptz not null default now()
);

-- 2. Enable Row Level Security
alter table public.workers enable row level security;

-- Allow everyone (including guests) to browse workers on the Live Radar
drop policy if exists "Public can read workers" on public.workers;
create policy "Public can read workers"
    on public.workers
    for select
    to anon, authenticated
    using (true);

-- Allow authenticated users (and anon for hackathon demo) to register a worker
drop policy if exists "Users can insert workers" on public.workers;
create policy "Users can insert workers"
    on public.workers
    for insert
    to anon, authenticated
    with check (true);

-- Allow authenticated users to update their own worker profile
drop policy if exists "Users can update own worker" on public.workers;
create policy "Users can update own worker"
    on public.workers
    for update
    to authenticated
    using (auth.uid() = user_id)
    with check (auth.uid() = user_id);

-- 3. Storage bucket for worker avatars and ID proof documents
insert into storage.buckets (id, name, public)
values ('worker-docs', 'worker-docs', true)
on conflict (id) do nothing;

drop policy if exists "Public read worker-docs" on storage.objects;
create policy "Public read worker-docs"
    on storage.objects
    for select
    to anon, authenticated
    using (bucket_id = 'worker-docs');

drop policy if exists "Anyone can upload worker-docs" on storage.objects;
create policy "Anyone can upload worker-docs"
    on storage.objects
    for insert
    to anon, authenticated
    with check (bucket_id = 'worker-docs');

-- 4. Seed initial Guntur workers (runs only if table is empty)
insert into public.workers (
    name, trade, category, experience, hourly_rate, location, radius_km,
    available, rating, jobs_completed, phone, skills, verified, bio,
    name_i18n, trade_i18n, location_i18n
)
select * from (
    values
    (
        'Ramesh Kumar',
        'Senior Electrician • 6 yrs exp',
        'Electrician', 6, 350, 'Brodipet, Guntur', 15, true, 4.8, 32, '+919876543210',
        '["House Wiring", "Inverter Setup", "MCB Fix"]'::jsonb,
        true,
        'Certified, punctual, and reliable residential & commercial electrician with full tool set and instant response time.',
        '{"en":"Ramesh Kumar","hi":"रमेश कुमार","te":"రమేష్ కుమార్"}'::jsonb,
        '{"en":"Senior Electrician • 6 yrs exp","hi":"वरिष्ठ इलेक्ट्रीशियन • 6 वर्ष का अनुभव","te":"సీనియర్ ఎలక్ట్రీషియన్ • 6 సం|| అనుభవం"}'::jsonb,
        '{"en":"Brodipet, Guntur","hi":"ब्रोडीपेट, गुंटूर","te":"బ్రోడీపేట, గుంటూరు"}'::jsonb
    ),
    (
        'Siva Prasad',
        'Plumbing Specialist • 4 yrs exp',
        'Plumber', 4, 300, 'Kothapet, Guntur', 10, true, 4.7, 27, '+919848011223',
        '["Pipe Leakage", "Motor Installation", "Tank Cleaning"]'::jsonb,
        true,
        'Fast leak detection, bathroom fittings, and overhead tank plumbing specialist across Guntur.',
        '{"en":"Siva Prasad","hi":"शिव प्रसाद","te":"శివ ప్రసాద్"}'::jsonb,
        '{"en":"Plumbing Specialist • 4 yrs exp","hi":"प्लंबिंग विशेषज्ञ • 4 वर्ष का अनुभव","te":"ప్లంబింగ్ నిపుణుడు • 4 సం|| అనుభవం"}'::jsonb,
        '{"en":"Kothapet, Guntur","hi":"कोठापेट, गुंटूर","te":"కొత్తపేట, గుంటూరు"}'::jsonb
    ),
    (
        'Venkatesh Rao',
        'AC Technician • 7 yrs exp',
        'AC Repair', 7, 450, 'Arundelpet, Guntur', 20, true, 4.9, 54, '+919908877665',
        '["Split AC Service", "Gas Refill", "PCB Repair"]'::jsonb,
        true,
        'Split & inverter AC installation, deep jet servicing, and cooling diagnostics with 30-day service warranty.',
        '{"en":"Venkatesh Rao","hi":"वेंकटेश राव","te":"వెంకటేష్ రావు"}'::jsonb,
        '{"en":"AC Technician • 7 yrs exp","hi":"एसी तकनीशियन • 7 वर्ष का अनुभव","te":"ఏసీ టెక్నీషియన్ • 7 సం|| అనుభవం"}'::jsonb,
        '{"en":"Arundelpet, Guntur","hi":"अरुंडेलपेट, गुंटूर","te":"అరండల్పేట, గుంటూరు"}'::jsonb
    ),
    (
        'Satish Naidu',
        'Masonry & Construction • 5 yrs exp',
        'Carpenter', 5, 400, 'Vidyanagar, Guntur', 12, false, 4.6, 19, '+919440123456',
        '["Tile Fixing", "Waterproofing", "Wall Plastering"]'::jsonb,
        true,
        'Experienced in home renovations, tile work, terrace waterproofing, and structural repair.',
        '{"en":"Satish Naidu","hi":"सतीश नायडू","te":"సతీష్ నాయుడు"}'::jsonb,
        '{"en":"Masonry & Construction • 5 yrs exp","hi":"मिस्त्री और निर्माण कार्य • 5 वर्ष का अनुभव","te":"మేస్త్రీ & నిర్మాణ పనులు • 5 సం|| అనుభవం"}'::jsonb,
        '{"en":"Vidyanagar, Guntur","hi":"विद्यानगर, गुंटूर","te":"విద్యానగర్, గుంటూరు"}'::jsonb
    ),
    (
        'Nageswara Rao',
        'General Plumber • 3 yrs exp',
        'Plumber', 3, 280, 'Lakshmipuram, Guntur', 8, true, 4.5, 14, '+919123456780',
        '["Tap Replacement", "Drainage Unblock", "Pipe Leakage"]'::jsonb,
        true,
        'Quick turnaround for kitchen sink, tap, and drainage plumbing issues.',
        '{"en":"Nageswara Rao","hi":"नागेश्वर राव","te":"నాగేశ్వరరావు"}'::jsonb,
        '{"en":"General Plumber • 3 yrs exp","hi":"सामान्य प्लंबर • 3 वर्ष का अनुभव","te":"జనరల్ ప్లంబర్ • 3 సం|| అనుభవం"}'::jsonb,
        '{"en":"Lakshmipuram, Guntur","hi":"लक्ष्मीपुरम, गुंटूर","te":"లక్ష్మీపురం, గుంటూరు"}'::jsonb
    ),
    (
        'Anil Kumar',
        'Electrical Repairs • 2 yrs exp',
        'Electrician', 2, 250, 'Pattabhipuram, Guntur', 10, false, 4.4, 11, '+919000112233',
        '["Fan & Light Setup", "Switchboard Fix", "House Wiring"]'::jsonb,
        false,
        'Affordable residential electrical troubleshooting, fan/geyser setup, and switchboard repairs.',
        '{"en":"Anil Kumar","hi":"अनिल कुमार","te":"అనిల్ కుమార్"}'::jsonb,
        '{"en":"Electrical Repairs • 2 yrs exp","hi":"इलेक्ट्रिकल मरम्मत • 2 वर्ष का अनुभव","te":"ఎలక్ట్రికల్ రిపేర్లు • 2 సం|| అనుభవం"}'::jsonb,
        '{"en":"Pattabhipuram, Guntur","hi":"पट्टाभिपुरम, गुंटूर","te":"పట్టాభిపురం, గుంటూరు"}'::jsonb
    )
) as seed(
    name, trade, category, experience, hourly_rate, location, radius_km,
    available, rating, jobs_completed, phone, skills, verified, bio,
    name_i18n, trade_i18n, location_i18n
)
where not exists (select 1 from public.workers limit 1);
