CREATE TABLE tenants (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    name VARCHAR(200) NOT NULL,

    slug VARCHAR(100) NOT NULL,

    is_active BOOLEAN NOT NULL DEFAULT TRUE,

    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    CONSTRAINT uq_tenants_slug UNIQUE (slug),

    CONSTRAINT ck_tenants_slug_format
        CHECK (slug ~ '^[a-z0-9-]+$')
);

CREATE TABLE agent_definitions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    tenant_id UUID NOT NULL,

    name VARCHAR(200) NOT NULL,

    slug VARCHAR(100) NOT NULL,

    description TEXT,

    category VARCHAR(100) NOT NULL DEFAULT 'general',

    is_enabled BOOLEAN NOT NULL DEFAULT TRUE,

    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    CONSTRAINT fk_agent_definitions_tenant
        FOREIGN KEY (tenant_id)
        REFERENCES tenants(id)
        ON DELETE RESTRICT,

    CONSTRAINT uq_agent_definitions_tenant_slug
        UNIQUE (tenant_id, slug),

    CONSTRAINT ck_agent_definitions_slug_format
        CHECK (slug ~ '^[a-z0-9-]+$')
);

CREATE INDEX ix_agent_definitions_tenant_id
    ON agent_definitions(tenant_id);

CREATE TABLE agent_versions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    agent_definition_id UUID NOT NULL,

    version VARCHAR(50) NOT NULL,

    status VARCHAR(20) NOT NULL DEFAULT 'draft',

    config JSONB NOT NULL,

    config_schema_version INTEGER NOT NULL DEFAULT 1,

    config_hash VARCHAR(64) NOT NULL,

    changelog TEXT,

    is_default BOOLEAN NOT NULL DEFAULT FALSE,

    published_at TIMESTAMPTZ,

    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    CONSTRAINT fk_agent_versions_definition
        FOREIGN KEY (agent_definition_id)
        REFERENCES agent_definitions(id)
        ON DELETE RESTRICT,

    CONSTRAINT uq_agent_versions_agent_version
        UNIQUE (agent_definition_id, version),

    CONSTRAINT ck_agent_versions_status
        CHECK (status IN ('draft', 'published', 'deprecated')),

    CONSTRAINT ck_agent_versions_schema_version
        CHECK (config_schema_version >= 1),

    CONSTRAINT ck_agent_versions_default_status
        CHECK (is_default = FALSE OR status = 'published'),

    CONSTRAINT ck_agent_versions_published_at
        CHECK (status = 'draft' OR published_at IS NOT NULL)
);
CREATE INDEX ix_agent_versions_agent_status
    ON agent_versions(agent_definition_id, status);

CREATE UNIQUE INDEX uq_agent_versions_default
    ON agent_versions(agent_definition_id)
    WHERE is_default = TRUE;

CREATE OR REPLACE FUNCTION protect_agent_version_immutability()
RETURNS TRIGGER AS $$
BEGIN
    -- 已发布或已废弃版本的配置内容不可修改
    IF OLD.status IN ('published', 'deprecated') THEN

        IF NEW.version IS DISTINCT FROM OLD.version
            OR NEW.config IS DISTINCT FROM OLD.config
            OR NEW.config_schema_version
                IS DISTINCT FROM OLD.config_schema_version
            OR NEW.config_hash IS DISTINCT FROM OLD.config_hash
            OR NEW.changelog IS DISTINCT FROM OLD.changelog
        THEN
            RAISE EXCEPTION
                'Published agent version configuration is immutable';
        END IF;

    END IF;

    -- 限制状态流转
    IF OLD.status = 'draft'
        AND NEW.status NOT IN ('draft', 'published')
    THEN
        RAISE EXCEPTION 'Invalid agent version transition';
    END IF;

    IF OLD.status = 'published'
        AND NEW.status NOT IN ('published', 'deprecated')
    THEN
        RAISE EXCEPTION 'Invalid agent version transition';
    END IF;

    IF OLD.status = 'deprecated'
        AND NEW.status <> 'deprecated'
    THEN
        RAISE EXCEPTION 'Deprecated version cannot be reactivated';
    END IF;

    RETURN NEW;
END;
$$ LANGUAGE plpgsql;


CREATE TRIGGER trg_agent_version_immutability
BEFORE UPDATE ON agent_versions
FOR EACH ROW
EXECUTE FUNCTION protect_agent_version_immutability();

