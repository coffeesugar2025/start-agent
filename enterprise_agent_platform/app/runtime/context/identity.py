from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True, slots=True)
class IdentityContext:
    tenant_id: UUID

    # 用户可能为空，例如系统触发的定时任务
    user_id: UUID | None

    # 调用主体，例如 user、service、system
    principal_type: str

    # 已验证的权限集合
    permissions: frozenset[str]

    # 身份来源，例如 jwt、service_token
    auth_source: str