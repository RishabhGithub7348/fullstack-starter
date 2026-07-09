CREATE TABLE IF NOT EXISTS auth_providers (
    id                BIGSERIAL PRIMARY KEY,
    auth_provider_pid VARCHAR(40)  NOT NULL UNIQUE,
    user_id           BIGINT       NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    provider          VARCHAR(50)  NOT NULL,
    provider_user_id  VARCHAR(255) NOT NULL,
    provider_email    VARCHAR(255),
    provider_metadata JSONB        NOT NULL DEFAULT '{}',
    linked_at         TIMESTAMPTZ  NOT NULL DEFAULT NOW(),
    CONSTRAINT uq_provider_provider_user_id UNIQUE (provider, provider_user_id)
);
CREATE INDEX IF NOT EXISTS idx_auth_providers_user_id ON auth_providers (user_id);
