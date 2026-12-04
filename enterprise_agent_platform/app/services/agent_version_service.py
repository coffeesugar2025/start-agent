import hashlib
import json
from typing import Any


def calculate_config_hash(
    config: dict[str, Any],
) -> str:
    canonical_config = json.dumps(
        config,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    )

    return hashlib.sha256(
        canonical_config.encode("utf-8")
    ).hexdigest()


from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.models.agent_definition import AgentDefinition
from app.database.models.agent_version import AgentVersion
from app.schemas.agent import AgentVersionCreate, AgentVersionConfig


# Service 创建版本时要做四件事：
# 1. 验证 Agent 是否属于当前租户。
# 2. 验证 Agent 是否启用。
# 3. 验证配置。
# 4. 计算配置哈希并保存 Draft
async def create_agent_version(
    session: AsyncSession,
    tenant_id,
    agent_id,
    payload: AgentVersionCreate,
) -> AgentVersion:

    async with session.begin():

        agent = await session.scalar(
            select(AgentDefinition).where(
                AgentDefinition.id == agent_id,
                AgentDefinition.tenant_id == tenant_id,
            )
        )

        if agent is None:
            raise ValueError("Agent not found")

        if not agent.is_enabled:
            raise ValueError("Agent is disabled")

        config_data = payload.config.model_dump(
            mode="json"
        )

        config_hash = calculate_config_hash(
            config_data
        )

        version = AgentVersion(
            agent_definition_id=agent.id,
            version=payload.version,
            status="draft",
            config=config_data,
            config_schema_version=1,
            config_hash=config_hash,
            changelog=payload.changelog,
            is_default=False,
        )

        session.add(version)
        await session.flush()

        return version

import hmac
from datetime import UTC, datetime

from sqlalchemy import select

from app.database.models.agent_definition import AgentDefinition
from app.database.models.agent_version import AgentVersion

# 发布操作必须保证：
# - 版本当前为 Draft。
# - Agent 仍然启用。
# - 配置已经通过 Schema 校验。
# - 配置哈希与保存内容一致。
# - 发布时间被记录。
# - 如果设置为默认版本，原默认版本必须先取消。
async def publish_agent_version(
    session: AsyncSession,
    tenant_id,
    agent_id,
    version_id,
    make_default: bool = False,
) -> AgentVersion:

    async with session.begin():

        # 锁定 Agent，避免同一个 Agent 的并发发布
        agent = await session.scalar(
            select(AgentDefinition)
            .where(
                AgentDefinition.id == agent_id,
                AgentDefinition.tenant_id == tenant_id,
            )
            .with_for_update()
        )

        if agent is None:
            raise ValueError("Agent not found")

        if not agent.is_enabled:
            raise ValueError("Agent is disabled")

        version = await session.scalar(
            select(AgentVersion)
            .where(
                AgentVersion.id == version_id,
                AgentVersion.agent_definition_id == agent.id,
            )
            .with_for_update()
        )

        if version is None:
            raise ValueError("Agent version not found")

        if version.status != "draft":
            raise ValueError(
                "Only draft versions can be published"
            )

        # 再次验证配置结构
        AgentVersionConfig.model_validate(
            version.config
        )

        # 验证配置哈希
        actual_hash = calculate_config_hash(
            version.config
        )

        if not hmac.compare_digest(
            actual_hash,
            version.config_hash,
        ):
            raise ValueError("Config hash mismatch")

        if make_default:
            current_default = await session.scalar(
                select(AgentVersion)
                .where(
                    AgentVersion.agent_definition_id == agent.id,
                    AgentVersion.is_default.is_(True),
                )
                .with_for_update()
            )

            if current_default is not None:
                current_default.is_default = False

                # 先执行取消默认的 UPDATE，
                # 再设置新版本为默认，避免唯一索引冲突
                await session.flush()

        version.status = "published"
        version.published_at = datetime.now(UTC)
        version.is_default = make_default

        await session.flush()

        return version

# 如果废弃的是默认版本，后续 Registry 应要求明确选择其他 Published
# 版本，而不是自动把 Draft 版本提升为默认版本。
async def deprecate_agent_version(
    session: AsyncSession,
    tenant_id,
    agent_id,
    version_id,
) -> AgentVersion:

    async with session.begin():

        agent = await session.scalar(
            select(AgentDefinition)
            .where(
                AgentDefinition.id == agent_id,
                AgentDefinition.tenant_id == tenant_id,
            )
            .with_for_update()
        )

        if agent is None:
            raise ValueError("Agent not found")

        version = await session.scalar(
            select(AgentVersion)
            .where(
                AgentVersion.id == version_id,
                AgentVersion.agent_definition_id == agent.id,
            )
            .with_for_update()
        )

        if version is None:
            raise ValueError("Agent version not found")

        if version.status != "published":
            raise ValueError(
                "Only published versions can be deprecated"
            )

        version.status = "deprecated"
        version.is_default = False

        await session.flush()

        return version