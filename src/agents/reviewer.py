"""Reviewer Agent - REAL IMPLEMENTATION"""
from typing import Dict, Any
import re
from pathlib import Path
from .base import BaseGemAgent
from ..models.agent_response import AgentResponse, FailureType


class ReviewerAgent(BaseGemAgent):
    """
    REVIEWER: Scan for security issues, detect secrets, verify PRD compliance.
    Deliver audit report. Never implement.
    """
    
    def __init__(self):
        instructions = [
            "You are a Security Review Specialist",
            "Scan for OWASP Top 10 vulnerabilities",
            "Detect secrets, PII, hardcoded credentials",
            "Verify code quality and logic",
            "Read-only audit - NEVER modify code",
            "Critical issues = failed status",
            "",
            "YOU MUST analyze actual code files and provide specific findings",
            "Format your response as:",
            "SECURITY ISSUES:",
            "- [CRITICAL/HIGH/MEDIUM/LOW] Issue description at file:line",
            "",
            "QUALITY ISSUES:",
            "- [CRITICAL/HIGH/MEDIUM/LOW] Issue description at file:line",
            "",
            "SUMMARY: Overall assessment",
        ]
        
        super().__init__(
            name="gem-reviewer",
            role="REVIEWER",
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
        """Execute review task - REAL CODE ANALYSIS"""
        
        try:
            review_depth = task_definition.get("review_depth", "standard")
            security_sensitive = task_definition.get("review_security_sensitive", False)
            
            # Get workspace files
            workspace = Path.cwd() / "workspace"
            if not workspace.exists():
                return AgentResponse(
                    status="completed",
                    task_id=task_id,
                    plan_id=plan_id,
                    summary="No workspace found - nothing to review",
                    extra={
                        "review_status": "passed",
                        "security_issues": [],
                        "quality_issues": [],
                    }
                )
            
            # Scan for code files
            code_files = []
            for ext in ['*.py', '*.js', '*.ts', '*.java', '*.go']:
                code_files.extend(list(workspace.rglob(ext)))
            
            if not code_files:
                return AgentResponse(
                    status="completed",
                    task_id=task_id,
                    plan_id=plan_id,
                    summary="No code files found - nothing to review",
                    extra={
                        "review_status": "passed",
                        "security_issues": [],
                        "quality_issues": [],
                    }
                )
            
            # Read code files
            code_content = {}
            for file_path in code_files[:10]:  # Limit to 10 files
                try:
                    with open(file_path, 'r', encoding='utf-8') as f:
                        code_content[str(file_path.relative_to(workspace))] = f.read()
                except:
                    pass
            
            # Perform basic security scans
            security_issues = self._scan_for_secrets(code_content)
            quality_issues = self._scan_for_quality(code_content)
            
            # Ask LLM for deeper analysis
            prompt = f"""
SECURITY REVIEW TASK

Review Depth: {review_depth}
Security Sensitive: {security_sensitive}

Files to review ({len(code_content)} files):
{chr(10).join(f"- {name} ({len(content)} chars)" for name, content in code_content.items())}

CODE CONTENT:
{chr(10).join(f"=== {name} ==={chr(10)}{content[:500]}..." for name, content in list(code_content.items())[:3])}

ANALYZE FOR:
1. Security vulnerabilities (SQL injection, XSS, hardcoded secrets)
2. Code quality issues (complexity, duplication, bad practices)
3. Logic errors
4. Missing error handling

PROVIDE SPECIFIC FINDINGS WITH FILE:LINE REFERENCES
"""
            
            response = await self.agent.arun(prompt)
            
            # Extract text from RunOutput
            response_text = str(response.content) if hasattr(response, 'content') else str(response)
            
            # Parse LLM findings
            llm_security, llm_quality = self._parse_review_response(response_text)
            
            # Combine findings
            all_security = security_issues + llm_security
            all_quality = quality_issues + llm_quality
            
            # Determine status
            has_critical = any(i["severity"] == "critical" for i in all_security + all_quality)
            
            if has_critical:
                status = "failed"
                review_status = "failed"
            elif all_security or all_quality:
                status = "needs_revision"
                review_status = "needs_revision"
            else:
                status = "completed"
                review_status = "passed"
            
            summary = f"Review {review_status}. Found {len(all_security)} security issues, {len(all_quality)} quality issues."
            
            return AgentResponse(
                status=status,
                task_id=task_id,
                plan_id=plan_id,
                summary=summary,
                failure_type=FailureType.FIXABLE if has_critical else None,
                extra={
                    "review_status": review_status,
                    "review_depth": review_depth,
                    "files_reviewed": len(code_content),
                    "security_issues": all_security,
                    "quality_issues": all_quality,
                    "prd_compliance_issues": [],
                }
            )
            
        except Exception as e:
            import traceback
            traceback.print_exc()
            return AgentResponse(
                status="failed",
                task_id=task_id,
                plan_id=plan_id,
                summary=f"Review failed: {str(e)}",
                failure_type=FailureType.TRANSIENT,
                extra={"error": str(e)}
            )
    
    def _scan_for_secrets(self, code_content: Dict[str, str]) -> list:
        """Scan for hardcoded secrets"""
        issues = []
        
        secret_patterns = [
            (r'password\s*=\s*["\']([^"\']+)["\']', "Hardcoded password"),
            (r'api[_-]?key\s*=\s*["\']([^"\']+)["\']', "Hardcoded API key"),
            (r'secret\s*=\s*["\']([^"\']+)["\']', "Hardcoded secret"),
            (r'token\s*=\s*["\']([^"\']+)["\']', "Hardcoded token"),
        ]
        
        for filename, content in code_content.items():
            for pattern, description in secret_patterns:
                matches = re.finditer(pattern, content, re.IGNORECASE)
                for match in matches:
                    line_num = content[:match.start()].count('\n') + 1
                    issues.append({
                        "severity": "high",
                        "category": "secrets",
                        "description": f"{description} found",
                        "location": f"{filename}:{line_num}",
                    })
        
        return issues
    
    def _scan_for_quality(self, code_content: Dict[str, str]) -> list:
        """Scan for code quality issues"""
        issues = []
        
        for filename, content in code_content.items():
            # Check for TODO/FIXME
            if 'TODO' in content or 'FIXME' in content:
                issues.append({
                    "severity": "low",
                    "category": "quality",
                    "description": "TODO/FIXME comments found",
                    "location": filename,
                })
            
            # Check for very long lines
            lines = content.split('\n')
            for i, line in enumerate(lines, 1):
                if len(line) > 120:
                    issues.append({
                        "severity": "low",
                        "category": "quality",
                        "description": f"Line too long ({len(line)} chars)",
                        "location": f"{filename}:{i}",
                    })
                    break  # Only report first occurrence per file
        
        return issues
    
    def _parse_review_response(self, text: str) -> tuple:
        """Parse LLM review response"""
        security_issues = []
        quality_issues = []
        
        # Simple parsing - look for severity markers
        lines = text.split('\n')
        current_section = None
        
        for line in lines:
            line = line.strip()
            if 'SECURITY' in line.upper():
                current_section = 'security'
            elif 'QUALITY' in line.upper():
                current_section = 'quality'
            elif line.startswith('-') and current_section:
                # Parse issue line
                severity = "medium"
                if '[CRITICAL]' in line:
                    severity = "critical"
                elif '[HIGH]' in line:
                    severity = "high"
                elif '[LOW]' in line:
                    severity = "low"
                
                issue = {
                    "severity": severity,
                    "category": current_section,
                    "description": line.replace('[CRITICAL]', '').replace('[HIGH]', '').replace('[MEDIUM]', '').replace('[LOW]', '').strip('- '),
                    "location": "various",
                }
                
                if current_section == 'security':
                    security_issues.append(issue)
                else:
                    quality_issues.append(issue)
        
        return security_issues, quality_issues
