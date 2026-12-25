-- Account Deletion module schema scaffold
create table if not exists deletion_requests (
  id text primary key,
  module text not null,
  actor_id text not null,
  target_id text,
  payload jsonb not null default '{}'::jsonb,
  status text not null,
  created_at timestamptz not null,
  updated_at timestamptz not null
);
