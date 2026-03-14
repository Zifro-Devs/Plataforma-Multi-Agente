"""Agent response models"""
from enum import Enum
from typing import Optional, Dict, Any
from pydantic import BaseModel


class FailureType(str, Enum):
    """Failure type classification"""
    TRANSIENT = "transient"
    FIXABLE = "fixable"
    NEEDS_REPLAN = "needs_replan"
    ESCALATE = "escalate"


class AgentResponse(BaseModel):
    """Standardized agent response format"""
    
    status: str  # completed | failed | in_progress | needs_revision
    task_id: Optional[str] = None
    plan_id: str
    summary: str  # ≤3 sentences
    failure_type: Optional[FailureType] = None  # Required when status=failed
    variant: Optional[str] = None  # For planner: a | b | c
    extra: Dict[str, Any] = {}
    
    def is_success(self) -> bool:
        """Check if response indicates success"""
        return self.status == "completed"
    
    def is_failure(self) -> bool:
        """Check if response indicates failure"""
        return self.status == "failed"
    
    def needs_retry(self) -> bool:
        """Check if failure is transient and should be retried"""
        return self.is_failure() and self.failure_type == FailureType.TRANSIENT
