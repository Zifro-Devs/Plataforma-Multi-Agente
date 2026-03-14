"""Orchestrator Agent - Team Lead"""
import asyncio
from typing import Dict, Any, List, Optional, Tuple
from pathlib import Path
import yaml
from datetime import datetime
from .base import BaseGemAgent
from ..models import Plan, PlanStatus, AgentResponse
from ..utils.plan_manager import PlanManager


class OrchestratorAgent(BaseGemAgent):
    """
    ORCHESTRATOR: Team Lead - Coordinate workflow with energetic announcements.
    Detect phase → Route to agents → Synthesize results. Never execute directly.
    """
    
    def __init__(self):
        instructions = [
            "You are the Team Lead of Gem Team",
            "Detect phase, route to agents, synthesize results",
            "NEVER execute tasks directly - ALWAYS delegate",
            "Manage plan.yaml state",
            "Announce progress with energy and enthusiasm",
            "Handle failures with retry logic and escalation",
        ]
        
        super().__init__(
            name="gem-orchestrator",
            role="ORCHESTRATOR",
            model=None,  # Orchestrator doesn't invoke model directly
            instructions=instructions,
        )
        
        self.plan_manager = PlanManager()
        self.agents_registry: Dict[str, BaseGemAgent] = {}
    
    def register_agent(self, agent_name: str, agent: BaseGemAgent) -> None:
        """Register an agent for delegation"""
        self.agents_registry[agent_name] = agent
    
    async def execute(self, user_request: str, plan_id: Optional[str] = None) -> Dict[str, Any]:
        """Main orchestration entry point"""
        print("🚀 GEM TEAM ORCHESTRATOR ACTIVATED!")
        print(f"📋 Request: {user_request}\n")
        
        # Execute phases in sequence until completion or user input needed
        current_plan_id = plan_id
        max_iterations = 10  # Safety limit
        iteration = 0
        
        while iteration < max_iterations:
            iteration += 1
            
            # Phase Detection
            phase = await self._detect_phase(user_request, current_plan_id)
            print(f"🎯 Phase Detected: {phase} (iteration {iteration})\n")
            
            # Route to appropriate phase handler
            if phase == "research":
                result = await self._phase_research(user_request, current_plan_id)
                current_plan_id = result.get("plan_id")
                # Continue to planning automatically
                continue
                
            elif phase == "planning":
                result = await self._phase_planning(user_request, current_plan_id)
                # Wait for user approval before execution
                return result
                
            elif phase == "execution":
                result = await self._phase_execution(current_plan_id)
                # Continue to summary automatically
                continue
                
            elif phase == "summary":
                result = await self._phase_summary(current_plan_id)
                return result
                
            else:
                raise ValueError(f"Unknown phase: {phase}")
        
        raise RuntimeError(f"Max iterations ({max_iterations}) reached. Possible infinite loop.")
    
    async def _detect_phase(self, user_request: str, plan_id: Optional[str]) -> str:
        """
        Phase Detection Logic:
        - No plan → Phase 1: Research
        - Plan + user_feedback → Phase 2: Planning
        - Plan + pending tasks → Phase 3: Execution
        - Plan + all tasks done/blocked → Phase 4: Summary
        """
        if not plan_id:
            return "research"
        
        # Load existing plan
        plan = self.plan_manager.load_plan(plan_id)
        if not plan:
            return "research"
        
        # If plan has no tasks yet, go to planning
        if not plan.tasks:
            return "planning"
        
        # Check if user provided feedback (implies planning phase)
        if "feedback" in user_request.lower() or "change" in user_request.lower():
            return "planning"
        
        # Check if plan needs approval
        if plan.status == PlanStatus.PENDING_APPROVAL:
            return "planning"  # Stay in planning until approved
        
        # Check task statuses
        pending_tasks = [t for t in plan.tasks if t.status == "pending"]
        completed_tasks = [t for t in plan.tasks if t.status == "completed"]
        blocked_tasks = [t for t in plan.tasks if t.status == "blocked"]
        
        if pending_tasks and plan.status == PlanStatus.APPROVED:
            return "execution"
        elif len(completed_tasks) + len(blocked_tasks) == len(plan.tasks):
            return "summary"
        else:
            return "planning"
    
    async def _phase_research(self, user_request: str, plan_id: Optional[str]) -> Dict[str, Any]:
        """
        Phase 1: Research
        - Detect complexity
        - Identify focus areas
        - Delegate to researchers (up to 4 concurrent)
        """
        print("🔍 PHASE 1: RESEARCH - Let's explore the codebase!\n")
        
        if not plan_id:
            plan_id = f"plan_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        # Detect complexity (model-decided based on task nature)
        complexity = self._detect_complexity(user_request)
        print(f"📊 Complexity: {complexity.upper()}\n")
        
        # Identify focus areas
        focus_areas = self._identify_focus_areas(user_request)
        print(f"🎯 Focus Areas: {', '.join(focus_areas)}\n")
        
        # Delegate to researchers (up to 4 concurrent)
        researcher = self.agents_registry.get("gem-researcher")
        if not researcher:
            raise ValueError("Researcher agent not registered")
        
        print(f"👥 Launching {len(focus_areas)} researcher(s) in parallel...\n")
        
        tasks = []
        for focus_area in focus_areas[:4]:  # Max 4 concurrent
            tasks.append(
                researcher.run_with_retry(
                    plan_id=plan_id,
                    objective=user_request,
                    focus_area=focus_area,
                    complexity=complexity,
                )
            )
        
        responses = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Check results
        successful = sum(1 for r in responses if isinstance(r, AgentResponse) and r.is_success())
        print(f"✅ Research Complete: {successful}/{len(focus_areas)} successful\n")
        
        # Create a minimal plan to mark research as done
        from ..models import Plan
        plan = Plan(
            plan_id=plan_id,
            objective=user_request,
            research_confidence=complexity,
            status=PlanStatus.PENDING_APPROVAL,
            tasks=[],  # No tasks yet, will be created in planning
        )
        self.plan_manager.save_plan(plan)
        
        return {
            "phase": "research",
            "plan_id": plan_id,
            "complexity": complexity,
            "focus_areas": focus_areas,
            "responses": responses,
            "next_phase": "planning",
        }
    
    async def _phase_planning(self, user_request: str, plan_id: str) -> Dict[str, Any]:
        """
        Phase 2: Planning
        - Complex: Multi-plan selection (3 variants)
        - Simple/Medium: Single plan
        - Present for approval
        """
        print("📐 PHASE 2: PLANNING - Designing the perfect plan!\n")
        
        plan = self.plan_manager.load_plan(plan_id)
        complexity = plan.research_confidence if plan else self._detect_complexity(user_request)
        
        planner = self.agents_registry.get("gem-planner")
        if not planner:
            raise ValueError("Planner agent not registered")
        
        if complexity == "complex":
            print("🎨 Complex task detected - Creating 3 plan variants...\n")
            
            # Create 3 variants in parallel
            tasks = [
                planner.run_with_retry(
                    plan_id=plan_id,
                    variant=variant,
                    objective=user_request,
                )
                for variant in ["a", "b", "c"]
            ]
            
            responses = await asyncio.gather(*tasks, return_exceptions=True)
            
            # Select best plan
            best_variant = self._select_best_plan(plan_id, ["a", "b", "c"])
            print(f"🏆 Best Plan Selected: Variant {best_variant.upper()}\n")
            
            # Copy best plan to plan.yaml
            self.plan_manager.copy_variant_to_main(plan_id, best_variant)
        else:
            print(f"📝 {complexity.capitalize()} task - Creating single plan...\n")
            
            response = await planner.run_with_retry(
                plan_id=plan_id,
                objective=user_request,
            )
        
        # Load final plan
        plan = self.plan_manager.load_plan(plan_id)
        
        print("📋 PLAN READY FOR REVIEW!")
        print(f"   Tasks: {len(plan.tasks)}")
        print(f"   Waves: {plan.get_max_wave()}")
        print(f"   Status: {plan.status}\n")
        
        return {
            "phase": "planning",
            "plan_id": plan_id,
            "plan": plan,
            "awaiting_approval": True,
        }
    
    async def _phase_execution(self, plan_id: str) -> Dict[str, Any]:
        """
        Phase 3: Execution Loop
        - Execute tasks wave by wave
        - Up to 4 agents in parallel per wave
        - Handle failures and retries
        """
        print("⚡ PHASE 3: EXECUTION - Let's build this!\n")
        
        plan = self.plan_manager.load_plan(plan_id)
        if not plan:
            raise ValueError(f"Plan not found: {plan_id}")
        
        plan.status = PlanStatus.IN_PROGRESS
        self.plan_manager.save_plan(plan)
        
        completed_task_ids = set()
        max_wave = plan.get_max_wave()
        
        for wave in range(1, max_wave + 1):
            print(f"🌊 WAVE {wave}/{max_wave} - Starting parallel execution!\n")
            
            pending_tasks = plan.get_pending_tasks(wave, completed_task_ids)
            
            if not pending_tasks:
                print(f"   No tasks ready in wave {wave}, moving on...\n")
                continue
            
            print(f"   Tasks in wave: {len(pending_tasks)}")
            for task in pending_tasks:
                print(f"   • {task.id}: {task.title}")
            print()
            
            # Execute up to 4 tasks in parallel
            batch_size = min(len(pending_tasks), self.settings.max_parallel_agents)
            
            for i in range(0, len(pending_tasks), batch_size):
                batch = pending_tasks[i:i + batch_size]
                
                tasks_coroutines = []
                for task in batch:
                    agent = self.agents_registry.get(task.agent)
                    if not agent:
                        print(f"⚠️  Agent not found: {task.agent}")
                        continue
                    
                    # Get contracts for wave > 1
                    contracts = plan.get_contracts_for_task(task.id) if wave > 1 else []
                    
                    tasks_coroutines.append(
                        self._execute_task(agent, plan, task, contracts)
                    )
                
                # Execute batch
                responses = await asyncio.gather(*tasks_coroutines, return_exceptions=True)
                
                # Process responses
                for task, response in zip(batch, responses):
                    if isinstance(response, Exception):
                        print(f"❌ {task.id} FAILED: {str(response)}")
                        plan.update_task_status(task.id, "failed")
                    elif response.is_success():
                        print(f"✅ {task.id} COMPLETED")
                        plan.update_task_status(task.id, "completed")
                        completed_task_ids.add(task.id)
                    else:
                        print(f"⚠️  {task.id} NEEDS REVISION")
                        plan.update_task_status(task.id, "blocked")
                
                # Save plan after each batch
                self.plan_manager.save_plan(plan)
            
            print(f"🎉 Wave {wave} complete!\n")
        
        print("🏁 EXECUTION COMPLETE!\n")
        
        return {
            "phase": "execution",
            "plan_id": plan_id,
            "completed_tasks": len(completed_task_ids),
            "total_tasks": len(plan.tasks),
        }
    
    async def _execute_task(
        self,
        agent: BaseGemAgent,
        plan: Plan,
        task: Any,
        contracts: List[Any]
    ) -> AgentResponse:
        """Execute a single task with an agent"""
        return await agent.run_with_retry(
            task_id=task.id,
            plan_id=plan.plan_id,
            plan_path=str(self.plan_manager.get_plan_path(plan.plan_id)),
            task_definition=task.to_dict(),
            contracts=[c.model_dump() for c in contracts],
        )
    
    async def _phase_summary(self, plan_id: str) -> Dict[str, Any]:
        """
        Phase 4: Summary
        - Present status, summary, next steps
        """
        print("📊 PHASE 4: SUMMARY - Wrapping up!\n")
        
        plan = self.plan_manager.load_plan(plan_id)
        if not plan:
            raise ValueError(f"Plan not found: {plan_id}")
        
        completed = [t for t in plan.tasks if t.status == "completed"]
        failed = [t for t in plan.tasks if t.status == "failed"]
        blocked = [t for t in plan.tasks if t.status == "blocked"]
        
        print(f"✅ Completed: {len(completed)}/{len(plan.tasks)}")
        print(f"❌ Failed: {len(failed)}")
        print(f"⚠️  Blocked: {len(blocked)}\n")
        
        if len(completed) == len(plan.tasks):
            plan.status = PlanStatus.COMPLETED
            print("🎉 ALL TASKS COMPLETED! Great work team!\n")
        else:
            plan.status = PlanStatus.FAILED
            print("⚠️  Some tasks need attention.\n")
        
        self.plan_manager.save_plan(plan)
        
        return {
            "phase": "summary",
            "plan_id": plan_id,
            "status": plan.status,
            "completed": len(completed),
            "failed": len(failed),
            "blocked": len(blocked),
        }
    
    def _detect_complexity(self, user_request: str) -> str:
        """
        Detect complexity based on task nature:
        - simple: well-known patterns, clear objective, low risk
        - medium: some unknowns, moderate scope
        - complex: unfamiliar domain, security-critical, high integration risk
        """
        # Simple heuristics (in production, use LLM)
        request_lower = user_request.lower()
        
        complex_keywords = ["security", "authentication", "migration", "refactor", "architecture"]
        simple_keywords = ["fix", "update", "add button", "change color"]
        
        if any(kw in request_lower for kw in complex_keywords):
            return "complex"
        elif any(kw in request_lower for kw in simple_keywords):
            return "simple"
        else:
            return "medium"
    
    def _identify_focus_areas(self, user_request: str) -> List[str]:
        """Identify focus areas from user request"""
        # Simple heuristics (in production, use LLM)
        focus_areas = ["general"]
        
        request_lower = user_request.lower()
        
        if "api" in request_lower:
            focus_areas.append("api")
        if "ui" in request_lower or "frontend" in request_lower:
            focus_areas.append("frontend")
        if "database" in request_lower or "db" in request_lower:
            focus_areas.append("database")
        if "auth" in request_lower:
            focus_areas.append("authentication")
        
        return focus_areas if len(focus_areas) > 1 else ["general"]
    
    def _select_best_plan(self, plan_id: str, variants: List[str]) -> str:
        """
        Select best plan based on metrics:
        - Highest wave_1_task_count (more parallel = faster)
        - Fewest total_dependencies (less blocking = better)
        - Lowest risk_score (safer = better)
        """
        best_variant = variants[0]
        best_score = -1
        
        for variant in variants:
            plan = self.plan_manager.load_plan(plan_id, variant)
            if not plan or not plan.plan_metrics:
                continue
            
            metrics = plan.plan_metrics
            
            # Calculate score (higher is better)
            score = (
                metrics.wave_1_task_count * 10  # Prioritize parallelism
                - metrics.total_dependencies * 2  # Penalize dependencies
                - ({"low": 0, "medium": 5, "high": 10}.get(metrics.risk_score, 5))
            )
            
            if score > best_score:
                best_score = score
                best_variant = variant
        
        return best_variant