CREATE TABLE agent_tasks (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    tenant_id UUID NOT NULL,

    agent_definition_id UUID NOT NULL,

    agent_version_id UUID NOT NULL,

    name VARCHAR(200) NOT NULL,

    status VARCHAR(30) NOT NULL DEFAULT 'pending',

    input JSONB NOT NULL,

    result JSONB,

    error_code VARCHAR(100),

    error_message TEXT,

    idempotency_key VARCHAR(128),

    request_hash VARCHAR(64) NOT NULL,

    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    started_at TIMESTAMPTZ,

    completed_at TIMESTAMPTZ,

    CONSTRAINT fk_agent_tasks_tenant_agent
        FOREIGN KEY (agent_definition_id, tenant_id)
        REFERENCES agent_definitions(id, tenant_id)
        ON DELETE RESTRICT,

    CONSTRAINT fk_agent_tasks_agent_version
        FOREIGN KEY (agent_version_id, agent_definition_id)
        REFERENCES agent_versions(id, agent_definition_id)
        ON DELETE RESTRICT,

    CONSTRAINT ck_agent_tasks_status
        CHECK (
            status IN (
                'pending',
                'queued',
                'running',
                'succeeded',
                'failed',
                'cancel_requested',
                'cancelled'
            )
        ),

    CONSTRAINT ck_agent_tasks_completed_at
        CHECK (
            status NOT IN ('succeeded', 'failed', 'cancelled')
            OR completed_at IS NOT NULL
        ),

    CONSTRAINT ck_agent_tasks_started_at
        CHECK (
            status NOT IN (
                'running',
                'succeeded',
                'failed',
                'cancel_requested'
            )
            OR started_at IS NOT NULL
        )
);

-- 按租户查询任务
CREATE INDEX ix_agent_tasks_tenant_created
ON agent_tasks(tenant_id, created_at DESC);

-- 按状态查询待调度任务
CREATE INDEX ix_agent_tasks_status_created
ON agent_tasks(status, created_at);

-- 按 Agent 查询任务
CREATE INDEX ix_agent_tasks_agent_created
ON agent_tasks(agent_definition_id, created_at DESC);

-- 同一个租户下，幂等键不能重复
CREATE UNIQUE INDEX uq_agent_tasks_tenant_idempotency
ON agent_tasks(tenant_id, idempotency_key)
WHERE idempotency_key IS NOT NULL;

ALTER TABLE agent_definitions
ADD CONSTRAINT uq_agent_definitions_id_tenant
UNIQUE (id, tenant_id);

ALTER TABLE agent_versions
ADD CONSTRAINT uq_agent_versions_id_agent
UNIQUE (id, agent_definition_id);


CREATE TABLE task_executions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    task_id UUID NOT NULL
        REFERENCES agent_tasks(id),

    sequence_no INTEGER NOT NULL,

    status VARCHAR(30) NOT NULL DEFAULT 'PENDING',

    max_attempts INTEGER NOT NULL DEFAULT 3,
    attempt_count INTEGER NOT NULL DEFAULT 0,

    timeout_seconds INTEGER NOT NULL DEFAULT 600,

    started_at TIMESTAMPTZ,
    completed_at TIMESTAMPTZ,

    next_retry_at TIMESTAMPTZ,

    error_code VARCHAR(100),
    error_message TEXT,

    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    CONSTRAINT uq_task_executions_sequence
        UNIQUE (task_id, sequence_no),

    CONSTRAINT ck_task_executions_status
        CHECK (
            status IN (
                'PENDING',
                'RUNNING',
                'RETRY_WAIT',
                'SUCCEEDED',
                'FAILED',
                'CANCEL_REQUESTED',
                'CANCELLED'
            )
        ),

    CONSTRAINT ck_task_executions_attempts
        CHECK (
            max_attempts > 0
            AND attempt_count >= 0
            AND attempt_count <= max_attempts
        ),

    CONSTRAINT ck_task_executions_timeout
        CHECK (timeout_seconds > 0),

    CONSTRAINT ck_task_executions_time
        CHECK (
            completed_at IS NULL
            OR (
                started_at IS NOT NULL
                AND completed_at >= started_at
            )
        )
);
CREATE INDEX ix_task_executions_task_id
ON task_executions(task_id);

CREATE INDEX ix_task_executions_status
ON task_executions(status);

CREATE INDEX ix_task_executions_retry
ON task_executions(next_retry_at)
WHERE status = 'RETRY_WAIT';
CREATE UNIQUE INDEX uq_task_executions_active
ON task_executions(task_id)
WHERE status IN (
    'PENDING',
    'RUNNING',
    'RETRY_WAIT',
    'CANCEL_REQUESTED'
);

CREATE TABLE task_attempts (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    execution_id UUID NOT NULL
        REFERENCES task_executions(id),

    attempt_no INTEGER NOT NULL,

    status VARCHAR(30) NOT NULL DEFAULT 'RUNNING',

    worker_id VARCHAR(200),

    retryable BOOLEAN NOT NULL DEFAULT FALSE,

    error_code VARCHAR(100),
    error_message TEXT,

    started_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    completed_at TIMESTAMPTZ,

    heartbeat_at TIMESTAMPTZ,
    lease_expires_at TIMESTAMPTZ,

    duration_ms BIGINT,

    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    CONSTRAINT uq_task_attempts_number
        UNIQUE (execution_id, attempt_no),

    CONSTRAINT ck_task_attempts_number
        CHECK (attempt_no > 0),

    CONSTRAINT ck_task_attempts_status
        CHECK (
            status IN (
                'RUNNING',
                'SUCCEEDED',
                'FAILED',
                'TIMED_OUT',
                'CANCELLED'
            )
        ),

    CONSTRAINT ck_task_attempts_time
        CHECK (
            completed_at IS NULL
            OR completed_at >= started_at
        ),

    CONSTRAINT ck_task_attempts_duration
        CHECK (
            duration_ms IS NULL
            OR duration_ms >= 0
        )
);
CREATE INDEX ix_task_attempts_execution_id
ON task_attempts(execution_id);

