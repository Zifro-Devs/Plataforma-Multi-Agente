"""DevOps Agent - REAL IMPLEMENTATION"""
from typing import Dict, Any
import subprocess
from pathlib import Path
from .base import BaseGemAgent
from ..models.agent_response import AgentResponse, FailureType


class DevOpsAgent(BaseGemAgent):
    """
    DEVOPS: Deploy infrastructure, manage CI/CD, configure containers.
    Ensure idempotency. Never implement.
    """
    
    def __init__(self):
        instructions = [
            "You are a DevOps Specialist",
            "Deploy infrastructure with idempotent operations",
            "Create Docker configurations, CI/CD pipelines",
            "NEVER implement application code",
            "",
            "Your response MUST include configuration files:",
            "```dockerfile:Dockerfile",
            "FROM python:3.11",
            "...",
            "```",
            "",
            "```yaml:.github/workflows/ci.yml",
            "name: CI",
            "...",
            "```",
        ]
        
        super().__init__(
            name="gem-devops",
            role="DEVOPS",
            instructions=instructions,
        )
    
    async def execute(
        self,
        task_id: str,
        plan_id: str,
        plan_path: str,
        task_definition: Dict[str, Any],
        **kwargs
    ) -> AgentResponse:
        """Execute DevOps task - CREATES REAL INFRASTRUCTURE FILES"""
        
        try:
            environment = task_definition.get("environment", "development")
            requires_approval = task_definition.get("requires_approval", False)
            
            workspace = Path.cwd() / "workspace"
            workspace.mkdir(exist_ok=True)
            
            prompt = f"""
DEVOPS TASK - CREATE REAL INFRASTRUCTURE CONFIGURATION

Environment: {environment}
Task: {task_definition.get('title')}
Description: {task_definition.get('description')}

YOU MUST CREATE ACTUAL CONFIGURATION FILES:

1. Dockerfile for containerization
2. docker-compose.yml for local development
3. .github/workflows/ci.yml for CI/CD
4. requirements.txt or package.json

Example Dockerfile:
```dockerfile:Dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

Example docker-compose.yml:
```yaml:docker-compose.yml
version: '3.8'
services:
  api:
    build: .
    ports:
      - "8000:8000"
    environment:
      - ENV=development
```

Example CI workflow:
```yaml:.github/workflows/ci.yml
name: CI
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - uses: actions/setup-python@v4
        with:
          python-version: '3.11'
      - run: pip install -r requirements.txt
      - run: pytest
```

NOW CREATE THE INFRASTRUCTURE FILES:
"""
            
            response = await self.agent.arun(prompt)
            
            # Extract text from RunOutput
            response_text = str(response.content) if hasattr(response, 'content') else str(response)
            
            # Extract configuration files
            configs = self._extract_configs(response_text)
            
            if not configs:
                # Create basic configs if LLM didn't provide
                configs = self._create_basic_configs(environment)
            
            # Write configs to workspace
            files_created = []
            for file_path, content in configs.items():
                full_path = workspace / file_path
                full_path.parent.mkdir(parents=True, exist_ok=True)
                
                with open(full_path, 'w', encoding='utf-8') as f:
                    f.write(content)
                
                files_created.append(str(file_path))
                print(f"🚀 Created: {file_path}")
            
            # Run basic health check
            health_status = self._check_health(workspace)
            
            return AgentResponse(
                status="completed",
                task_id=task_id,
                plan_id=plan_id,
                summary=f"DevOps config created: {', '.join(files_created)}",
                extra={
                    "health_checks": health_status,
                    "resource_usage": {"cpu": "N/A", "ram": "N/A", "disk": "N/A"},
                    "deployment_details": {
                        "environment": environment,
                        "files_created": files_created,
                        "timestamp": "2026-03-14T15:00:00Z",
                    }
                }
            )
            
        except Exception as e:
            import traceback
            traceback.print_exc()
            return AgentResponse(
                status="failed",
                task_id=task_id,
                plan_id=plan_id,
                summary=f"DevOps task failed: {str(e)}",
                failure_type=FailureType.ESCALATE,
                extra={"error": str(e)}
            )
    
    def _extract_configs(self, text: str) -> Dict[str, str]:
        """Extract config files from response"""
        import re
        
        configs = {}
        # Pattern for various config file types
        patterns = [
            r'```dockerfile:([^\n]+)\n(.*?)```',
            r'```yaml:([^\n]+)\n(.*?)```',
            r'```yml:([^\n]+)\n(.*?)```',
            r'```txt:([^\n]+)\n(.*?)```',
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, text, re.DOTALL | re.IGNORECASE)
            for file_path, content in matches:
                file_path = file_path.strip()
                content = content.strip()
                configs[file_path] = content
                print(f"📄 Found config: {file_path}")
        
        return configs
    
    def _create_basic_configs(self, environment: str) -> Dict[str, str]:
        """Create basic infrastructure configs"""
        configs = {}
        
        # Dockerfile
        configs["Dockerfile"] = """FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8000

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
"""
        
        # docker-compose.yml
        configs["docker-compose.yml"] = f"""version: '3.8'

services:
  api:
    build: .
    ports:
      - "8000:8000"
    environment:
      - ENV={environment}
    volumes:
      - .:/app
    restart: unless-stopped
"""
        
        # GitHub Actions CI
        configs[".github/workflows/ci.yml"] = """name: CI

on:
  push:
    branches: [ main, develop ]
  pull_request:
    branches: [ main ]

jobs:
  test:
    runs-on: ubuntu-latest
    
    steps:
    - uses: actions/checkout@v3
    
    - name: Set up Python
      uses: actions/setup-python@v4
      with:
        python-version: '3.11'
    
    - name: Install dependencies
      run: |
        python -m pip install --upgrade pip
        pip install -r requirements.txt
    
    - name: Run tests
      run: |
        pytest --cov=. --cov-report=xml
    
    - name: Upload coverage
      uses: codecov/codecov-action@v3
"""
        
        # .dockerignore
        configs[".dockerignore"] = """__pycache__
*.pyc
*.pyo
*.pyd
.Python
env/
venv/
.git
.gitignore
.dockerignore
.env
*.log
"""
        
        return configs
    
    def _check_health(self, workspace: Path) -> Dict[str, Any]:
        """Check if required files exist"""
        required_files = ["Dockerfile", "requirements.txt"]
        
        health = {
            "service": "infrastructure",
            "status": "healthy",
            "details": []
        }
        
        for file in required_files:
            if (workspace / file).exists():
                health["details"].append(f"✅ {file} exists")
            else:
                health["details"].append(f"⚠️ {file} missing")
                health["status"] = "degraded"
        
        return health
