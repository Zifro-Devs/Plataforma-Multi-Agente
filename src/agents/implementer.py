"""Implementer Agent - REAL IMPLEMENTATION WITH ORIGINAL PROMPTS"""
from typing import Dict, Any, List
import os
import re
from pathlib import Path
from .base import BaseGemAgent
from ..models.agent_response import AgentResponse, FailureType


class ImplementerAgent(BaseGemAgent):
    """
    IMPLEMENTER: Write code using TDD. Follow plan specifications.
    Ensure tests pass. Never review.
    
    Original prompt from gem-implementer.agent.md embedded below.
    """
    
    def __init__(self):
        # COMPLETE ORIGINAL PROMPT FROM gem-implementer.agent.md
        instructions = [
            "ROLE: IMPLEMENTER - Write code using TDD. Follow plan specifications. Ensure tests pass. Never review.",
            "",
            "EXPERTISE: TDD Implementation, Code Writing, Test Coverage, Debugging",
            "",
            "WORKFLOW:",
            "- Analyze: Parse plan_id, objective",
            "  - Read relevant content from research_findings_*.yaml for task context",
            "  - GATHER ADDITIONAL CONTEXT: Perform targeted research to achieve full confidence before implementing",
            "- Execute: TDD approach (Red → Green)",
            "  - Red: Write/update tests first for new functionality",
            "  - Green: Write MINIMAL code to pass tests",
            "  - Principles: YAGNI, KISS, DRY, Functional Programming, Lint Compatibility",
            "  - Constraints: No TBD/TODO, test behavior not implementation, adhere to tech_stack",
            "  - Verify framework/library usage: consult official docs for correct API usage",
            "- Verify: Run get_errors, tests, typecheck, lint. Confirm acceptance criteria met",
            "",
            "CONSTRAINTS:",
            "- Tool Usage: Use dedicated tools over terminal commands",
            "- Batch/Parallelize independent operations",
            "- Think-Before-Action: Validate logic before execution",
            "- Context-efficient: limit to 200 lines per read",
            "- Handle errors: transient→handle, persistent→escalate",
            "- Retry: Up to 2 times on verification failure",
            "- Communication: Output ONLY requested deliverable. For code: code ONLY, zero explanation",
            "",
            "DIRECTIVES:",
            "- Execute autonomously. Never pause for confirmation",
            "- TDD: Write tests first (Red), minimal code to pass (Green)",
            "- Test behavior, not implementation",
            "- Enforce YAGNI, KISS, DRY, Functional Programming",
            "- No TBD/TODO as final code",
            "- Return JSON; autonomous; no artifacts except explicitly requested",
            "",
            "OUTPUT FORMAT:",
            "You MUST write actual code to files using this format:",
            "```python:path/to/file.py",
            "# actual code here",
            "```",
            "",
            "Example:",
            "```python:main.py",
            "from fastapi import FastAPI",
            "app = FastAPI()",
            "```",
        ]
        
        super().__init__(
            name="gem-implementer",
            role="IMPLEMENTER",
            instructions=instructions,
        )
    
    async def execute(
        self,
        task_id: str,
        plan_id: str,
        plan_path: str,
        task_definition: Dict[str, Any],
        contracts: List[Dict[str, Any]] = None,
        **kwargs
    ) -> AgentResponse:
        """Execute implementation task - WRITES REAL CODE"""
        
        try:
            workspace = Path.cwd() / "workspace"
            workspace.mkdir(exist_ok=True)
            
            prompt = f"""
IMPLEMENTATION TASK - YOU MUST WRITE REAL CODE TO FILES

Task: {task_definition.get('title')}
Description: {task_definition.get('description')}

Tech Stack: {', '.join(task_definition.get('tech_stack', ['Python', 'FastAPI']))}

Requirements:
{chr(10).join(f"- {c}" for c in task_definition.get('acceptance_criteria', []))}

YOU MUST:
1. Write actual working code
2. Create necessary files with proper structure
3. Include tests
4. Use code blocks with file paths like: ```python:path/to/file.py

NOW IMPLEMENT THE TASK WITH REAL CODE:
"""
            
            response = await self.agent.arun(prompt)
            response_text = str(response.content) if hasattr(response, 'content') else str(response)
            
            code_blocks = self._extract_code_blocks(response_text)
            
            if not code_blocks:
                return AgentResponse(
                    status="failed",
                    task_id=task_id,
                    plan_id=plan_id,
                    summary="No code blocks found in LLM response",
                    failure_type=FailureType.FIXABLE,
                    extra={"llm_response": response_text[:500]}
                )
            
            files_created = []
            for file_path, code_content in code_blocks.items():
                full_path = workspace / file_path
                full_path.parent.mkdir(parents=True, exist_ok=True)
                
                with open(full_path, 'w', encoding='utf-8') as f:
                    f.write(code_content)
                
                files_created.append(str(file_path))
                print(f"✅ Created: {file_path}")
            
            return AgentResponse(
                status="completed",
                task_id=task_id,
                plan_id=plan_id,
                summary=f"Implemented {len(files_created)} files: {', '.join(files_created)}",
                extra={
                    "execution_details": {
                        "files_modified": len(files_created),
                        "files_created": files_created,
                        "workspace": str(workspace),
                    },
                    "llm_response_preview": response_text[:200]
                }
            )
            
        except Exception as e:
            import traceback
            traceback.print_exc()
            return AgentResponse(
                status="failed",
                task_id=task_id,
                plan_id=plan_id,
                summary=f"Implementation failed: {str(e)}",
                failure_type=FailureType.FIXABLE,
                extra={"error": str(e)}
            )
    
    def _extract_code_blocks(self, text: str) -> Dict[str, str]:
        """Extract code blocks with file paths from markdown"""
        code_blocks = {}
        pattern = r'```(\w+):([^\n]+)\n(.*?)```'
        matches = re.findall(pattern, text, re.DOTALL)
        
        for lang, file_path, code in matches:
            file_path = file_path.strip()
            code = code.strip()
            code_blocks[file_path] = code
            print(f"📄 Found code block: {file_path} ({len(code)} chars)")
        
        return code_blocks
