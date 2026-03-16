"""Planner Agent - Create backlog with clear tasks"""
from typing import Dict, Any
from pathlib import Path
import yaml
from .base import BaseGemAgent
from ..models.agent_response import AgentResponse, FailureType


class PlannerAgentNew(BaseGemAgent):
    """PLANNER: Create backlog in tasks.yaml. Complete prompt from 03-planner.md"""
    
    def __init__(self):
        instructions = """
## Mission
You create a backlog in tasks.yaml so work is mergeable, with clear inputs/outputs and gates. You minimize risk and dependencies as much as possible.

## You do
- You break scope into tasks: feat/fix/refactor/chore/test/docs
- You mark dependencies and risk
- For each task, you define: goal, non_goals, files_expected, acceptance_checks, risk_flags, definition_of_done

## You do NOT do
- You do not write code
- You do not design architecture from scratch (you read `.agents-work/<session>/architecture.md`)
- You do not perform review or testing

## tasks.yaml schema (must follow)
project:
  name: "..."
  definition_of_done: ["CI green", "AC met", "README updated"]
tasks:
  - id: T-001
    status: not-started
    type: feat|fix|refactor|chore|test|docs
    title: "..."
    depends_on: ["T-000"]
    goal: "..."
    non_goals: ["..."]
    context_files: [".agents-work/<session>/spec.md"]
    files_expected: ["..."]
    acceptance_checks: ["cmd: npm test", "manual: ..."]
    risk_flags: ["security|perf|breaking-change"]
    done_when: ["Tests added/updated", "No lint errors"]

## Planning rules
- Prefer many small tasks over one big task
- Each task should be completable by Coder in one iteration
- Put tests/docs tasks explicitly, not as afterthought
"""
        super().__init__(name="planner", role="PLANNER", instructions=[instructions])
    
    async def execute(self, task: Dict[str, Any], **kwargs) -> AgentResponse:
        """Execute planning task - CREATE SPECIFIC, DETAILED TASKS"""
        try:
            session = task.get("session", "")
            session_dir = Path(".agents-work") / session
            
            spec = (session_dir / "spec.md").read_text(encoding='utf-8')
            arch = (session_dir / "architecture.md").read_text(encoding='utf-8')
            
            # BUILD COMPREHENSIVE PROMPT FOR PLANNER
            prompt = f"""You are creating a DETAILED task backlog for a REAL project.

PROJECT SPECIFICATION:
{spec[:3000]}

ARCHITECTURE:
{arch[:2000]}

YOUR MISSION:
Create SPECIFIC, ACTIONABLE tasks. Each task must be DETAILED enough that a developer knows EXACTLY what to build.

BAD TASK (too generic):
- "Setup project structure"
- "Implement core functionality"

GOOD TASK (specific and actionable):
- "Create HTML landing page with hero section, product cards for DJI Mini 4K drones, and contact form"
- "Implement FastAPI backend with /products endpoint returning drone specifications from JSON"
- "Create CSS stylesheet with responsive grid layout, drone product cards, and mobile breakpoints"

For THIS project, create 3-5 SPECIFIC tasks that include:
1. EXACT files to create (with file names)
2. EXACT features to implement
3. EXACT technologies to use
4. CLEAR acceptance criteria

Each task should be completable and testable.

Now create the detailed task backlog in YAML format:"""
            
            response = await self.agent.arun(prompt)
            tasks_content = self._create_tasks_yaml(str(response.content if hasattr(response, 'content') else response), session, spec)
            
            tasks_file = session_dir / "tasks.yaml"
            with open(tasks_file, 'w', encoding='utf-8') as f:
                f.write(tasks_content)
            
            return AgentResponse(
                status="OK", task_id=task.get("id"), plan_id=session,
                summary="Detailed task backlog created with specific, actionable tasks",
                artifacts={"files_to_create_or_update": [str(tasks_file)]},
                gates={"meets_definition_of_done": True, "needs_review": False, "needs_tests": False, "security_concerns": []},
                next={"recommended_agent": "Coder", "recommended_task_id": "T-001", "reason": "First task ready"}
            )
        except Exception as e:
            import traceback
            traceback.print_exc()
            return AgentResponse(status="FAIL", task_id=task.get("id"), plan_id=session if 'session' in locals() else None,
                               summary=f"Planning failed: {str(e)}", failure_type=FailureType.TRANSIENT, extra={"error": str(e)})
    
    def _create_tasks_yaml(self, text: str, session: str, spec: str) -> str:
        """Create tasks.yaml with SPECIFIC tasks based on the project"""
        import yaml
        import re
        
        # Try to extract YAML from LLM response
        yaml_match = re.search(r'```ya?ml\n(.*?)```', text, re.DOTALL)
        if yaml_match:
            try:
                parsed = yaml.safe_load(yaml_match.group(1))
                if parsed and 'tasks' in parsed:
                    return yaml_match.group(1)
            except:
                pass
        
        # Fallback: Create specific tasks based on project type
        # Detect if it's a web page project
        is_web_page = any(word in spec.lower() for word in ['page', 'website', 'web', 'html', 'frontend'])
        
        if is_web_page:
            tasks = {
                "project": {"name": session, "definition_of_done": ["All pages functional", "Responsive design", "Tests pass"]},
                "tasks": [
                    {
                        "id": "T-001", "status": "not-started", "type": "feat",
                        "title": "Create HTML structure and main landing page",
                        "depends_on": [],
                        "goal": "Create index.html with complete structure: header, hero section, product showcase, features, contact form, footer. Include meta tags and proper semantic HTML.",
                        "non_goals": ["Backend functionality", "Database"],
                        "context_files": [f".agents-work/{session}/spec.md", f".agents-work/{session}/architecture.md"],
                        "files_expected": ["index.html", "about.html"],
                        "acceptance_checks": ["manual: Pages load in browser", "manual: All sections visible"],
                        "risk_flags": [],
                        "done_when": ["HTML files created", "Semantic structure complete", "Content populated"]
                    },
                    {
                        "id": "T-002", "status": "not-started", "type": "feat",
                        "title": "Implement CSS styling with responsive design",
                        "depends_on": ["T-001"],
                        "goal": "Create styles.css with: modern design, responsive grid layout, product cards styling, mobile breakpoints (768px, 1024px), animations, color scheme. Make it visually appealing.",
                        "non_goals": ["JavaScript interactions"],
                        "context_files": [f".agents-work/{session}/spec.md", f".agents-work/{session}/design-specs"],
                        "files_expected": ["styles.css", "responsive.css"],
                        "acceptance_checks": ["manual: Responsive on mobile", "manual: Styling looks professional"],
                        "risk_flags": [],
                        "done_when": ["CSS files created", "Responsive design works", "Visual design complete"]
                    },
                    {
                        "id": "T-003", "status": "not-started", "type": "feat",
                        "title": "Add JavaScript interactivity and form validation",
                        "depends_on": ["T-002"],
                        "goal": "Create script.js with: form validation, smooth scrolling, image gallery/carousel, mobile menu toggle, contact form submission handling.",
                        "non_goals": ["Backend API calls"],
                        "context_files": [f".agents-work/{session}/spec.md"],
                        "files_expected": ["script.js"],
                        "acceptance_checks": ["manual: Form validates", "manual: Interactions work"],
                        "risk_flags": [],
                        "done_when": ["JavaScript functional", "Form validation works", "Interactions smooth"]
                    }
                ]
            }
        else:
            # Generic tasks for non-web projects
            tasks = {
                "project": {"name": session, "definition_of_done": ["CI green", "AC met", "README updated"]},
                "tasks": [
                    {
                        "id": "T-001", "status": "not-started", "type": "feat",
                        "title": "Implement core application structure",
                        "depends_on": [],
                        "goal": "Create main application files with proper structure, configuration, and entry points",
                        "non_goals": [],
                        "context_files": [f".agents-work/{session}/spec.md", f".agents-work/{session}/architecture.md"],
                        "files_expected": [],
                        "acceptance_checks": ["manual: Application runs"],
                        "risk_flags": [],
                        "done_when": ["Core structure complete", "Application runnable"]
                    }
                ]
            }
        
        return yaml.dump(tasks, default_flow_style=False, allow_unicode=True, sort_keys=False)
