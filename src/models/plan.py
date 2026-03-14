"""Plan data models"""
from enum import Enum
from typing import List, Dict, Optional, Any
from datetime import datetime
from pydantic import BaseModel, Field
from .task import Task


class PlanStatus(str, Enum):
    """Plan execution status"""
    PENDING_APPROVAL = "pending_approval"
    APPROVED = "approved"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"


class Contract(BaseModel):
    """Contract between tasks"""
    from_task: str
    to_task: str
    interface: str
    format: str


class FailureMode(BaseModel):
    """Pre-mortem failure mode"""
    scenario: str
    likelihood: str
    impact: str
    mitigation: str


class PreMortem(BaseModel):
    """Pre-mortem analysis"""
    overall_risk_level: str  # low | medium | high
    critical_failure_modes: List[FailureMode] = Field(default_factory=list)
    assumptions: List[str] = Field(default_factory=list)


class PlanMetrics(BaseModel):
    """Plan metrics for multi-plan selection"""
    wave_1_task_count: int
    total_dependencies: int
    risk_score: str  # low | medium | high


class ImplementationSpec(BaseModel):
    """Implementation specification"""
    code_structure: str
    affected_areas: List[str]
    component_details: List[Dict[str, Any]]
    dependencies: List[Dict[str, str]]
    integration_points: List[str]


class Plan(BaseModel):
    """Plan definition matching plan.yaml structure"""
    
    plan_id: str
    objective: str
    created_at: str = Field(default_factory=lambda: datetime.now().isoformat())
    created_by: str = "gem-planner"
    status: PlanStatus = PlanStatus.PENDING_APPROVAL
    research_confidence: Optional[str] = None  # high | medium | low
    
    plan_metrics: Optional[PlanMetrics] = None
    tldr: str = ""
    open_questions: List[str] = Field(default_factory=list)
    pre_mortem: Optional[PreMortem] = None
    implementation_specification: Optional[ImplementationSpec] = None
    contracts: List[Contract] = Field(default_factory=list)
    tasks: List[Task] = Field(default_factory=list)
    
    def get_tasks_by_wave(self, wave: int) -> List[Task]:
        """Get all tasks for a specific wave"""
        return [task for task in self.tasks if task.wave == wave]
    
    def get_pending_tasks(self, wave: int, completed_task_ids: set[str]) -> List[Task]:
        """Get pending tasks for a wave that are ready to execute"""
        wave_tasks = self.get_tasks_by_wave(wave)
        return [
            task for task in wave_tasks
            if task.status == "pending" and task.is_ready(completed_task_ids)
        ]
    
    def get_max_wave(self) -> int:
        """Get the maximum wave number"""
        return max((task.wave for task in self.tasks), default=0)
    
    def get_task_by_id(self, task_id: str) -> Optional[Task]:
        """Get task by ID"""
        for task in self.tasks:
            if task.id == task_id:
                return task
        return None
    
    def update_task_status(self, task_id: str, status: str, **kwargs) -> bool:
        """Update task status and optional fields"""
        task = self.get_task_by_id(task_id)
        if task:
            task.status = status
            for key, value in kwargs.items():
                if hasattr(task, key):
                    setattr(task, key, value)
            return True
        return False
    
    def get_contracts_for_task(self, task_id: str) -> List[Contract]:
        """Get contracts where task is producer or consumer"""
        return [
            contract for contract in self.contracts
            if contract.from_task == task_id or contract.to_task == task_id
        ]
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for YAML serialization"""
        data = self.model_dump(exclude_none=True, by_alias=True)
        
        # Convert enums to strings
        if "status" in data:
            data["status"] = data["status"] if isinstance(data["status"], str) else data["status"].value
        
        # Convert task enums
        if "tasks" in data:
            for task in data["tasks"]:
                if "status" in task:
                    task["status"] = task["status"] if isinstance(task["status"], str) else task["status"].value
                if "priority" in task:
                    task["priority"] = task["priority"] if isinstance(task["priority"], str) else task["priority"].value
        
        return data
