-- QUANTEST Supabase setup. Run once in Supabase SQL Editor.
create table if not exists public.profiles (
  id uuid primary key references auth.users(id) on delete cascade,
  email text not null,
  full_name text not null,
  father_name text,
  birthdate date,
  gender text,
  city text,
  country text,
  mobile text,
  profile_picture_url text,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);
alter table public.profiles enable row level security;
drop policy if exists "Users can view own profile" on public.profiles;
drop policy if exists "Users can insert own profile" on public.profiles;
drop policy if exists "Users can update own profile" on public.profiles;
create policy "Users can view own profile" on public.profiles for select to authenticated using (auth.uid() = id);
create policy "Users can insert own profile" on public.profiles for insert to authenticated with check (auth.uid() = id);
create policy "Users can update own profile" on public.profiles for update to authenticated using (auth.uid() = id) with check (auth.uid() = id);
grant select, insert, update on public.profiles to authenticated;

create table if not exists public.exam_attempts (
 id uuid primary key default gen_random_uuid(),
 user_id uuid not null references auth.users(id) on delete cascade,
 exam text not null,
 mode text not null,
 correct_count integer not null check(correct_count >= 0),
 total_questions integer not null check(total_questions > 0),
 percentage numeric(5,2) not null check(percentage between 0 and 100),
 section_scores jsonb not null default '{}'::jsonb,
 review jsonb not null default '[]'::jsonb,
 auto_submitted boolean not null default false,
 created_at timestamptz not null default now()
);
-- Upgrade existing installations that used the earlier GRE/LSAT/SAT/ACT/GMAT-only constraint.
alter table public.exam_attempts drop constraint if exists exam_attempts_exam_check;
alter table public.exam_attempts add constraint exam_attempts_exam_check
  check (exam in ('GMAT','GRE','IELTS','PTE','Duolingo','CSS','NTS','University Entrance Exams'));
create index if not exists exam_attempts_user_created_idx on public.exam_attempts(user_id,created_at desc);
alter table public.exam_attempts enable row level security;
drop policy if exists "Users can read their own exam attempts" on public.exam_attempts;
drop policy if exists "Users can insert their own exam attempts" on public.exam_attempts;
create policy "Users can read their own exam attempts" on public.exam_attempts for select to authenticated using(auth.uid()=user_id);
create policy "Users can insert their own exam attempts" on public.exam_attempts for insert to authenticated with check(auth.uid()=user_id);
grant select,insert on public.exam_attempts to authenticated;

-- Public bucket for profile images. Profile records remain private; only image URLs are public.
insert into storage.buckets(id,name,public,file_size_limit,allowed_mime_types)
values('profile-pictures','profile-pictures',true,2097152,array['image/jpeg','image/png','image/webp'])
on conflict(id) do update set public=true,file_size_limit=2097152,allowed_mime_types=array['image/jpeg','image/png','image/webp'];
drop policy if exists "Users upload own profile picture" on storage.objects;
drop policy if exists "Users update own profile picture" on storage.objects;
create policy "Users upload own profile picture" on storage.objects for insert to authenticated with check(bucket_id='profile-pictures' and (storage.foldername(name))[1]=auth.uid()::text);
create policy "Users update own profile picture" on storage.objects for update to authenticated using(bucket_id='profile-pictures' and (storage.foldername(name))[1]=auth.uid()::text);
