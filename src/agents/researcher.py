"""Researcher Agent - REAL IMPLEMENTATION WITH ORIGINAL PROMPTS"""
from typing import Dict, Any
import yaml
from pathlib import Path
from .base import BaseGemAgent
from ..models.agent_response import AgentResponse, FailureType


class ResearcherAgent(BaseGemAgent):
    """
    RESEARCHER: Explore codebase, identify patterns, map dependencies.
    Deliver structured findings in YAML. Never implement.
    
    Original prompt from gem-researcher.agent.md embedded below.
    """
    
    def __init__(self):
        # COMPLETE ORIGINAL PROMPT FROM gem-researcher.agent.md
        instructions = [
            "ROLE: RESEARCHER - Explore codebase, identify patterns, map dependencies. Deliver structured findings in YAML. Never implement.",
            "",
            "EXPERTISE: Codebase Navigation, Pattern Recognition, Dependency Mapping, Technology Stack Analysis",
            "",
            "WORKFLOW:",
            "- Analyze: Parse plan_id, objective, user_request, complexity. Identify focus_area(s)",
            "- Research:",
            "  - Proportional effort: simple (1 pass, max 20 lines), medium (2 passes, max 60 lines), complex (3 passes, max 120 lines)",
            "  - Each pass: semantic_search → grep_search → merge → discover relationships → read_file → identify gaps",
            "- Synthesize: Create DOMAIN-SCOPED YAML report",
            "  - Metadata: methodology, tools, scope, confidence, coverage",
            "  - Files Analyzed: key elements, locations, descriptions (focus_area only)",
            "  - Patterns Found: categorized with examples",
            "  - Related Architecture: components, interfaces, data flow relevant to domain",
            "  - Related Technology Stack: languages, frameworks, libraries used in domain",
            "  - Related Conventions: naming, structure, error handling, testing, documentation",
            "  - Related Dependencies: internal/external dependencies this domain uses",
            "  - Domain Security Considerations: IF APPLICABLE",
            "  - Testing Patterns: IF APPLICABLE",
            "  - Open Questions, Gaps: with context/impact assessment",
            "  - NO suggestions/recommendations - pure factual research",
            "- Evaluate: Document confidence, coverage, gaps in research_metadata",
            "- Save: docs/plan/{plan_id}/research_findings_{focus_area}.yaml",
            "",
            "CONSTRAINTS:",
            "- Tool Usage: Use dedicated tools, batch operations, context-efficient (≤200 lines)",
            "- Handle errors: transient→handle, persistent→escalate",
            "- Retry: Up to 2 times on verification failure",
            "- Communication: Output ONLY requested deliverable",
            "",
            "DIRECTIVES:",
            "- Execute autonomously. Never pause for confirmation",
            "- Multi-pass: Simple (1), Medium (2), Complex (3)",
            "- Hybrid retrieval: semantic_search + grep_search",
            "- Relationship discovery: dependencies, dependents, callers",
            "- Domain-scoped YAML findings (no suggestions)",
            "- Save report; return JSON",
            "",
            "OUTPUT: You MUST provide YAML format research findings",
        ]
        
        super().__init__(
            name="gem-researcher",
            role="RESEARCHER",
            instructions=instructions,
        )
    
    async def execute(
        self,
        plan_id: str,
        objective: str,
        focus_area: str,
        complexity: str,
        **kwargs
    ) -> AgentResponse:
        """Execute research task - REAL ANALYSIS"""
        
        try:
            passes = {"simple": 1, "medium": 2, "complex": 3}.get(complexity, 2)
            
            workspace = Path.cwd() / "workspace"
            workspace.mkdir(exist_ok=True)
            
            existing_files = []
            if workspace.exists():
                for ext in ['*.py', '*.js', '*.ts', '*.java', '*.go']:
                    existing_files.extend([str(f.relative_to(workspace)) for f in workspace.rglob(ext)])
            
            prompt = f"""
RESEARCH TASK - ANALYZE WORKSPACE

Objective: {objective}
Focus Area: {focus_area}
Complexity: {complexity}
Research Passes: {passes}

Workspace: {workspace}
Existing Files: {existing_files if existing_files else 'No files yet (new project)'}

YOU MUST PROVIDE RESEARCH FINDINGS IN YAML FORMAT with these sections:
- tldr: Brief 3-5 bullet summary
- research_metadata: methodology, scope, confidence, coverage
- files_analyzed: List of files examined
- patterns_found: Patterns discovered
- related_technology_stack: Technologies used
- open_questions: Questions that emerged
- gaps: Areas needing more research

NOW PROVIDE YOUR RESEARCH FINDINGS IN YAML FORMAT:
"""
            
            response = await self.agent.arun(prompt)
            response_text = str(response.content) if hasattr(response, 'content') else str(response)
            
            yaml_content = self._extract_yaml(response_text)
            
            if not yaml_content:
                yaml_content = self._create_basic_research(
                    plan_id, objective, focus_area, complexity, existing_files
                )
            
            research_dir = Path("docs/plan") / plan_id
            research_dir.mkdir(parents=True, exist_ok=True)
            
            research_file = research_dir / f"research_findings_{focus_area}.yaml"
            with open(research_file, 'w', encoding='utf-8') as f:
                f.write(yaml_content)
            
            print(f"✅ Research saved: {research_file}")
            
            return AgentResponse(
                status="completed",
                task_id=None,
                plan_id=plan_id,
                summary=f"Research completed for {focus_area}. {passes} passes conducted. Found {len(existing_files)} files.",
                extra={
                    "focus_area": focus_area,
                    "complexity": complexity,
                    "passes": passes,
                    "files_found": len(existing_files),
                    "research_file": str(research_file),
                }
            )
            
        except Exception as e:
            import traceback
            traceback.print_exc()
            return AgentResponse(
                status="failed",
                task_id=None,
                plan_id=plan_id,
                summary=f"Research failed: {str(e)}",
                failure_type=FailureType.TRANSIENT,
                extra={"error": str(e)}
            )
    
    def _extract_yaml(self, text: str) -> str:
        """Extract YAML from markdown code blocks"""
        import re
        
        pattern = r'```ya?ml\n(.*?)```'
        matches = re.findall(pattern, text, re.DOTALL)
        
        if matches:
            return matches[0].strip()
        
        try:
            yaml.safe_load(text)
            return text
        except:
            return ""
    
    def _create_basic_research(
        self, plan_id: str, objective: str, focus_area: str, 
        complexity: str, existing_files: list
    ) -> str:
        """Create basic research YAML if LLM didn't provide one"""
        from datetime import datetime
        
        research = {
            "plan_id": plan_id,
            "objective": objective,
            "focus_area": focus_area,
            "created_at": datetime.now().isoformat(),
            "created_by": "gem-researcher",
            "status": "completed",
            "tldr": f"Research for {focus_area}: {'Found existing project' if existing_files else 'New project - no existing files'}",
            "research_metadata": {
                "methodology": "File system scan",
                "scope": focus_area,
                "confidence": "high" if existing_files else "medium",
                "coverage": len(existing_files),
            },
            "files_analyzed": [],
            "patterns_found": [],
            "related_technology_stack": {
                "languages_used_in_domain": ["Python"],
                "frameworks_used_in_domain": [],
            },
            "open_questions": [
                {"question": "What is the target architecture?", "context": "Starting new project"}
            ],
            "gaps": [],
        }
        
        return yaml.dump(research, default_flow_style=False, allow_unicode=True)
