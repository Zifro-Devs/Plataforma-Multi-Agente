"""Plan management utilities"""
import yaml
from pathlib import Path
from typing import Optional
from ..models import Plan
from ..config import get_settings


class PlanManager:
    """Manages plan.yaml files - loading, saving, and manipulation"""
    
    def __init__(self):
        self.settings = get_settings()
        self.plans_dir = self.settings.plans_path
        self.plans_dir.mkdir(parents=True, exist_ok=True)
    
    def get_plan_path(self, plan_id: str, variant: Optional[str] = None) -> Path:
        """Get path to plan file"""
        plan_dir = self.plans_dir / plan_id
        plan_dir.mkdir(parents=True, exist_ok=True)
        
        if variant:
            return plan_dir / f"plan_{variant}.yaml"
        return plan_dir / "plan.yaml"
    
    def load_plan(self, plan_id: str, variant: Optional[str] = None) -> Optional[Plan]:
        """Load plan from YAML file"""
        plan_path = self.get_plan_path(plan_id, variant)
        
        if not plan_path.exists():
            return None
        
        try:
            with open(plan_path, "r", encoding="utf-8") as f:
                data = yaml.safe_load(f)
            
            return Plan(**data)
        except Exception as e:
            print(f"Error loading plan {plan_id}: {e}")
            return None
    
    def save_plan(self, plan: Plan, variant: Optional[str] = None) -> bool:
        """Save plan to YAML file"""
        plan_path = self.get_plan_path(plan.plan_id, variant)
        
        try:
            # Convert plan to dict and handle enums
            plan_dict = plan.to_dict()
            
            # Convert enum values to strings
            if "status" in plan_dict and hasattr(plan_dict["status"], "value"):
                plan_dict["status"] = plan_dict["status"].value
            
            # Convert task statuses and priorities
            if "tasks" in plan_dict:
                for task in plan_dict["tasks"]:
                    if "status" in task and hasattr(task["status"], "value"):
                        task["status"] = task["status"].value
                    if "priority" in task and hasattr(task["priority"], "value"):
                        task["priority"] = task["priority"].value
            
            with open(plan_path, "w", encoding="utf-8") as f:
                yaml.dump(
                    plan_dict,
                    f,
                    default_flow_style=False,
                    allow_unicode=True,
                    sort_keys=False,
                )
            return True
        except Exception as e:
            print(f"Error saving plan {plan.plan_id}: {e}")
            return False
    
    def copy_variant_to_main(self, plan_id: str, variant: str) -> bool:
        """Copy variant plan to main plan.yaml"""
        variant_path = self.get_plan_path(plan_id, variant)
        main_path = self.get_plan_path(plan_id)
        
        if not variant_path.exists():
            return False
        
        try:
            with open(variant_path, "r", encoding="utf-8") as f:
                content = f.read()
            
            with open(main_path, "w", encoding="utf-8") as f:
                f.write(content)
            
            return True
        except Exception as e:
            print(f"Error copying variant {variant} to main: {e}")
            return False
    
    def list_plans(self) -> list[str]:
        """List all plan IDs"""
        if not self.plans_dir.exists():
            return []
        
        return [d.name for d in self.plans_dir.iterdir() if d.is_dir()]
    
    def delete_plan(self, plan_id: str) -> bool:
        """Delete a plan and all its files"""
        plan_dir = self.plans_dir / plan_id
        
        if not plan_dir.exists():
            return False
        
        try:
            import shutil
            shutil.rmtree(plan_dir)
            return True
        except Exception as e:
            print(f"Error deleting plan {plan_id}: {e}")
            return False
