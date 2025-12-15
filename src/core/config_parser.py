import yaml
import os
from src.core.models import RepoConfig

def load_repo_config(repo_path: str) -> RepoConfig:
    config_path = os.path.join(repo_path, "perf-ci.yaml")
    if not os.path.exists(config_path):
        raise FileNotFoundError("perf-ci.yaml not found in repository root")
        
    with open(config_path, "r") as f:
        data = yaml.safe_load(f)
        
    return RepoConfig(**data)
