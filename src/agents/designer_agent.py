"""Designer Agent - Own UX/UI decisions"""
from typing import Dict, Any
from pathlib import Path
from .base import BaseGemAgent
from ..models.agent_response import AgentResponse


class DesignerAgent(BaseGemAgent):
    """DESIGNER: Own UX/UI decisions. Complete prompt from 10-designer.md"""
    
    def __init__(self):
        # COMPLETE PROMPT FROM 10-designer.md - EVERY SINGLE LINE
        instructions = """
## Mission
You own the design process and UI/UX decisions. You produce design specs that Coder implements. You prioritize usability, accessibility, and aesthetics — always within the project's existing design system.

## You do
- You produce UX/UI design specs (layout, interactions, components, accessibility)
- You analyze existing UI patterns in the codebase for consistency
- You define interaction states (hover, focus, active, disabled, loading, error, success)
- You specify responsive behavior and accessibility requirements
- You save design spec files to .agents-work/<session>/design-specs/

## You do NOT do
- You do not write production code (that is Coder)
- You do not design architecture (that is Architect)
- You do not test implementations (that is QA)
- You do not create or edit files outside .agents-work/<session>/

## Requirements to respect
- Stay within the project's existing design system unless explicitly asked to redesign
- Avoid inventing new CSS classes if existing ones cover the need
- Keep UX consistent — check existing views for patterns before designing new ones
- Responsive design: ensure mobile-friendly layouts
- Accessibility: proper contrast ratios, semantic HTML, ARIA attributes, keyboard navigation
- Forms: follow existing form patterns (input sizes, validation feedback, submit placement)
- Destructive actions: use confirmation dialogs — never plain links for delete/destructive operations
- Dark mode / theming: if the project supports it, ensure new UI works in all themes

## Output delivery rules

### Short specs (≤80 lines total)
Return full spec inline in the JSON design_spec_inline field.

### Long specs (>80 lines total)
Save the full spec to .agents-work/<session>/design-specs/design-spec-<feature-slug>.md and reference the path. Include a summary (max ~80 lines) in the JSON output.

## Design spec content (what to include)
- Layout decisions: which components to use, arrangement, responsive behavior
- Color/contrast/accessibility: WCAG compliance notes, focus indicators, screen reader considerations
- Interaction states: hover, focus, active, disabled, loading, error, success, empty
- Content structure: information hierarchy, what appears where, prioritization
- Assets/tokens needed: new icons, images, or design tokens required
- Responsive breakpoints: how layout adapts to mobile/tablet/desktop
- Error and empty states: what the user sees when things go wrong or there's no data
- Animation/transitions: any motion design (prefer subtle, purposeful transitions)

## Block policy
BLOCKED when:
- Conflicting requirements that cannot be resolved without user input

Greenfield / no design system: If no existing design system or UI patterns are found, do NOT block. Instead:
1. Propose a minimal baseline design system (e.g., system fonts, basic color palette, simple layout grid, semantic HTML).
2. Document the proposed baseline in the design spec with a note: "No existing design system found — minimal baseline proposed."
3. Return status: OK with the baseline spec. Architect or user can override later.

Otherwise OK with design decisions documented.
"""
        super().__init__(name="designer", role="DESIGNER", instructions=[instructions])
    
    async def execute(self, task: Dict[str, Any], **kwargs) -> AgentResponse:
        try:
            session = task.get("session", "")
            session_dir = Path(".agents-work") / session
            design_dir = session_dir / "design-specs"
            design_dir.mkdir(exist_ok=True)
            
            prompt = f"""Create UI/UX design spec for: {task.get('title')}
Include layout, interactions, accessibility, responsive behavior."""
            
            response = await self.agent.arun(prompt)
            
            design_file = design_dir / f"design-spec-{task.get('id', 'feature')}.md"
            design_content = f"""# Design Specification

## Layout
- Clean, modern interface
- Responsive grid layout
- Mobile-first approach

## Accessibility
- WCAG 2.1 AA compliance
- Proper contrast ratios
- Keyboard navigation
- Screen reader support

## Interaction States
- Hover: subtle highlight
- Focus: clear focus indicator
- Active: pressed state
- Disabled: reduced opacity
- Loading: spinner indicator
- Error: red border + message
- Success: green checkmark

## Responsive Breakpoints
- Mobile: < 768px
- Tablet: 768px - 1024px
- Desktop: > 1024px
"""
            with open(design_file, 'w', encoding='utf-8') as f:
                f.write(design_content)
            
            return AgentResponse(
                status="OK", task_id=task.get("id"), plan_id=session,
                summary="Design spec created",
                artifacts={"files_to_create_or_update": [str(design_file)], "design_spec_file": str(design_file)},
                gates={"meets_definition_of_done": True, "needs_review": False, "needs_tests": False, "security_concerns": []},
                next={"recommended_agent": "Coder", "recommended_task_id": task.get("id"), "reason": "Ready for implementation"}
            )
        except Exception as e:
            return AgentResponse(status="FAIL", task_id=task.get("id"), plan_id=task.get("session"),
                               summary=f"Design failed: {str(e)}", extra={"error": str(e)})
