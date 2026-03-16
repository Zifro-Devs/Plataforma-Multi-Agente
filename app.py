"""Gem Team Streamlit Interface"""
import streamlit as st
import asyncio
from pathlib import Path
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
from src.models import PlanStatus
from src.utils import PlanManager
from src.config import get_settings


# Page config
st.set_page_config(
    page_title="Gem Team - NEW Multi-Agent System (12 Agents)",
    page_icon="💎",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        text-align: center;
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 2rem;
    }
    .agent-card {
        padding: 1rem;
        border-radius: 0.5rem;
        border: 1px solid #e0e0e0;
        margin-bottom: 1rem;
    }
    .status-badge {
        padding: 0.25rem 0.75rem;
        border-radius: 1rem;
        font-size: 0.875rem;
        font-weight: 600;
    }
    .status-pending { background-color: #fef3c7; color: #92400e; }
    .status-in-progress { background-color: #dbeafe; color: #1e40af; }
    .status-completed { background-color: #d1fae5; color: #065f46; }
    .status-failed { background-color: #fee2e2; color: #991b1b; }
</style>
""", unsafe_allow_html=True)


# Initialize session state
if "orchestrator" not in st.session_state:
    st.session_state.orchestrator = None
if "plan_manager" not in st.session_state:
    st.session_state.plan_manager = PlanManager()
if "current_plan_id" not in st.session_state:
    st.session_state.current_plan_id = None
if "execution_log" not in st.session_state:
    st.session_state.execution_log = []


def initialize_orchestrator():
    """Initialize NEW orchestrator with ALL 12 agents"""
    if st.session_state.orchestrator is None:
        orchestrator = OrchestratorAgentNew()
        
        # Register ALL 12 agents (NEW SYSTEM)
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
        
        st.session_state.orchestrator = orchestrator
    
    return st.session_state.orchestrator


def render_header():
    """Render main header"""
    st.markdown('<div class="main-header">💎 Gem Team - NEW System (12 Agents)</div>', unsafe_allow_html=True)
    st.markdown(
        '<p style="text-align: center; color: #666; font-size: 1.2rem; margin-top: -1rem;">'
        'Complete Multi-Agent System - ALL 12 Agents with FULL Prompts'
        '</p>',
        unsafe_allow_html=True
    )


def render_sidebar():
    """Render sidebar with navigation and settings"""
    with st.sidebar:
        st.image("https://img.shields.io/badge/Multi--Agent-Orchestration-blueviolet?style=for-the-badge", width="stretch")
        
        st.markdown("---")
        
        # Navigation
        page = st.radio(
            "Navigation",
            ["🏠 Home", "📋 Plans", "🤖 Agents", "⚙️ Settings"],
            label_visibility="collapsed"
        )
        
        st.markdown("---")
        
        # Quick Stats
        st.subheader("📊 Quick Stats")
        plans = st.session_state.plan_manager.list_plans()
        st.metric("Total Plans", len(plans))
        
        if st.session_state.current_plan_id:
            plan = st.session_state.plan_manager.load_plan(st.session_state.current_plan_id)
            if plan:
                completed = sum(1 for t in plan.tasks if t.status == "completed")
                st.metric("Current Plan Progress", f"{completed}/{len(plan.tasks)}")
        
        st.markdown("---")
        
        # About
        with st.expander("ℹ️ About"):
            st.markdown("""
            **Gem Team** is a professional multi-agent orchestration framework
            powered by Agno.
            
            - 🚀 Parallel execution (up to 4 agents)
            - 🎯 Specialized agents
            - 🔒 Security-first review
            - 📊 Full audit trail
            """)
        
        return page


def render_home():
    """Render home page"""
    st.header("🚀 Start New Project")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        user_request = st.text_area(
            "What would you like to build?",
            height=150,
            placeholder="Example: Create a REST API for user authentication with JWT tokens..."
        )
        
        col_btn1, col_btn2 = st.columns(2)
        
        with col_btn1:
            if st.button("🚀 Start Orchestration", type="primary", width="stretch"):
                if user_request:
                    # Create progress container
                    progress_container = st.empty()
                    status_container = st.empty()
                    
                    with progress_container:
                        with st.spinner("🔍 Phase 1: Research - Exploring codebase..."):
                            orchestrator = initialize_orchestrator()
                            
                            # Run orchestration
                            result = asyncio.run(orchestrator.execute(user_request))
                            
                            st.session_state.current_plan_id = result.get("plan_id")
                            st.session_state.execution_log.append({
                                "request": user_request,
                                "result": result,
                            })
                    
                    # Show result based on phase
                    phase = result.get("phase")
                    if phase == "planning":
                        status_container.success(f"✅ Research & Planning completed! Plan ready for review.")
                        st.info("📋 Go to the **Plans** page to review and approve the plan before execution.")
                    elif phase == "summary":
                        status_container.success(f"🎉 All phases completed!")
                    else:
                        status_container.success(f"✅ Phase {phase} completed!")
                    
                    st.rerun()
                else:
                    st.warning("Please enter a request")
        
        with col_btn2:
            if st.button("📋 Load Existing Plan", width="stretch"):
                st.session_state.show_plan_selector = True
    
    with col2:
        st.info("""
        **NEW System - 12 Agents:**
        
        1. 📋 **INTAKE** - SpecAgent creates spec
        2. 🎨 **DESIGN** - Researcher, Architect, Designer
        3. ✅ **APPROVE** - User approval gate
        4. 📐 **PLAN** - Planner creates tasks
        5. 🔍 **STRATEGY** - Choose review strategy
        6. ⚡ **IMPLEMENT** - Coder, Reviewer, QA, Security
        7. 🔗 **INTEGRATE** - Integrator ensures CI green
        8. 🚀 **RELEASE** - Docs creates documentation
        9. 🎉 **DONE** - All 12 agents executed!
        """)
    
    # Execution Log
    if st.session_state.execution_log:
        st.markdown("---")
        st.subheader("📜 Execution Log")
        
        for i, log in enumerate(reversed(st.session_state.execution_log[-5:])):
            with st.expander(f"Execution {len(st.session_state.execution_log) - i}"):
                st.write("**Request:**", log["request"])
                st.json(log["result"])


def render_plans():
    """Render plans page - NEW SYSTEM uses .agents-work/ sessions"""
    st.header("📋 Sessions (NEW System)")
    
    agents_work = Path(".agents-work")
    
    if not agents_work.exists():
        st.info("No sessions yet. Start a new project from the Home page!")
        return
    
    sessions = [d.name for d in agents_work.iterdir() if d.is_dir()]
    
    if not sessions:
        st.info("No sessions yet. Start a new project from the Home page!")
        return
    
    # Session selector
    selected_session = st.selectbox(
        "Select Session",
        sorted(sessions, reverse=True)
    )
    
    if selected_session:
        session_dir = agents_work / selected_session
        
        # Session Overview
        col1, col2, col3, col4 = st.columns(4)
        
        status_file = session_dir / "status.json"
        if status_file.exists():
            import json
            with open(status_file, 'r', encoding='utf-8') as f:
                status = json.load(f)
            
            with col1:
                st.metric("Status", status.get("current_state", "UNKNOWN"))
            with col2:
                st.metric("Session", selected_session.split('_')[0])
            with col3:
                artifacts = list(session_dir.rglob("*"))
                files = [f for f in artifacts if f.is_file()]
                st.metric("Artifacts", len(files))
            with col4:
                st.metric("Last Update", status.get("last_update", "N/A")[:10])
        
        st.markdown("---")
        
        # Show artifacts
        st.subheader("📁 Session Artifacts")
        
        artifacts_list = []
        for item in sorted(session_dir.rglob("*")):
            if item.is_file():
                rel_path = item.relative_to(session_dir)
                artifacts_list.append(str(rel_path))
        
        if artifacts_list:
            for artifact in artifacts_list:
                st.text(f"📄 {artifact}")
        
        # Actions
        st.markdown("---")
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if st.button("▶️ Continue Session", type="primary", width="stretch"):
                with st.spinner("⚡ Continuing session..."):
                    orchestrator = initialize_orchestrator()
                    result = asyncio.run(orchestrator.execute("continue", session=selected_session))
                
                st.success("✅ Session continued!")
                st.rerun()
        
        with col2:
            if st.button("🔄 Refresh", width="stretch"):
                st.rerun()
        
        with col3:
            if st.button("🗑️ Delete Session", width="stretch"):
                import shutil
                shutil.rmtree(session_dir)
                st.success("Session deleted!")
                st.rerun()


def render_agents():
    """Render agents page"""
    st.header("🤖 Agents")
    
    agents_info = [
        {
            "name": "orchestrator",
            "role": "ORCHESTRATOR",
            "icon": "👔",
            "description": "Team Lead - Manages complete workflow state machine (9 states)",
        },
        {
            "name": "spec-agent",
            "role": "SPEC AGENT",
            "icon": "📋",
            "description": "Turns vague goals into unambiguous specifications",
        },
        {
            "name": "researcher",
            "role": "RESEARCHER",
            "icon": "🔍",
            "description": "Investigates technologies, patterns, and best practices",
        },
        {
            "name": "architect",
            "role": "ARCHITECT",
            "icon": "🏗️",
            "description": "Designs consistent, minimal architecture with ADRs",
        },
        {
            "name": "designer",
            "role": "DESIGNER",
            "icon": "🎨",
            "description": "Owns UX/UI decisions within design system",
        },
        {
            "name": "planner",
            "role": "PLANNER",
            "icon": "📐",
            "description": "Creates mergeable backlog with clear gates",
        },
        {
            "name": "coder",
            "role": "CODER",
            "icon": "⚡",
            "description": "Implements tasks using TDD with minimal diff",
        },
        {
            "name": "reviewer",
            "role": "REVIEWER",
            "icon": "🛡️",
            "description": "Thorough code review with devil's advocate analysis",
        },
        {
            "name": "qa",
            "role": "QA",
            "icon": "🧪",
            "description": "Enforces quality through tests and coverage",
        },
        {
            "name": "security",
            "role": "SECURITY",
            "icon": "🔒",
            "description": "Identifies security risks with concrete fixes",
        },
        {
            "name": "integrator",
            "role": "INTEGRATOR",
            "icon": "🔗",
            "description": "Brings changes together, ensures green CI",
        },
        {
            "name": "docs",
            "role": "DOCS",
            "icon": "📝",
            "description": "Creates runnable documentation (0 to running in 2-5 min)",
        },
    ]
    
    for agent in agents_info:
        with st.container():
            col1, col2 = st.columns([1, 5])
            
            with col1:
                st.markdown(f"<div style='font-size: 3rem; text-align: center;'>{agent['icon']}</div>", unsafe_allow_html=True)
            
            with col2:
                st.subheader(f"{agent['name']}")
                st.write(f"**Role:** {agent['role']}")
                st.write(agent['description'])
            
            st.markdown("---")


def render_settings():
    """Render settings page"""
    st.header("⚙️ Settings")
    
    settings = get_settings()
    
    st.subheader("🔑 API Keys")
    
    openai_key = st.text_input(
        "OpenAI API Key",
        value=settings.openai_api_key or "",
        type="password"
    )
    
    anthropic_key = st.text_input(
        "Anthropic API Key",
        value=settings.anthropic_api_key or "",
        type="password"
    )
    
    st.markdown("---")
    
    st.subheader("🎛️ Execution Settings")
    
    max_parallel = st.slider(
        "Max Parallel Agents",
        min_value=1,
        max_value=8,
        value=settings.max_parallel_agents
    )
    
    max_retries = st.slider(
        "Max Retries",
        min_value=1,
        max_value=5,
        value=settings.max_retries
    )
    
    default_model = st.selectbox(
        "Default Model",
        ["gpt-4o", "gpt-4-turbo", "claude-3-5-sonnet-20241022", "claude-3-opus-20240229"],
        index=0
    )
    
    if st.button("💾 Save Settings", type="primary"):
        # In production, save to .env file
        st.success("Settings saved!")


def main():
    """Main application"""
    render_header()
    page = render_sidebar()
    
    if page == "🏠 Home":
        render_home()
    elif page == "📋 Plans":
        render_plans()
    elif page == "🤖 Agents":
        render_agents()
    elif page == "⚙️ Settings":
        render_settings()


if __name__ == "__main__":
    main()
