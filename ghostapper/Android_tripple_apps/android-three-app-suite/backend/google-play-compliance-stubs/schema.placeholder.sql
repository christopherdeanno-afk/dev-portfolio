-- Google Play Compliance Database Placeholder Schema
-- PLACEHOLDER_ONLY. Apply only after adapting names/types to the production database.

CREATE TABLE app_users (
  id TEXT PRIMARY KEY,
  email TEXT UNIQUE NOT NULL,
  display_name TEXT,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  deleted_at TIMESTAMP NULL
);

CREATE TABLE account_deletion_requests (
  id TEXT PRIMARY KEY,
  user_id TEXT NOT NULL REFERENCES app_users(id),
  reason TEXT,
  status TEXT NOT NULL CHECK (status IN ('requested', 'queued', 'completed', 'rejected')),
  requested_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  completed_at TIMESTAMP NULL
);

CREATE TABLE ugc_reports (
  id TEXT PRIMARY KEY,
  reporter_user_id TEXT NOT NULL REFERENCES app_users(id),
  content_id TEXT NOT NULL,
  content_type TEXT NOT NULL,
  reason TEXT NOT NULL,
  details TEXT,
  status TEXT NOT NULL CHECK (status IN ('open', 'reviewing', 'actioned', 'dismissed')),
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE user_blocks (
  blocker_user_id TEXT NOT NULL REFERENCES app_users(id),
  blocked_user_id TEXT NOT NULL REFERENCES app_users(id),
  reason TEXT,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (blocker_user_id, blocked_user_id)
);

CREATE TABLE play_billing_entitlements (
  id TEXT PRIMARY KEY,
  user_id TEXT NOT NULL REFERENCES app_users(id),
  product_id TEXT NOT NULL,
  purchase_token TEXT UNIQUE NOT NULL,
  entitlement_state TEXT NOT NULL CHECK (entitlement_state IN ('active', 'grace_period', 'paused', 'expired', 'revoked')),
  last_google_notification_type TEXT,
  updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- Reviewer account seed. Replace domain/password handling before production.
INSERT INTO app_users (id, email, display_name)
VALUES ('google-play-reviewer-placeholder', 'reviewer@REPLACE_WITH_PRODUCTION_DOMAIN.example', 'Google Play Reviewer')
ON CONFLICT (id) DO NOTHING;
