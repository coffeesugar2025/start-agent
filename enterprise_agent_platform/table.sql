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