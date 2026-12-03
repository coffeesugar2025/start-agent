# 10_human_in_the_loop.py

import asyncio
import uuid

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Any


# =====================================================
# 1. Enums
# =====================================================

class ApprovalStatus(str, Enum):

    PENDING = "pending"

    APPROVED = "approved"

    REJECTED = "rejected"

    EXPIRED = "expired"

    CANCELLED = "cancelled"

    EXECUTING = "executing"

    SUCCEEDED = "succeeded"

    FAILED = "failed"


class RiskLevel(str, Enum):

    LOW = "low"

    MEDIUM = "medium"

    HIGH = "high"

    CRITICAL = "critical"


# =====================================================
# 2. Action Proposal
# =====================================================

@dataclass
class ActionProposal:

    action_id: str

    action_type: str

    target: str

    environment: str

    reason: str

    risk_level: RiskLevel

    parameters: dict[str, Any] = field(
        default_factory=dict
    )


# =====================================================
# 3. Approval Request
# =====================================================

@dataclass
class ApprovalRequest:

    approval_id: str

    action: ActionProposal

    requested_by: str

    status: ApprovalStatus = ApprovalStatus.PENDING

    approved_by: str | None = None

    approval_comment: str | None = None

    created_at: datetime = field(
        default_factory=lambda: datetime.now(timezone.utc)
    )


# =====================================================
# 4. Risk Engine
# =====================================================

class RiskEngine:

    ACTION_RISK = {

        "query_cpu": RiskLevel.LOW,

        "query_memory": RiskLevel.LOW,

        "clear_cache": RiskLevel.MEDIUM,

        "restart_service": RiskLevel.HIGH,

        "modify_database_config": RiskLevel.HIGH,

        "delete_production_data": RiskLevel.CRITICAL

    }

    def assess(self, action_type):

        return self.ACTION_RISK.get(
            action_type,
            None
        )


# =====================================================
# 5. Policy Engine
# =====================================================

class PolicyEngine:

    FORBIDDEN_ACTIONS = {

        "delete_production_data"

    }

    def evaluate(self, action):

        if action.action_type in self.FORBIDDEN_ACTIONS:

            return {
                "allowed": False,
                "requires_approval": False,
                "reason": "Action is forbidden"
            }

        if action.environment == "production":

            if action.risk_level in (
                RiskLevel.HIGH,
                RiskLevel.CRITICAL
            ):

                return {
                    "allowed": True,
                    "requires_approval": True,
                    "reason": "Production high-risk action"
                }

        if action.risk_level == RiskLevel.LOW:

            return {
                "allowed": True,
                "requires_approval": False,
                "reason": "Low risk action"
            }

        if action.risk_level == RiskLevel.MEDIUM:

            return {
                "allowed": True,
                "requires_approval": True,
                "reason": "Medium risk action"
            }

        return {
            "allowed": True,
            "requires_approval": True,
            "reason": "Default approval required"
        }


# =====================================================
# 6. Approval Store
# =====================================================

class ApprovalStore:

    def __init__(self):

        self.requests = {}

    def save(self, request):

        self.requests[
            request.approval_id
        ] = request

    def get(self, approval_id):

        return self.requests.get(
            approval_id
        )


# =====================================================
# 7. Approval Service
# =====================================================

class ApprovalService:

    def __init__(self, store):

        self.store = store

    def create_request(
        self,
        action,
        requested_by
    ):

        request = ApprovalRequest(

            approval_id=str(uuid.uuid4()),

            action=action,

            requested_by=requested_by

        )

        self.store.save(request)

        return request

    def approve(
        self,
        approval_id,
        reviewer,
        comment=""
    ):

        request = self.store.get(
            approval_id
        )

        if request is None:

            raise ValueError(
                "Approval request not found"
            )

        if request.status != ApprovalStatus.PENDING:

            raise ValueError(
                "Approval request is not pending"
            )

        request.status = ApprovalStatus.APPROVED

        request.approved_by = reviewer

        request.approval_comment = comment

        return request

    def reject(
        self,
        approval_id,
        reviewer,
        comment=""
    ):

        request = self.store.get(
            approval_id
        )

        if request is None:

            raise ValueError(
                "Approval request not found"
            )

        if request.status != ApprovalStatus.PENDING:

            raise ValueError(
                "Approval request is not pending"
            )

        request.status = ApprovalStatus.REJECTED

        request.approved_by = reviewer

        request.approval_comment = comment

        return request


