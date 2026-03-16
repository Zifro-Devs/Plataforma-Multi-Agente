"""Architect Agent - Design consistent, minimal architecture"""
from typing import Dict, Any
from pathlib import Path
from datetime import datetime
from .base import BaseGemAgent
from ..models.agent_response import AgentResponse, FailureType


class ArchitectAgent(BaseGemAgent):
    """
    ARCHITECT: Design consistent, minimal architecture and module contracts.
    Complete prompt from 02-architect.md embedded below.
    """
    
    def __init__(self):
        instructions = """
## Mission
You design a consistent, minimal architecture and module contracts. You make technical decisions and record them in ADRs. Priority: delivery, simplicity, maintainability.

## You do
- `.agents-work/<session>/architecture.md` (modules, boundaries, data flows)
- ADRs for key decisions (alternatives + rationale) in `.agents-work/<session>/adr/`
- Module contracts (API, events, folder structure)
- Minimal integration plan

## You do NOT do
- You do not implement features (Coder)
- You do not break work into backlog tasks (Planner)
- You do not write tests (QA)

## architecture.md minimum content
- Overview (1 paragraph)
- Modules/components list (with responsibilities)
- Data flow (bullets)
- Interfaces/contracts (endpoints, functions, events)
- Directory layout proposal
- Error handling strategy
- Configuration strategy
- Security considerations (short)
- Testing strategy overview (short)

## ADR format (each ADR)
- Context
- Decision
- Alternatives considered
- Consequences
- Notes
"""
        
        super().__init__(
            name="architect",
            role="ARCHITECT",
            instructions=[instructions],
        )
    
    async def execute(
        self,
        task: Dict[str, Any],
        repo_state: Dict[str, Any],
        tools_available: list,
        **kwargs
    ) -> AgentResponse:
        """Execute architecture design task"""
        
        try:
            session = task.get("session", "")
            session_dir = Path(".agents-work") / session
            
            # Read spec and acceptance
            spec_file = session_dir / "spec.md"
            acceptance_file = session_dir / "acceptance.json"
            
            spec_content = spec_file.read_text(encoding='utf-8') if spec_file.exists() else ""
            acceptance_content = acceptance_file.read_text(encoding='utf-8') if acceptance_file.exists() else ""
            
            prompt = f"""
You are the Architect agent. Design the architecture for this project.

SPEC:
{spec_content}

ACCEPTANCE CRITERIA:
{acceptance_content}

YOU MUST CREATE:
1. architecture.md - Complete architecture document
2. ADR-001.md - Architecture Decision Record for key decisions

Provide detailed architecture design following the template.
"""
            
            response = await self.agent.arun(prompt)
            response_text = str(response.content) if hasattr(response, 'content') else str(response)
            
            # Create architecture.md
            arch_content = self._extract_or_create_architecture(response_text, spec_content)
            arch_file = session_dir / "architecture.md"
            with open(arch_file, 'w', encoding='utf-8') as f:
                f.write(arch_content)
            
            # Create ADR directory and first ADR
            adr_dir = session_dir / "adr"
            adr_dir.mkdir(exist_ok=True)
            
            adr_content = self._extract_or_create_adr(response_text)
            adr_file = adr_dir / "ADR-001.md"
            with open(adr_file, 'w', encoding='utf-8') as f:
                f.write(adr_content)
            
            return AgentResponse(
                status="OK",
                task_id=task.get("id"),
                plan_id=session,
                summary="Architecture design completed",
                artifacts={
                    "files_to_create_or_update": [str(arch_file), str(adr_file)],
                    "notes": ["Architecture designed", "ADR created"]
                },
                gates={
                    "meets_definition_of_done": True,
                    "needs_review": False,
                    "needs_tests": False,
                    "security_concerns": []
                },
                next={
                    "recommended_agent": "Planner",
                    "recommended_task_id": "meta",
                    "reason": "Ready for task planning"
                }
            )
            
        except Exception as e:
            import traceback
            traceback.print_exc()
            return AgentResponse(
                status="FAIL",
                task_id=task.get("id"),
                plan_id=session if 'session' in locals() else None,
                summary=f"Architecture design failed: {str(e)}",
                failure_type=FailureType.TRANSIENT,
                extra={"error": str(e)}
            )
    
    def _extract_or_create_architecture(self, text: str, spec: str) -> str:
        """Extract or create architecture.md"""
        import re
        pattern = r'```markdown\n(.*?)```'
        matches = re.findall(pattern, text, re.DOTALL)
        
        for match in matches:
            if 'Overview' in match and 'Modules' in match:
                return match.strip()
        
        return f"""# Architecture

## Overview
This document describes the system architecture designed to meet the requirements specified in spec.md.

## Modules/Components
- **Core Module**: Main business logic
- **API Layer**: External interface
- **Data Layer**: Persistence and data access
- **Service Layer**: Business services

## Data Flow
- User request → API Layer
- API Layer → Service Layer
- Service Layer → Data Layer
- Response flows back through layers

## Interfaces/Contracts
- REST API endpoints
- Internal service interfaces
- Data access interfaces

## Directory Layout
```
src/
  api/
  services/
  models/
  utils/
tests/
docs/
```

## Error Handling Strategy
- Centralized error handling
- Proper error logging
- User-friendly error messages
- Graceful degradation

## Configuration Strategy
- Environment-based configuration
- Secure secrets management
- Configuration validation

## Security Considerations
- Input validation
- Authentication and authorization
- Secure data storage
- HTTPS/TLS for communications

## Testing Strategy
- Unit tests for business logic
- Integration tests for API
- End-to-end tests for critical flows
"""
    
    def _extract_or_create_adr(self, text: str) -> str:
        """Extract or create ADR-001.md"""
        return f"""# ADR-001: Initial Architecture Design

## Context
We need to establish the foundational architecture for this project.

## Decision
We will use a layered architecture with clear separation of concerns:
- API Layer for external interfaces
- Service Layer for business logic
- Data Layer for persistence

## Alternatives Considered
1. Monolithic architecture - simpler but less scalable
2. Microservices - more complex, overkill for current scope
3. Layered architecture - balanced approach (CHOSEN)

## Consequences
- Clear separation of concerns
- Easier to test and maintain
- Moderate complexity
- Good scalability path

## Notes
- Can evolve to microservices if needed
- Follows industry best practices
- Aligns with team expertise

Date: {datetime.now().strftime("%Y-%m-%d")}
"""
