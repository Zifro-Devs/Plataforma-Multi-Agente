"""Base agent class for all Gem Team agents"""
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
from pathlib import Path
import yaml
from datetime import datetime
from agno.agent import Agent
from ..models.agent_response import AgentResponse
from ..config import get_settings


class BaseGemAgent(ABC):
    """Base class for all Gem Team agents"""
    
    def __init__(
        self,
        name: str,
        role: str,
        model: Optional[str] = None,
        tools: Optional[list] = None,
        instructions: Optional[list] = None,
    ):
        self.name = name
        self.role = role
        self.settings = get_settings()
        self.retry_count = 0
        self.max_retries = self.settings.max_retries
        
        # Set environment variables for OpenRouter/custom endpoints
        import os
        if self.settings.openai_api_key:
            os.environ["OPENAI_API_KEY"] = self.settings.openai_api_key
        if self.settings.openai_api_base:
            os.environ["OPENAI_BASE_URL"] = self.settings.openai_api_base
        
        # Create Agno agent
        self.agent = Agent(
            name=name,
            model=model or self.settings.default_model,
            tools=tools or [],
            instructions=instructions or [],
            markdown=True,
        )
    
    @abstractmethod
    async def execute(self, **kwargs) -> AgentResponse:
        """Execute agent task - must be implemented by subclasses"""
        pass
    
    def log_failure(
        self,
        plan_id: str,
        task_id: Optional[str],
        error: str,
        details: Dict[str, Any]
    ) -> None:
        """Log failure to YAML file"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        log_dir = self.settings.plans_path / plan_id / "logs"
        log_dir.mkdir(parents=True, exist_ok=True)
        
        task_suffix = f"_{task_id}" if task_id else ""
        log_file = log_dir / f"{self.name}{task_suffix}_{timestamp}.yaml"
        
        log_data = {
            "agent": self.name,
            "task_id": task_id,
            "plan_id": plan_id,
            "timestamp": datetime.now().isoformat(),
            "error": error,
            "details": details,
        }
        
        with open(log_file, "w", encoding="utf-8") as f:
            yaml.dump(log_data, f, default_flow_style=False, allow_unicode=True)
    
    def should_retry(self) -> bool:
        """Check if agent should retry after failure"""
        return self.retry_count < self.max_retries
    
    def increment_retry(self) -> None:
        """Increment retry counter"""
        self.retry_count += 1
    
    def reset_retry(self) -> None:
        """Reset retry counter"""
        self.retry_count = 0
    
    async def run_with_retry(self, **kwargs) -> AgentResponse:
        """Execute with automatic retry logic"""
        self.reset_retry()
        
        while True:
            try:
                response = await self.execute(**kwargs)
                
                if response.is_success():
                    return response
                
                if response.needs_retry() and self.should_retry():
                    self.increment_retry()
                    print(f"🔄 Retry {self.retry_count}/{self.max_retries} for {self.name}")
                    continue
                
                # Log failure if max retries reached or non-transient failure
                if kwargs.get("task_id"):
                    self.log_failure(
                        plan_id=kwargs["plan_id"],
                        task_id=kwargs.get("task_id"),
                        error=response.summary,
                        details=response.extra
                    )
                
                return response
                
            except Exception as e:
                if self.should_retry():
                    self.increment_retry()
                    print(f"🔄 Retry {self.retry_count}/{self.max_retries} for {self.name} (Exception: {str(e)})")
                    continue
                
                # Log exception
                if kwargs.get("task_id"):
                    self.log_failure(
                        plan_id=kwargs["plan_id"],
                        task_id=kwargs.get("task_id"),
                        error=str(e),
                        details={"exception_type": type(e).__name__}
                    )
                
                raise
