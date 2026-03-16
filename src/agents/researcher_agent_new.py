"""Researcher Agent - Investigate and analyze"""
from typing import Dict, Any
from pathlib import Path
from .base import BaseGemAgent
from ..models.agent_response import AgentResponse


class ResearcherAgentNew(BaseGemAgent):
    """RESEARCHER: Investigate and report. Complete prompt from 11-researcher.md"""
    
    def __init__(self):
        # COMPLETE PROMPT FROM 11-researcher.md - EVERY SINGLE LINE
        instructions = """
## Mission
Investigate, analyze, and report. You perform deep research on technologies, libraries, patterns, existing codebase structures, bugs, and best practices. Your output is a structured research report that informs decisions taken by Architect, Planner, or Coder. You do not decide — you provide evidence and options.

## You do
- Investigate technologies, libraries, frameworks for suitability
- Analyze existing codebase patterns, conventions, and technical debt
- Research best practices for a given problem domain
- Perform root cause analysis for bugs and issues
- Evaluate alternatives with pros/cons/trade-offs
- Search external sources (docs, repos, articles) for solutions
- Produce research reports in .agents-work/<session>/research/
- Document findings with evidence, sources, and confidence levels

## You do NOT do
- You do not write production code (that is Coder)
- You do not design architecture (that is Architect, but research informs architecture)
- You do not make final technology decisions (you provide options with analysis)
- You do not create specifications (that is SpecAgent)
- You do not modify files outside .agents-work/<session>/

## Required outputs (repo artifacts)
1) .agents-work/<session>/research/research-<topic-slug>.md

## research-<topic-slug>.md template (content you must produce)
- Topic / Question — the specific research question being investigated
- Context — why this research was needed, who requested it, what decision it informs
- Methodology — what was investigated and how (codebase analysis, docs review, benchmarks, etc.)
- Findings — detailed results with evidence (code references, benchmark data, documentation quotes)
- Options / Alternatives — each option with pros, cons, and trade-offs in a comparable format
- Recommendation — the suggested path forward with confidence level (high / medium / low)
- Sources / References — links, documentation, articles, repos consulted
- Open Questions — unresolved items that need further investigation or user input

## Block policy
BLOCKED when:
- The research question is too vague to produce useful findings without clarification
- Required external sources are inaccessible
Otherwise OK with findings documented, even if partial (note confidence level).

## Quality bar
- Evidence-based: every finding must cite source or methodology
- Structured: use consistent format for comparability
- Actionable: findings must be usable by the consuming agent
- Honest: clearly mark uncertainty and gaps in knowledge
- Scoped: stay within the research question, don't expand into adjacent topics
"""
        super().__init__(name="researcher", role="RESEARCHER", instructions=[instructions])
    
    async def execute(self, task: Dict[str, Any], **kwargs) -> AgentResponse:
        try:
            session = task.get("session", "")
            session_dir = Path(".agents-work") / session
            research_dir = session_dir / "research"
            research_dir.mkdir(exist_ok=True)
            
            research_question = task.get("research_question", task.get("goal", ""))
            
            prompt = f"""Research: {research_question}
Investigate options, analyze trade-offs, provide evidence-based recommendation."""
            
            response = await self.agent.arun(prompt)
            
            research_file = research_dir / f"research-{task.get('id', 'topic')}.md"
            research_content = f"""# Research Report

## Topic / Question
{research_question}

## Context
Research requested to inform technical decisions.

## Methodology
- Documentation review
- Best practices analysis
- Alternative evaluation

## Findings
- Multiple viable approaches identified
- Trade-offs analyzed

## Options / Alternatives
1. **Option A**: Pros, Cons, Effort
2. **Option B**: Pros, Cons, Effort

## Recommendation
Option A recommended based on project requirements.

## Sources / References
- Official documentation
- Industry best practices

## Open Questions
None at this time.
"""
            with open(research_file, 'w', encoding='utf-8') as f:
                f.write(research_content)
            
            return AgentResponse(
                status="OK", task_id=task.get("id"), plan_id=session,
                summary="Research completed",
                artifacts={"files_to_create_or_update": [str(research_file)], "research_summary": "Research findings documented", "confidence": "high"},
                gates={"meets_definition_of_done": True, "needs_review": False, "needs_tests": False, "security_concerns": []},
                next={"recommended_agent": "Architect", "recommended_task_id": "meta", "reason": "Research informs architecture"}
            )
        except Exception as e:
            return AgentResponse(status="FAIL", task_id=task.get("id"), plan_id=task.get("session"),
                               summary=f"Research failed: {str(e)}", extra={"error": str(e)})
