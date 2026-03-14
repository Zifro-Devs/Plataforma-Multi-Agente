"""Planner Agent"""
from typing import Optional
from .base import BaseGemAgent
from ..models.agent_response import AgentResponse, FailureType


class PlannerAgent(BaseGemAgent):
    """
    PLANNER: Design DAG-based plans, decompose tasks, identify failure modes.
    Create plan.yaml. Never implement.
    """
    
    def __init__(self):
        instructions = [
            "You are a Planning Specialist",
            "Design DAG-based task plans with waves",
            "Decompose objectives into atomic tasks",
            "Assign waves based on dependencies",
            "Create contracts between tasks",
            "Run pre-mortem analysis for complex plans",
            "Calculate plan metrics for selection",
            "NEVER implement - only plan",
        ]
        
        super().__init__(
            name="gem-planner",
            role="PLANNER",
            instructions=instructions,
        )
    
    async def execute(
        self,
        plan_id: str,
        objective: str,
        variant: Optional[str] = None,
        **kwargs
    ) -> AgentResponse:
        """Execute planning task"""
        
        try:
            from ..models import Plan, Task, TaskStatus, TaskPriority, PlanStatus
            from ..utils import PlanManager
            
            plan_manager = PlanManager()
            
            # Load existing plan or create new
            plan = plan_manager.load_plan(plan_id, variant)
            if not plan:
                plan = Plan(
                    plan_id=plan_id,
                    objective=objective,
                    status=PlanStatus.PENDING_APPROVAL,
                )
            
            # For now, create a simple plan structure
            # In production, this would use LLM to analyze and create tasks
            
            # Example: Create basic tasks for a web app
            tasks = [
                Task(
                    id="task_001",
                    title="Setup Project Structure",
                    description=f"Initialize project structure for: {objective}",
                    wave=1,
                    agent="gem-implementer",
                    priority=TaskPriority.HIGH,
                    status=TaskStatus.PENDING,
                    estimated_effort="small",
                    estimated_files=3,
                    estimated_lines=100,
                    verification=["Project structure created", "Dependencies installed"],
                    acceptance_criteria=["Project can be built", "All dependencies resolved"],
                    tech_stack=["Python", "FastAPI", "SQLAlchemy"],
                ),
                Task(
                    id="task_002",
                    title="Implement Core API Endpoints",
                    description=f"Create REST API endpoints for: {objective}",
                    wave=2,
                    agent="gem-implementer",
                    priority=TaskPriority.HIGH,
                    status=TaskStatus.PENDING,
                    dependencies=["task_001"],
                    estimated_effort="medium",
                    estimated_files=3,
                    estimated_lines=300,
                    verification=["API endpoints respond", "Tests pass"],
                    acceptance_criteria=["All CRUD operations work", "API documented"],
                    tech_stack=["FastAPI", "Pydantic"],
                ),
                Task(
                    id="task_003",
                    title="Add Tests",
                    description="Create unit and integration tests",
                    wave=3,
                    agent="gem-implementer",
                    priority=TaskPriority.MEDIUM,
                    status=TaskStatus.PENDING,
                    dependencies=["task_002"],
                    estimated_effort="medium",
                    estimated_files=2,
                    estimated_lines=200,
                    verification=["All tests pass", "Coverage > 80%"],
                    acceptance_criteria=["Unit tests pass", "Integration tests pass"],
                    tech_stack=["pytest"],
                ),
                Task(
                    id="task_004",
                    title="Security Review",
                    description="Review code for security issues",
                    wave=4,
                    agent="gem-reviewer",
                    priority=TaskPriority.HIGH,
                    status=TaskStatus.PENDING,
                    dependencies=["task_003"],
                    estimated_effort="small",
                    estimated_files=3,
                    estimated_lines=0,
                    verification=["No critical security issues"],
                    acceptance_criteria=["OWASP scan passed", "No secrets in code"],
                    requires_review=True,
                    review_depth="standard",
                    review_security_sensitive=True,
                ),
                Task(
                    id="task_005",
                    title="Documentation",
                    description="Create API documentation",
                    wave=4,
                    agent="gem-documentation-writer",
                    priority=TaskPriority.MEDIUM,
                    status=TaskStatus.PENDING,
                    dependencies=["task_002"],
                    estimated_effort="small",
                    estimated_files=2,
                    estimated_lines=0,
                    verification=["Documentation complete", "Examples included"],
                    acceptance_criteria=["API docs generated", "README updated"],
                    task_type="documentation",
                    audience="developers",
                    coverage_matrix=["API endpoints", "Setup guide", "Examples"],
                ),
            ]
            
            plan.tasks = tasks
            plan.tldr = f"Plan to build: {objective}. {len(tasks)} tasks across {max(t.wave for t in tasks)} waves."
            
            # Calculate metrics
            from ..models.plan import PlanMetrics
            plan.plan_metrics = PlanMetrics(
                wave_1_task_count=sum(1 for t in tasks if t.wave == 1),
                total_dependencies=sum(len(t.dependencies) for t in tasks),
                risk_score="medium",
            )
            
            # Save plan
            plan_manager.save_plan(plan, variant)
            
            return AgentResponse(
                status="completed",
                task_id=None,
                plan_id=plan_id,
                variant=variant,
                summary=f"Plan created with {len(tasks)} tasks across {max(t.wave for t in tasks)} waves",
                extra={"variant": variant, "task_count": len(tasks)}
            )
            
        except Exception as e:
            import traceback
            traceback.print_exc()
            return AgentResponse(
                status="failed",
                task_id=None,
                plan_id=plan_id,
                variant=variant,
                summary=f"Planning failed: {str(e)}",
                failure_type=FailureType.TRANSIENT,
                extra={"error": str(e)}
            )