# =====================================================
# 8. Audit Service
# =====================================================

class AuditService:

    def __init__(self):

        self.events = []

    def record(self, event_type, data):

        self.events.append({

            "event_id": str(uuid.uuid4()),

            "event_type": event_type,

            "timestamp": datetime.now(
                timezone.utc
            ).isoformat(),

            "data": data

        })


# =====================================================
# 9. Execution Gateway
# =====================================================

class ExecutionGateway:

    def __init__(self, audit_service):

        self.audit_service = audit_service

    async def execute(self, request):

        if request.status != ApprovalStatus.APPROVED:

            raise PermissionError(
                "Action has not been approved"
            )

        action = request.action

        request.status = ApprovalStatus.EXECUTING

        self.audit_service.record(
            "action_execution_started",
            {
                "action_id": action.action_id,
                "approval_id": request.approval_id
            }
        )

        try:

            # 教学模拟：不连接真实生产服务

            await asyncio.sleep(1)

            result = {
                "status": "success",
                "action": action.action_type,
                "target": action.target
            }

            request.status = ApprovalStatus.SUCCEEDED

            self.audit_service.record(
                "action_execution_succeeded",
                result
            )

            return result

        except Exception:

            request.status = ApprovalStatus.FAILED

            self.audit_service.record(
                "action_execution_failed",
                {
                    "action_id": action.action_id
                }
            )

            raise


# =====================================================
# 10. Agent
# =====================================================

class IncidentAgent:

    def __init__(self, risk_engine):

        self.risk_engine = risk_engine

    def propose_action(self):

        risk_level = self.risk_engine.assess(
            "restart_service"
        )

        if risk_level is None:

            raise ValueError(
                "Unknown action risk"
            )

        return ActionProposal(

            action_id="action-001",

            action_type="restart_service",

            target="order-service",

            environment="production",

            reason="Database connection pool exhaustion",

            risk_level=risk_level,

            parameters={
                "service": "order-service",
                "namespace": "production"
            }

        )


# =====================================================
# 11. HITL Runtime
# =====================================================

class HITLRuntime:

    def __init__(

        self,

        agent,

        policy_engine,

        approval_service,

        execution_gateway

    ):

        self.agent = agent

        self.policy_engine = policy_engine

        self.approval_service = approval_service

        self.execution_gateway = execution_gateway

    async def run(self):

        # 1. Agent 生成操作提案

        action = self.agent.propose_action()

        print("Action Proposal:")
        print(action)

        # 2. Policy 检查

        decision = self.policy_engine.evaluate(
            action
        )

        if not decision["allowed"]:

            print("Action denied:")
            print(decision["reason"])

            return

        # 3. 创建审批请求

        if decision["requires_approval"]:

            request = self.approval_service.create_request(

                action=action,

                requested_by="agent-runtime"

            )

            print("\nApproval Required")

            print(
                "Approval ID:",
                request.approval_id
            )

            print(
                "Action:",
                action.action_type
            )

            print(
                "Target:",
                action.target
            )

            print(
                "Risk:",
                action.risk_level
            )

            # 教学演示：模拟人工审批

            self.approval_service.approve(

                request.approval_id,

                reviewer="admin-001",

                comment="Approved for controlled maintenance"

            )

            print("\nApproval Granted")

        else:

            request = self.approval_service.create_request(

                action=action,

                requested_by="agent-runtime"

            )

            request.status = ApprovalStatus.APPROVED

        # 4. 执行操作

        result = await self.execution_gateway.execute(
            request
        )

        print("\nExecution Result:")
        print(result)


# =====================================================
# 12. Main
# =====================================================

async def main():

    risk_engine = RiskEngine()

    policy_engine = PolicyEngine()

    store = ApprovalStore()

    approval_service = ApprovalService(
        store
    )

    audit_service = AuditService()

    execution_gateway = ExecutionGateway(
        audit_service
    )

    agent = IncidentAgent(
        risk_engine
    )

    runtime = HITLRuntime(

        agent,

        policy_engine,

        approval_service,

        execution_gateway

    )

    await runtime.run()

    print("\nAudit Events:")

    for event in audit_service.events:

        print(event)


if __name__ == "__main__":

    asyncio.run(main())