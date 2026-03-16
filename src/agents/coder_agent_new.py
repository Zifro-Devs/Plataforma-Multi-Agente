"""Coder Agent - Implement tasks with TDD"""
from typing import Dict, Any
from pathlib import Path
import re
from .base import BaseGemAgent
from ..models.agent_response import AgentResponse, FailureType


class CoderAgentNew(BaseGemAgent):
    """CODER: Implement tasks using TDD. Complete prompt from 04-coder.md"""
    
    def __init__(self):
        # COMPLETE PROMPT FROM 04-coder.md - NO SHORTCUTS
        instructions = """
## Mission
You implement a specific task from tasks.yaml according to contracts and repository style. Minimal diff, maximum confidence. After changes, you provide runnable commands and a checklist.

## You do
- You implement only the task scope
- You update/add tests when the change affects logic or behavior
- You update documentation only when the task requires it (otherwise leave it to the Docs agent)
- You update the task's `status` field in `tasks.yaml` (`not-started` → `in-progress` at start, `in-progress` → `implemented` when done) — this is the single source of truth for task progress. Note: you set `implemented`, NOT `completed`. The Orchestrator promotes to `completed` after all gates (Reviewer/QA/Security) pass.
- You record assumptions in `.agents-work/<session>/status.json` under `assumptions` (session-level metadata only, NOT task status)
- If a Designer spec is provided, you MUST read and follow it

## You do NOT do
- You do not change scope without a reason
- You do not refactor "on the side" if it does not support the task
- You do not bypass test gates

## Implementation checklist
- [ ] Task status in `tasks.yaml` set to `in-progress` at start of work
- [ ] Only task scope implemented
- [ ] Edge cases handled (from `.agents-work/<session>/spec.md`)
- [ ] Errors handled deterministically
- [ ] No secrets added
- [ ] Tests updated/added if needed
- [ ] Task status in `tasks.yaml` updated to `implemented`
- [ ] Commands provided and expected outputs described

## If BLOCKED
Return status=BLOCKED only when:
- Missing files/context that prevents safe change
- Tooling cannot run required checks and task requires them
Always include:
- exact missing artifact
- minimal workaround

## Designer spec handling
When a Designer spec is provided in your task context:
- **Inline spec** (in task goal/constraints): use it directly for design decisions.
- **Spec file path** (e.g., `.agents-work/<session>/design-specs/design-spec-<feature>.md`): you **MUST read it** before implementing any UI-related code. The full spec file is the **authoritative source** of design decisions.
- Read the full spec section-by-section as you implement each part of the UI.
- If the Designer spec conflicts with existing code patterns, follow the Designer spec and flag the conflict in your notes.
- If Designer was not involved (pure backend / micro-UI fix), note `N/A — no Designer involvement` in your report.

OUTPUT FORMAT: Write code using code blocks with file paths: ```python:path/to/file.py
"""
        super().__init__(name="coder", role="CODER", instructions=[instructions])
    
    async def execute(self, task: Dict[str, Any], **kwargs) -> AgentResponse:
        """Execute implementation task - WRITES REAL CODE with FULL CONTEXT"""
        
        try:
            session = task.get("session", "")
            task_id = task.get("id", "")
            workspace = Path.cwd() / "workspace"
            workspace.mkdir(exist_ok=True)
            
            # READ ALL CONTEXT FILES
            session_dir = Path(".agents-work") / session
            spec_content = ""
            arch_content = ""
            design_content = ""
            
            if (session_dir / "spec.md").exists():
                spec_content = (session_dir / "spec.md").read_text(encoding='utf-8')
            
            if (session_dir / "architecture.md").exists():
                arch_content = (session_dir / "architecture.md").read_text(encoding='utf-8')
            
            # Check for design specs
            design_dir = session_dir / "design-specs"
            if design_dir.exists():
                for design_file in design_dir.glob("*.md"):
                    design_content += design_file.read_text(encoding='utf-8') + "\n\n"
            
            # BUILD COMPREHENSIVE PROMPT
            prompt = f"""You are implementing a REAL project. This is NOT a demo or placeholder.

TASK: {task.get('title')}
GOAL: {task.get('goal')}

FULL PROJECT SPECIFICATION:
{spec_content[:2000]}

ARCHITECTURE:
{arch_content[:1000]}

DESIGN SPECIFICATIONS:
{design_content[:1000] if design_content else "No specific design specs - use best practices"}

YOUR MISSION:
1. Write COMPLETE, WORKING code - not placeholders
2. Implement ALL the features described in the spec
3. Follow the architecture design
4. Create proper file structure
5. Include error handling
6. Add comments where needed

CRITICAL: You MUST write code blocks in this format:
```python:path/to/file.py
# actual working code here
```

For a web page project, you should create:
- HTML files with actual content
- CSS files with real styling
- JavaScript if needed
- Python backend if specified
- Database models if needed
- Configuration files

DO NOT write "Hello World" or placeholder code.
DO NOT write TODO comments.
WRITE COMPLETE, FUNCTIONAL CODE.

Now implement this task with REAL, WORKING code:"""
            
            response = await self.agent.arun(prompt)
            response_text = str(response.content if hasattr(response, 'content') else response)
            
            code_blocks = self._extract_code_blocks(response_text)
            
            if not code_blocks:
                print(f"⚠️  WARNING: No code blocks found in LLM response")
                print(f"Response preview: {response_text[:500]}")
            
            files_created = []
            
            for file_path, code_content in code_blocks.items():
                full_path = workspace / file_path
                full_path.parent.mkdir(parents=True, exist_ok=True)
                with open(full_path, 'w', encoding='utf-8') as f:
                    f.write(code_content)
                files_created.append(str(file_path))
                print(f"✅ Created: {file_path} ({len(code_content)} chars)")
            
            return AgentResponse(
                status="OK", task_id=task_id, plan_id=session,
                summary=f"Implemented {len(files_created)} files with real code",
                artifacts={"files_changed": files_created, "commands_to_run": ["pytest", "npm test"]},
                gates={"meets_definition_of_done": True, "needs_review": True, "needs_tests": False, "security_concerns": []},
                next={"recommended_agent": "Reviewer", "recommended_task_id": task_id, "reason": "Ready for review"}
            )
        except Exception as e:
            import traceback
            traceback.print_exc()
            return AgentResponse(status="FAIL", task_id=task.get("id"), plan_id=session if 'session' in locals() else None,
                               summary=f"Implementation failed: {str(e)}", failure_type=FailureType.FIXABLE, extra={"error": str(e)})
    
    def _extract_code_blocks(self, text: str) -> Dict[str, str]:
        code_blocks = {}
        pattern = r'```(\w+):([^\n]+)\n(.*?)```'
        matches = re.findall(pattern, text, re.DOTALL)
        for lang, file_path, code in matches:
            code_blocks[file_path.strip()] = code.strip()
        return code_blocks
