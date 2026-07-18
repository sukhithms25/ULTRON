import os
import yaml
from typing import Dict, Any, Optional
from app.core.configuration import SpecterConfig

class ConfigurationProvider:
    """Loads, validates, and merges configuration inputs from multiple sources (defaults, files, envs)."""

    def __init__(self, config_path: Optional[str] = None):
        self.config_path = config_path

    def load_config(self) -> SpecterConfig:
        """Runs the precedence load sequence: Defaults ➔ File ➔ Envs."""
        merged: Dict[str, Any] = {}
        
        # 1. Defaults loaded automatically by SpecterConfig Pydantic model
        
        # 2. File precedence
        if self.config_path:
            if not os.path.exists(self.config_path):
                raise FileNotFoundError(f"Configuration file not found at '{self.config_path}'")
            with open(self.config_path, "r") as f:
                file_data = yaml.safe_load(f)
                if file_data is not None and not isinstance(file_data, dict):
                    raise ValueError("Configuration file content must be a dictionary.")
                if isinstance(file_data, dict):
                    merged.update(file_data)
                
        # 3. Environment precedence
        env = os.getenv("SPECTER_ENVIRONMENT")
        if env:
            merged["environment"] = env
            
        workspace = os.getenv("SPECTER_WORKSPACE_ROOT")
        if workspace:
            if "executive" not in merged:
                merged["executive"] = {}
            merged["executive"]["workspace_root"] = workspace
            
        return SpecterConfig.model_validate(merged)
