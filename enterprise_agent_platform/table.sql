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