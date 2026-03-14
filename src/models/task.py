"""Task data models"""
from enum import Enum
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field


class TaskStatus(str, Enum):
    """Task execution status"""
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"
    BLOCKED = "blocked"


class TaskPriority(str, Enum):
    """Task priority levels"""
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class FailureMode(BaseModel):
    """Failure mode definition"""
    scenario: str
    likelihood: str  # low | medium | high
    impact: str  # low | medium | high | critical
    mitigation: str


class ValidationMatrix(BaseModel):
    """Browser test validation matrix"""
    scenario: str
    steps: List[str]
    expected_result: str


class Task(BaseModel):
    """Task definition matching plan.yaml structure"""
    
    # Core fields
    id: str
    title: str
    description: str
    wave: int
    agent: str
    priority: TaskPriority
    status: TaskStatus
    dependencies: List[str] = Field(default_factory=list)
    context_files: Dict[str, str] = Field(default_factory=dict)
    estimated_effort: str  # small | medium | large
    estimated_files: int = Field(le=3)
    estimated_lines: int = Field(le=500)
    focus_area: Optional[str] = None
    verification: List[str] = Field(default_factory=list)
    acceptance_criteria: List[str] = Field(default_factory=list)
    failure_modes: List[FailureMode] = Field(default_factory=list)
    
    # Agent-specific fields
    tech_stack: Optional[List[str]] = None
    test_coverage: Optional[str] = None
    requires_review: bool = False
    review_depth: Optional[str] = None  # full | standard | lightweight
    review_security_sensitive: bool = False
    validation_matrix: Optional[List[ValidationMatrix]] = None
    environment: Optional[str] = None  # development | staging | production
    requires_approval: bool = False
    devops_security_sensitive: bool = False
    task_type: Optional[str] = None  # walkthrough | documentation | update
    audience: Optional[str] = None
    coverage_matrix: Optional[List[str]] = None
    
    # Execution metadata
    retry_count: int = 0
    execution_details: Optional[Dict[str, Any]] = None
    
    def is_ready(self, completed_tasks: set[str]) -> bool:
        """Check if task dependencies are satisfied"""
        return all(dep in completed_tasks for dep in self.dependencies)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for YAML serialization"""
        data = self.model_dump(exclude_none=True, by_alias=True)
        
        # Convert enums to strings
        if "status" in data:
            data["status"] = data["status"] if isinstance(data["status"], str) else data["status"].value
        if "priority" in data:
            data["priority"] = data["priority"] if isinstance(data["priority"], str) else data["priority"].value
        
        return data
