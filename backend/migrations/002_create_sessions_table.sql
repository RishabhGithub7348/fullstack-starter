CREATE TABLE IF NOT EXISTS sessions (
    id             BIGSERIAL PRIMARY KEY,
    session_pid    VARCHAR(40) NOT NULL UNIQUE,
    user_id        BIGINT      NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    ip_address     INET,
    user_agent     TEXT,
    is_active      BOOLEAN     NOT NULL DEFAULT TRUE,
    expires_at     TIMESTAMPTZ NOT NULL,
    created_at     TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    last_active_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_sessions_user_id     ON sessions (user_id);
CREATE INDEX IF NOT EXISTS idx_sessions_session_pid ON sessions (session_pid);
CREATE INDEX IF NOT EXISTS idx_sessions_expires     ON sessions (expires_at);
