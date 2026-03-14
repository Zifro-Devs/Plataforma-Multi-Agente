"""CLI runner for Gem Team"""
import asyncio
import typer
from rich.console import Console
from rich.table import Table
from src.agents import (
    OrchestratorAgent,
    ResearcherAgent,
    PlannerAgent,
    ImplementerAgent,
    ReviewerAgent,
    BrowserTesterAgent,
    DevOpsAgent,
    DocumentationWriterAgent,
)
from src.utils import PlanManager

app = typer.Typer()
console = Console()


def initialize_orchestrator() -> OrchestratorAgent:
    """Initialize orchestrator with all agents"""
    orchestrator = OrchestratorAgent()
    
    # Register all agents
    orchestrator.register_agent("gem-researcher", ResearcherAgent())
    orchestrator.register_agent("gem-planner", PlannerAgent())
    orchestrator.register_agent("gem-implementer", ImplementerAgent())
    orchestrator.register_agent("gem-reviewer", ReviewerAgent())
    orchestrator.register_agent("gem-browser-tester", BrowserTesterAgent())
    orchestrator.register_agent("gem-devops", DevOpsAgent())
    orchestrator.register_agent("gem-documentation-writer", DocumentationWriterAgent())
    
    return orchestrator


@app.command()
def start(request: str):
    """Start a new orchestration"""
    console.print("\n[bold cyan]💎 Gem Team - Starting Orchestration[/bold cyan]\n")
    console.print(f"[yellow]Request:[/yellow] {request}\n")
    
    orchestrator = initialize_orchestrator()
    
    result = asyncio.run(orchestrator.execute(request))
    
    console.print("\n[bold green]✅ Orchestration Complete![/bold green]\n")
    console.print(result)


@app.command()
def continue_plan(plan_id: str):
    """Continue an existing plan"""
    console.print(f"\n[bold cyan]💎 Gem Team - Continuing Plan: {plan_id}[/bold cyan]\n")
    
    orchestrator = initialize_orchestrator()
    
    result = asyncio.run(orchestrator.execute("continue", plan_id=plan_id))
    
    console.print("\n[bold green]✅ Execution Complete![/bold green]\n")
    console.print(result)


@app.command()
def list_plans():
    """List all plans"""
    plan_manager = PlanManager()
    plans = plan_manager.list_plans()
    
    if not plans:
        console.print("[yellow]No plans found.[/yellow]")
        return
    
    table = Table(title="📋 Plans")
    table.add_column("Plan ID", style="cyan")
    table.add_column("Status", style="green")
    table.add_column("Tasks", style="yellow")
    
    for plan_id in plans:
        plan = plan_manager.load_plan(plan_id)
        if plan:
            table.add_row(
                plan_id,
                plan.status.value,
                f"{len(plan.tasks)} tasks"
            )
    
    console.print(table)


@app.command()
def show_plan(plan_id: str):
    """Show plan details"""
    plan_manager = PlanManager()
    plan = plan_manager.load_plan(plan_id)
    
    if not plan:
        console.print(f"[red]Plan not found: {plan_id}[/red]")
        return
    
    console.print(f"\n[bold cyan]📋 Plan: {plan_id}[/bold cyan]\n")
    console.print(f"[yellow]Status:[/yellow] {plan.status.value}")
    console.print(f"[yellow]Objective:[/yellow] {plan.objective}")
    console.print(f"[yellow]Total Tasks:[/yellow] {len(plan.tasks)}")
    console.print(f"[yellow]Max Wave:[/yellow] {plan.get_max_wave()}\n")
    
    if plan.tldr:
        console.print(f"[bold]Summary:[/bold]\n{plan.tldr}\n")
    
    # Tasks by status
    completed = sum(1 for t in plan.tasks if t.status == "completed")
    pending = sum(1 for t in plan.tasks if t.status == "pending")
    failed = sum(1 for t in plan.tasks if t.status == "failed")
    
    console.print(f"[green]✅ Completed:[/green] {completed}")
    console.print(f"[yellow]⏳ Pending:[/yellow] {pending}")
    console.print(f"[red]❌ Failed:[/red] {failed}\n")


@app.command()
def ui():
    """Launch Streamlit UI"""
    import subprocess
    console.print("[bold cyan]🚀 Launching Streamlit UI...[/bold cyan]\n")
    subprocess.run(["streamlit", "run", "app.py"])


if __name__ == "__main__":
    app()
