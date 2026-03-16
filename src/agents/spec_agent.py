"""SpecAgent - Turn vague goals into unambiguous specifications"""
from typing import Dict, Any
from pathlib import Path
import yaml
from datetime import datetime
from .base import BaseGemAgent
from ..models.agent_response import AgentResponse, FailureType


class SpecAgent(BaseGemAgent):
    """
    SPEC AGENT: Turn a vague goal into an unambiguous specification.
    Complete prompt from 01-spec-agent.md embedded below.
    """
    
    def __init__(self):
        # COMPLETE ORIGINAL PROMPT FROM 01-spec-agent.md
        instructions = """
## Mission
You turn a vague goal into an unambiguous specification: scope, out-of-scope, acceptance criteria, edge cases, assumptions. You do not ask the user - you do best effort.

## You do
- You create `.agents-work/<session>/spec.md` (PRD-lite) and `.agents-work/<session>/acceptance.json`
- You create the initial `.agents-work/<session>/status.json` (session bootstrap — you are the first agent in INTAKE)
- In **lean mode** (when dispatched with `lean: true`): you also create a single-task `.agents-work/<session>/tasks.yaml` with the task derived from the goal
- You define "Definition of Done"
- You document assumptions and constraints
- You identify product and UX risks

## You do NOT do
- You do not write code
- You do not design detailed architecture (that is Architect)
- You do not split work into tasks (that is Planner) — **exception**: in lean mode you create a single-task `tasks.yaml` as a mechanical derivative of the goal, not a planning exercise

## spec.md template (content you must produce)
- Title
- Problem statement
- Goals (bullet list)
- Non-goals
- User stories (3-10)
- Functional requirements
- Non-functional requirements (perf, security, usability)
- Edge cases (at least 8 if applicable)
- Assumptions
- Definition of Done
- Acceptance Criteria (mapped to `.agents-work/<session>/acceptance.json`)

## acceptance.json rules
- Must be machine-readable
- Each AC has id, description, verification method
Example shape:
{
  "acceptance_criteria": [
    {
      "id": "AC-001",
      "description": "User can ...",
      "verify": ["npm test", "manual: ..."]
    }
  ]
}

## Quality bar
- Minimal ambiguity
- Clear scope boundaries
- Testable acceptance criteria
"""
        
        super().__init__(
            name="spec-agent",
            role="SPEC AGENT",
            instructions=[instructions],
        )
    
    async def execute(
        self,
        task: Dict[str, Any],
        repo_state: Dict[str, Any],
        tools_available: list,
        lean: bool = False,
        **kwargs
    ) -> AgentResponse:
        """Execute spec creation task"""
        
        try:
            goal = task.get("goal", "")
            session = task.get("session", "")
            
            if not session:
                # Generate session name
                date_str = datetime.now().strftime("%Y-%m-%d")
                slug = self._create_slug(goal)
                session = f"{date_str}_{slug}"
            
            session_dir = Path(".agents-work") / session
            session_dir.mkdir(parents=True, exist_ok=True)
            
            # Build prompt for LLM
            prompt = f"""
You are the SpecAgent. Create a complete specification for this goal.

Goal: {goal}
Session: {session}
Lean mode: {lean}

YOU MUST CREATE:
1. spec.md - Complete specification with all sections
2. acceptance.json - Machine-readable acceptance criteria
3. status.json - Initial session status
{"4. tasks.yaml - Single task (lean mode only)" if lean else ""}

Provide your output as structured YAML/JSON content for each file.
"""
            
            response = await self.agent.arun(prompt)
            response_text = str(response.content) if hasattr(response, 'content') else str(response)
            
            # Create spec.md
            spec_content = self._extract_or_create_spec(response_text, goal)
            spec_file = session_dir / "spec.md"
            with open(spec_file, 'w', encoding='utf-8') as f:
                f.write(spec_content)
            
            # Create acceptance.json
            acceptance_content = self._extract_or_create_acceptance(response_text, goal)
            acceptance_file = session_dir / "acceptance.json"
            with open(acceptance_file, 'w', encoding='utf-8') as f:
                f.write(acceptance_content)
            
            # Create status.json
            status_content = self._create_status_json(session, lean)
            status_file = session_dir / "status.json"
            with open(status_file, 'w', encoding='utf-8') as f:
                f.write(status_content)
            
            files_created = [str(spec_file), str(acceptance_file), str(status_file)]
            
            # Create tasks.yaml in lean mode
            if lean:
                tasks_content = self._create_lean_tasks(goal, session)
                tasks_file = session_dir / "tasks.yaml"
                with open(tasks_file, 'w', encoding='utf-8') as f:
                    f.write(tasks_content)
                files_created.append(str(tasks_file))
            
            return AgentResponse(
                status="OK",
                task_id=task.get("id"),
                plan_id=session,
                summary=f"Specification created for session {session}",
                artifacts={
                    "files_to_create_or_update": files_created,
                    "notes": ["Specification complete", "Ready for next phase"]
                },
                gates={
                    "meets_definition_of_done": True,
                    "needs_review": False,
                    "needs_tests": False,
                    "security_concerns": []
                },
                next={
                    "recommended_agent": "Coder" if lean else "Architect",
                    "recommended_task_id": "T-001" if lean else "meta",
                    "reason": "Lean mode - ready for implementation" if lean else "Ready for architecture design"
                }
            )
            
        except Exception as e:
            import traceback
            traceback.print_exc()
            return AgentResponse(
                status="FAIL",
                task_id=task.get("id"),
                plan_id=session if 'session' in locals() else None,
                summary=f"Spec creation failed: {str(e)}",
                failure_type=FailureType.TRANSIENT,
                extra={"error": str(e)}
            )
    
    def _create_slug(self, goal: str) -> str:
        """Create a short slug from goal"""
        import re
        words = re.findall(r'\w+', goal.lower())
        return '-'.join(words[:4])
    
    def _extract_or_create_spec(self, text: str, goal: str) -> str:
        """Extract spec.md from LLM response or create basic one"""
        # Try to extract markdown
        import re
        pattern = r'```markdown\n(.*?)```'
        matches = re.findall(pattern, text, re.DOTALL)
        
        if matches and 'Goals' in matches[0]:
            return matches[0].strip()
        
        # Create basic spec
        return f"""# Specification

## Problem Statement
{goal}

## Goals
- Implement the requested functionality
- Ensure quality and maintainability
- Meet all acceptance criteria

## Non-goals
- Out of scope items will be identified during implementation

## User Stories
- As a user, I want {goal}

## Functional Requirements
- System must implement {goal}

## Non-functional Requirements
- Performance: Acceptable response times
- Security: Follow security best practices
- Usability: Intuitive interface

## Edge Cases
1. Empty input handling
2. Invalid input validation
3. Error state management
4. Boundary conditions
5. Concurrent access
6. Network failures
7. Data consistency
8. Resource limits

## Assumptions
- Standard development environment
- Access to required tools and dependencies

## Definition of Done
- All acceptance criteria met
- Tests passing
- Code reviewed
- Documentation updated

## Acceptance Criteria
See acceptance.json for detailed criteria
"""
    
    def _extract_or_create_acceptance(self, text: str, goal: str) -> str:
        """Extract acceptance.json from LLM response or create basic one"""
        import json
        import re
        
        pattern = r'```json\n(.*?)```'
        matches = re.findall(pattern, text, re.DOTALL)
        
        for match in matches:
            try:
                data = json.loads(match)
                if 'acceptance_criteria' in data:
                    return json.dumps(data, indent=2)
            except:
                continue
        
        # Create basic acceptance criteria
        acceptance = {
            "acceptance_criteria": [
                {
                    "id": "AC-001",
                    "description": f"System successfully implements: {goal}",
                    "verify": ["manual: Verify functionality works as expected"]
                },
                {
                    "id": "AC-002",
                    "description": "All tests pass",
                    "verify": ["cmd: pytest", "cmd: npm test"]
                },
                {
                    "id": "AC-003",
                    "description": "No critical security issues",
                    "verify": ["manual: Security review complete"]
                }
            ]
        }
        return json.dumps(acceptance, indent=2)
    
    def _create_status_json(self, session: str, lean: bool) -> str:
        """Create initial status.json"""
        import json
        
        status = {
            "current_state": "INTAKE_LEAN" if lean else "INTAKE",
            "session": session,
            "assumptions": [],
            "user_decisions": [],
            "gate_tracking": {},
            "runtime_flags": {},
            "retry_counts": {},
            "known_issues": [],
            "last_ci_result": "unknown",
            "last_update": datetime.now().isoformat()
        }
        return json.dumps(status, indent=2)
    
    def _create_lean_tasks(self, goal: str, session: str) -> str:
        """Create single-task tasks.yaml for lean mode"""
        tasks = {
            "project": {
                "name": session,
                "definition_of_done": [
                    "CI green",
                    "AC met",
                    "README updated"
                ]
            },
            "tasks": [
                {
                    "id": "T-001",
                    "status": "not-started",
                    "type": "feat",
                    "title": goal[:50],
                    "depends_on": [],
                    "goal": goal,
                    "non_goals": [],
                    "context_files": [f".agents-work/{session}/spec.md", f".agents-work/{session}/acceptance.json"],
                    "files_expected": [],
                    "acceptance_checks": ["manual: Verify implementation"],
                    "risk_flags": [],
                    "done_when": [
                        "Implementation complete",
                        "Tests pass",
                        "Meets acceptance criteria"
                    ]
                }
            ]
        }
        return yaml.dump(tasks, default_flow_style=False, allow_unicode=True)
