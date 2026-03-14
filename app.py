"""Gem Team Streamlit Interface"""
import streamlit as st
import asyncio
from pathlib import Path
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
from src.models import PlanStatus
from src.utils import PlanManager
from src.config import get_settings


# Page config
st.set_page_config(
    page_title="Gem Team - Multi-Agent Orchestration",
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
    """Initialize orchestrator and register agents"""
    if st.session_state.orchestrator is None:
        orchestrator = OrchestratorAgent()
        
        # Register all agents
        orchestrator.register_agent("gem-researcher", ResearcherAgent())
        orchestrator.register_agent("gem-planner", PlannerAgent())
        orchestrator.register_agent("gem-implementer", ImplementerAgent())
        orchestrator.register_agent("gem-reviewer", ReviewerAgent())
        orchestrator.register_agent("gem-browser-tester", BrowserTesterAgent())
        orchestrator.register_agent("gem-devops", DevOpsAgent())
        orchestrator.register_agent("gem-documentation-writer", DocumentationWriterAgent())
        
        st.session_state.orchestrator = orchestrator
    
    return st.session_state.orchestrator


def render_header():
    """Render main header"""
    st.markdown('<div class="main-header">💎 Gem Team</div>', unsafe_allow_html=True)
    st.markdown(
        '<p style="text-align: center; color: #666; font-size: 1.2rem; margin-top: -1rem;">'
        'Multi-Agent Orchestration Framework'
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
        **How it works:**
        
        1. 🔍 **Research** - Explore codebase
        2. 📐 **Planning** - Design DAG plan
        3. ⚡ **Execution** - Build in parallel
        4. 📊 **Summary** - Review results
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
    """Render plans page"""
    st.header("📋 Plans")
    
    plans = st.session_state.plan_manager.list_plans()
    
    if not plans:
        st.info("No plans yet. Start a new project from the Home page!")
        return
    
    # Plan selector
    selected_plan_id = st.selectbox(
        "Select Plan",
        plans,
        index=plans.index(st.session_state.current_plan_id) if st.session_state.current_plan_id in plans else 0
    )
    
    if selected_plan_id:
        plan = st.session_state.plan_manager.load_plan(selected_plan_id)
        
        if plan:
            # Plan Overview
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric("Status", plan.status.value)
            with col2:
                st.metric("Total Tasks", len(plan.tasks))
            with col3:
                completed = sum(1 for t in plan.tasks if t.status == "completed")
                st.metric("Completed", completed)
            with col4:
                st.metric("Max Wave", plan.get_max_wave())
            
            st.markdown("---")
            
            # TLDR
            if plan.tldr:
                st.subheader("📝 Summary")
                st.info(plan.tldr)
            
            # Tasks by Wave
            st.subheader("🌊 Tasks by Wave")
            
            for wave in range(1, plan.get_max_wave() + 1):
                with st.expander(f"Wave {wave}", expanded=(wave == 1)):
                    wave_tasks = plan.get_tasks_by_wave(wave)
                    
                    for task in wave_tasks:
                        status_class = f"status-{task.status.value.replace('_', '-')}"
                        
                        st.markdown(f"""
                        <div class="agent-card">
                            <div style="display: flex; justify-content: space-between; align-items: center;">
                                <div>
                                    <strong>{task.id}</strong>: {task.title}
                                    <br>
                                    <small>Agent: {task.agent} | Priority: {task.priority.value}</small>
                                </div>
                                <span class="status-badge {status_class}">{task.status.value}</span>
                            </div>
                        </div>
                        """, unsafe_allow_html=True)
            
            # Actions
            st.markdown("---")
            col1, col2, col3 = st.columns(3)
            
            with col1:
                if st.button("▶️ Continue Execution", type="primary", width="stretch"):
                    # Approve plan if pending
                    if plan.status == PlanStatus.PENDING_APPROVAL:
                        plan.status = PlanStatus.APPROVED
                        st.session_state.plan_manager.save_plan(plan)
                        st.info("✅ Plan approved! Starting execution...")
                    
                    with st.spinner("⚡ Executing tasks..."):
                        orchestrator = initialize_orchestrator()
                        result = asyncio.run(orchestrator.execute("continue", plan_id=selected_plan_id))
                    
                    st.success("✅ Execution phase completed!")
                    st.rerun()
            
            with col2:
                if st.button("🔄 Refresh", width="stretch"):
                    st.rerun()
            
            with col3:
                if st.button("🗑️ Delete Plan", width="stretch"):
                    if st.session_state.plan_manager.delete_plan(selected_plan_id):
                        st.success("Plan deleted!")
                        st.session_state.current_plan_id = None
                        st.rerun()


def render_agents():
    """Render agents page"""
    st.header("🤖 Agents")
    
    agents_info = [
        {
            "name": "gem-orchestrator",
            "role": "ORCHESTRATOR",
            "icon": "👔",
            "description": "Team Lead - Coordinates workflow, delegates tasks, synthesizes results",
        },
        {
            "name": "gem-researcher",
            "role": "RESEARCHER",
            "icon": "🔍",
            "description": "Explores codebase, identifies patterns, maps dependencies",
        },
        {
            "name": "gem-planner",
            "role": "PLANNER",
            "icon": "📐",
            "description": "Designs DAG-based plans, decomposes tasks, identifies failure modes",
        },
        {
            "name": "gem-implementer",
            "role": "IMPLEMENTER",
            "icon": "⚡",
            "description": "Writes code using TDD, follows plan specifications",
        },
        {
            "name": "gem-reviewer",
            "role": "REVIEWER",
            "icon": "🛡️",
            "description": "Scans for security issues, detects secrets, verifies PRD compliance",
        },
        {
            "name": "gem-browser-tester",
            "role": "BROWSER TESTER",
            "icon": "🌐",
            "description": "Runs E2E scenarios, verifies UI/UX, checks accessibility",
        },
        {
            "name": "gem-devops",
            "role": "DEVOPS",
            "icon": "🚀",
            "description": "Deploys infrastructure, manages CI/CD, configures containers",
        },
        {
            "name": "gem-documentation-writer",
            "role": "DOCUMENTATION WRITER",
            "icon": "📝",
            "description": "Writes technical docs, generates diagrams, maintains code-doc parity",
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