CREATE INDEX ix_task_attempts_status
ON task_attempts(status);

CREATE INDEX ix_task_attempts_worker
ON task_attempts(worker_id);

CREATE INDEX ix_task_attempts_expired_lease
ON task_attempts(lease_expires_at)
WHERE status = 'RUNNING';
CREATE UNIQUE INDEX uq_task_attempts_running
ON task_attempts(execution_id)
WHERE status = 'RUNNING';

CREATE TABLE agent_state_threads (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    tenant_id UUID NOT NULL,
    task_id UUID NOT NULL,
    execution_id UUID NOT NULL,

    thread_id VARCHAR(200) NOT NULL,
    agent_definition_id UUID NOT NULL,
    agent_version_id UUID NOT NULL,

    status VARCHAR(30) NOT NULL DEFAULT 'ACTIVE',

    latest_checkpoint_id VARCHAR(200),

    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    last_checkpoint_at TIMESTAMPTZ,
    expires_at TIMESTAMPTZ,

    CONSTRAINT uq_state_thread_thread_id
        UNIQUE (thread_id),

    CONSTRAINT uq_state_thread_execution
        UNIQUE (tenant_id, execution_id),

    CONSTRAINT ck_state_thread_status
        CHECK (
            status IN (
                'ACTIVE',
                'PAUSED',
                'COMPLETED',
                'FAILED',
                'EXPIRED',
                'DELETED'
            )
        )
);

CREATE INDEX idx_state_threads_tenant
    ON agent_state_threads(tenant_id);

CREATE INDEX idx_state_threads_execution
    ON agent_state_threads(execution_id);

CREATE INDEX idx_state_threads_expiration
    ON agent_state_threads(expires_at)
    WHERE expires_at IS NOT NULL;

CREATE TABLE agent_state_checkpoints (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    tenant_id UUID NOT NULL,
    state_thread_id UUID NOT NULL,

    checkpoint_id VARCHAR(200) NOT NULL,
    parent_checkpoint_id VARCHAR(200),

    checkpoint_ns VARCHAR(200) NOT NULL DEFAULT '',

    checkpoint_type VARCHAR(30) NOT NULL DEFAULT 'AUTO',

    metadata JSONB NOT NULL DEFAULT '{}'::jsonb,

    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    CONSTRAINT fk_state_checkpoints_thread
        FOREIGN KEY (state_thread_id)
        REFERENCES agent_state_threads(id),

    CONSTRAINT uq_state_checkpoint
        UNIQUE (
            state_thread_id,
            checkpoint_ns,
            checkpoint_id
        ),

    CONSTRAINT ck_state_checkpoint_type
        CHECK (
            checkpoint_type IN (
                'AUTO',
                'MANUAL',
                'RECOVERY'
            )
        )
);

CREATE INDEX idx_state_checkpoints_thread_created
    ON agent_state_checkpoints(
        state_thread_id,
        created_at DESC
    );
CREATE TABLE outbox_events (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    tenant_id UUID NOT NULL,

    event_key VARCHAR(255) NOT NULL,

    event_type VARCHAR(100) NOT NULL,

    schema_version INTEGER NOT NULL DEFAULT 1,

    aggregate_type VARCHAR(100) NOT NULL,

    aggregate_id UUID NOT NULL,

    execution_id UUID NULL,

    payload JSONB NOT NULL,

    status VARCHAR(20) NOT NULL DEFAULT 'PENDING',

    attempts INTEGER NOT NULL DEFAULT 0,

    max_attempts INTEGER NOT NULL DEFAULT 10,

    available_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    locked_by VARCHAR(100),

    locked_until TIMESTAMPTZ,

    published_at TIMESTAMPTZ,

    last_error TEXT,

    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    CONSTRAINT uq_outbox_tenant_event_key
        UNIQUE (tenant_id, event_key),

    CONSTRAINT ck_outbox_status
        CHECK (
            status IN (
                'PENDING',
                'PROCESSING',
                'PUBLISHED',
                'FAILED'
            )
        ),

    CONSTRAINT ck_outbox_attempts
        CHECK (attempts >= 0),

    CONSTRAINT ck_outbox_max_attempts
        CHECK (max_attempts > 0),

    CONSTRAINT ck_outbox_schema_version
        CHECK (schema_version > 0),

    CONSTRAINT ck_outbox_lock_fields
        CHECK (
            (
                status = 'PROCESSING'
                AND locked_by IS NOT NULL
                AND locked_until IS NOT NULL
            )
            OR
            (
                status <> 'PROCESSING'
                AND locked_by IS NULL
                AND locked_until IS NULL
            )
        ),

    CONSTRAINT ck_outbox_published_at
        CHECK (
            (status = 'PUBLISHED' AND published_at IS NOT NULL)
            OR
            (status <> 'PUBLISHED' AND published_at IS NULL)
        )
);