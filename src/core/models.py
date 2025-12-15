from pydantic import BaseModel
from typing import Dict, Optional, List

class BenchmarkJob(BaseModel):
    repo_full_name: str
    pr_number: int
    commit_sha: str
    base_sha: str
    installation_id: int

class BenchmarkConfig(BaseModel):
    name: str
    query: str
    tables: Dict[str, str]
    thresholds: Optional[Dict[str, str]] = None

class RepoConfig(BaseModel):
    version: int
    benchmarks: List[BenchmarkConfig]
    defaults: Optional[Dict[str, str]] = None

class ExecutionMetrics(BaseModel):
    duration_seconds: float
    peak_memory_mb: float
    success: bool
    error_message: Optional[str] = None
