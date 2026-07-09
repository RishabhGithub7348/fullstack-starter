CREATE TABLE IF NOT EXISTS users (
    id               BIGSERIAL PRIMARY KEY,
    user_pid         VARCHAR(40)  NOT NULL UNIQUE,
    provider_user_id VARCHAR(255) NOT NULL UNIQUE,
    email            VARCHAR(255) NOT NULL UNIQUE,
    email_verified   BOOLEAN      NOT NULL DEFAULT FALSE,
    full_name        VARCHAR(255),
    avatar_url       TEXT,
    auth_provider    VARCHAR(50)  NOT NULL,
    password_hash    VARCHAR(255),
    status           VARCHAR(20)  NOT NULL DEFAULT 'active',
    role             VARCHAR(20)  NOT NULL DEFAULT 'member',
    metadata         JSONB        NOT NULL DEFAULT '{}',
    created_at       TIMESTAMPTZ  NOT NULL DEFAULT NOW(),
    updated_at       TIMESTAMPTZ  NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_users_user_pid ON users (user_pid);
CREATE INDEX IF NOT EXISTS idx_users_status  ON users (status);
CREATE INDEX IF NOT EXISTS idx_users_role    ON users (role);
