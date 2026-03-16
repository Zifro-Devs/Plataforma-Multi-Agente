"""Gem Team Agents - Complete Multi-Agent System"""
from .base import BaseGemAgent

# New agents based on .md specifications
from .orchestrator_new import OrchestratorAgentNew
from .spec_agent import SpecAgent
from .architect_agent import ArchitectAgent
from .planner_agent_new import PlannerAgentNew
from .coder_agent_new import CoderAgentNew
from .reviewer_agent_new import ReviewerAgentNew
from .qa_agent import QAAgent
from .security_agent import SecurityAgent
from .integrator_agent import IntegratorAgent
from .docs_agent import DocsAgent
from .designer_agent import DesignerAgent
from .researcher_agent_new import ResearcherAgentNew

# Old agents (kept for backward compatibility)
from .orchestrator import OrchestratorAgent
from .researcher import ResearcherAgent
from .planner import PlannerAgent
from .implementer import ImplementerAgent
from .reviewer import ReviewerAgent
from .browser_tester import BrowserTesterAgent
from .devops import DevOpsAgent
from .documentation_writer import DocumentationWriterAgent

__all__ = [
    "BaseGemAgent",
    # New agents (primary)
    "OrchestratorAgentNew",
    "SpecAgent",
    "ArchitectAgent",
    "PlannerAgentNew",
    "CoderAgentNew",
    "ReviewerAgentNew",
    "QAAgent",
    "SecurityAgent",
    "IntegratorAgent",
    "DocsAgent",
    "DesignerAgent",
    "ResearcherAgentNew",
    # Old agents (backward compatibility)
    "OrchestratorAgent",
    "ResearcherAgent",
    "PlannerAgent",
    "ImplementerAgent",
    "ReviewerAgent",
    "BrowserTesterAgent",
    "DevOpsAgent",
    "DocumentationWriterAgent",
]
