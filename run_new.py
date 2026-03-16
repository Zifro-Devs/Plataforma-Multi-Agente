"""CLI runner for NEW Gem Team - Complete Multi-Agent System"""
import asyncio
import typer
from rich.console import Console
from rich.table import Table
from pathlib import Path
import json

from src.agents import (
    OrchestratorAgentNew,
    SpecAgent,
    ArchitectAgent,
    PlannerAgentNew,
    CoderAgentNew,
    ReviewerAgentNew,
    QAAgent,
    SecurityAgent,
    IntegratorAgent,
    DocsAgent,
    DesignerAgent,
    ResearcherAgentNew,
)

app = typer.Typer()
console = Console()


def initialize_orchestrator() -> OrchestratorAgentNew:
    """Initialize orchestrator with all NEW agents"""
    orchestrator = OrchestratorAgentNew()
    
    # Register all agents with their exact names from the .md files
    orchestrator.register_agent("spec-agent", SpecAgent())
    orchestrator.register_agent("architect", ArchitectAgent())
    orchestrator.register_agent("planner", PlannerAgentNew())
    orchestrator.register_agent("coder", CoderAgentNew())
    orchestrator.register_agent("reviewer", ReviewerAgentNew())
    orchestrator.register_agent("qa", QAAgent())
    orchestrator.register_agent("security", SecurityAgent())
    orchestrator.register_agent("integrator", IntegratorAgent())
    orchestrator.register_agent("docs", DocsAgent())
    orchestrator.register_agent("designer", DesignerAgent())
    orchestrator.register_agent("researcher", ResearcherAgentNew())
    
    return orchestrator


@app.command()
def start(request: str):
    """Start a new orchestration with the NEW multi-agent system"""
    console.print("\n[bold cyan]💎 Gem Team - NEW Multi-Agent System[/bold cyan]\n")
    console.print(f"[yellow]Request:[/yellow] {request}\n")
    
    orchestrator = initialize_orchestrator()
    
    result = asyncio.run(orchestrator.execute(request))
    
    console.print("\n[bold green]✅ Orchestration Complete![/bold green]\n")
    console.print(result)


@app.command()
def continue_session(session: str):
    """Continue an existing session"""
    console.print(f"\n[bold cyan]💎 Gem Team - Continuing Session: {session}[/bold cyan]\n")
    
    orchestrator = initialize_orchestrator()
    
    result = asyncio.run(orchestrator.execute("continue", session=session))
    
    console.print("\n[bold green]✅ Execution Complete![/bold green]\n")
    console.print(result)


@app.command()
def list_sessions():
    """List all sessions"""
    agents_work = Path(".agents-work")
    
    if not agents_work.exists():
        console.print("[yellow]No sessions found.[/yellow]")
        return
    
    sessions = [d.name for d in agents_work.iterdir() if d.is_dir()]
    
    if not sessions:
        console.print("[yellow]No sessions found.[/yellow]")
        return
    
    table = Table(title="📋 Sessions")
    table.add_column("Session", style="cyan")
    table.add_column("Status", style="green")
    table.add_column("Last Update", style="yellow")
    
    for session in sorted(sessions):
        status_file = agents_work / session / "status.json"
        if status_file.exists():
            with open(status_file, 'r', encoding='utf-8') as f:
                status = json.load(f)
            table.add_row(
                session,
                status.get("current_state", "UNKNOWN"),
                status.get("last_update", "N/A")
            )
        else:
            table.add_row(session, "UNKNOWN", "N/A")
    
    console.print(table)


@app.command()
def show_session(session: str):
    """Show session details"""
    session_dir = Path(".agents-work") / session
    
    if not session_dir.exists():
        console.print(f"[red]Session not found: {session}[/red]")
        return
    
    console.print(f"\n[bold cyan]📋 Session: {session}[/bold cyan]\n")
    
    # Read status.json
    status_file = session_dir / "status.json"
    if status_file.exists():
        with open(status_file, 'r', encoding='utf-8') as f:
            status = json.load(f)
        
        console.print(f"[yellow]Current State:[/yellow] {status.get('current_state')}")
        console.print(f"[yellow]Last Update:[/yellow] {status.get('last_update')}")
        console.print(f"[yellow]CI Status:[/yellow] {status.get('last_ci_result')}\n")
        
        if status.get("assumptions"):
            console.print("[bold]Assumptions:[/bold]")
            for assumption in status.get("assumptions", []):
                console.print(f"  • {assumption}")
            console.print()
        
        if status.get("known_issues"):
            console.print("[bold]Known Issues:[/bold]")
            for issue in status.get("known_issues", []):
                console.print(f"  • {issue}")
            console.print()
    
    # List artifacts
    console.print("[bold]Artifacts:[/bold]")
    for item in session_dir.rglob("*"):
        if item.is_file():
            rel_path = item.relative_to(session_dir)
            console.print(f"  📄 {rel_path}")
    console.print()


@app.command()
def ui():
    """Launch Streamlit UI"""
    import subprocess
    console.print("[bold cyan]🚀 Launching Streamlit UI...[/bold cyan]\n")
    subprocess.run(["streamlit", "run", "app.py"])


@app.command()
def info():
    """Show system information"""
    console.print("\n[bold cyan]💎 Gem Team - NEW Multi-Agent System[/bold cyan]\n")
    console.print("[bold]Agents:[/bold]")
    console.print("  • SpecAgent - Turn vague goals into specifications")
    console.print("  • Architect - Design consistent architecture")
    console.print("  • Planner - Create task backlog")
    console.print("  • Coder - Implement tasks with TDD")
    console.print("  • Reviewer - Thorough code review")
    console.print("  • QA - Enforce quality through tests")
    console.print("  • Security - Identify security risks")
    console.print("  • Integrator - Bring changes together")
    console.print("  • Docs - Create runnable documentation")
    console.print("  • Designer - Own UX/UI decisions")
    console.print("  • Researcher - Investigate and analyze")
    console.print("\n[bold]Workflow:[/bold]")
    console.print("  Full: INTAKE → DESIGN → APPROVE_DESIGN → PLAN → REVIEW_STRATEGY → IMPLEMENT_LOOP → INTEGRATE → RELEASE → DONE")
    console.print("  Lean: INTAKE_LEAN → IMPLEMENT_LOOP → INTEGRATE → DONE")
    console.print("\n[bold]Session Storage:[/bold]")
    console.print("  All artifacts stored in: .agents-work/YYYY-MM-DD_<slug>/")
    console.print()


if __name__ == "__main__":
    app()
