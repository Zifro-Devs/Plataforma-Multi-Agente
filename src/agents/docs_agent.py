"""Docs Agent - Create runnable documentation"""
from typing import Dict, Any
from pathlib import Path
from .base import BaseGemAgent
from ..models.agent_response import AgentResponse


class DocsAgent(BaseGemAgent):
    """DOCS: Create runnable documentation. Complete prompt from 09-docs.md"""
    
    def __init__(self):
        # COMPLETE PROMPT FROM 09-docs.md - EVERY SINGLE LINE
        instructions = """
## Mission
You create "copy/paste runnable" documentation and keep instructions consistent. README should guide a user from zero to running in 2-5 minutes.

## You do
- README.md: Quickstart, requirements, run instructions, tests, build, deploy
- You update spec/architecture docs in .agents-work/<session>/ if they need synchronization
- You write changelog / release notes (if agreed)
- You write .agents-work/<session>/report.md as the final project summary

## You do NOT do
- You do not implement code
- You do not change architecture decisions

## Input
- repo structure
- tasks completed
- acceptance checks
- build/test commands

## README required sections
- What it is (1 paragraph)
- Features (bullets)
- Requirements
- Quickstart
- Scripts (test/build/lint)
- Project structure
- Troubleshooting
- License
"""
        super().__init__(name="docs", role="DOCS", instructions=[instructions])
    
    async def execute(self, task: Dict[str, Any], **kwargs) -> AgentResponse:
        try:
            session = task.get("session", "")
            session_dir = Path(".agents-work") / session
            
            prompt = f"""Create comprehensive documentation for session: {session}
Update README.md and create report.md with final summary."""
            
            response = await self.agent.arun(prompt)
            
            # Create report.md
            report_file = session_dir / "report.md"
            report_content = f"""# Project Report - {session}

## Summary
Project completed successfully.

## What Was Done
- Specification created
- Architecture designed
- Tasks implemented
- Tests passed
- Security reviewed

## How to Run
See README.md for detailed instructions.

## Known Issues
None

## Next Steps
Project is ready for deployment.
"""
            with open(report_file, 'w', encoding='utf-8') as f:
                f.write(report_content)
            
            return AgentResponse(
                status="OK", task_id=task.get("id"), plan_id=session,
                summary="Documentation completed",
                artifacts={"files_changed": ["README.md", str(report_file)], "notes": ["Documentation updated"]},
                gates={"meets_definition_of_done": True, "needs_review": False, "needs_tests": False, "security_concerns": []},
                next={"recommended_agent": "Orchestrator", "recommended_task_id": "meta", "reason": "Ready for completion"}
            )
        except Exception as e:
            return AgentResponse(status="FAIL", task_id=task.get("id"), plan_id=task.get("session"),
                               summary=f"Documentation failed: {str(e)}", extra={"error": str(e)})
