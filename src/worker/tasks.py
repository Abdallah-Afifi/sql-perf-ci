import os
import shutil
import tempfile
import logging
from celery import Celery
from src.core.config import settings
from src.core.models import BenchmarkJob, ExecutionMetrics
from src.core.git import GitManager
from src.core.config_parser import load_repo_config
from src.engine.duckdb import DuckDBDriver
from src.reporting.github import GitHubClient
from src.reporting.analyzer import compare_results

# Configure Logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

celery_app = Celery("worker", broker=settings.REDIS_URL)

def run_benchmarks_for_commit(work_dir: str, commit_sha: str, git_manager: GitManager) -> dict:
    """
    Checks out commit, loads config, runs benchmarks.
    Returns: Dict[benchmark_name, ExecutionMetrics]
    """
    git_manager.checkout(commit_sha)
    
    try:
        config = load_repo_config(work_dir)
    except FileNotFoundError:
        logger.warning(f"No perf-ci.yaml found in {commit_sha}")
        return {}, None

    results = {}
    driver = DuckDBDriver()
    
    try:
        # 1. Setup Tables
        # Resolve absolute paths for data files
        resolved_tables = {}
        # We need to collect all tables from all benchmarks to setup once? 
        # Or setup per benchmark? DuckDB is fast, but loading data is slow.
        # Let's assume we load all unique tables defined in config.
        
        all_tables = {}
        for bench in config.benchmarks:
            for name, path in bench.tables.items():
                all_tables[name] = os.path.join(work_dir, path)
        
        driver.setup(all_tables)
        
        # 2. Run Queries
        for bench in config.benchmarks:
            logger.info(f"Running benchmark: {bench.name}")
            metrics = driver.run_query(bench.query) # Query is a file path?
            
            # If query is a file path, read it
            query_path = os.path.join(work_dir, bench.query)
            if os.path.exists(query_path):
                with open(query_path, 'r') as f:
                    sql = f.read()
                metrics = driver.run_query(sql)
            else:
                # Assume it's raw SQL if file doesn't exist? Or fail?
                # MVP: Assume it's a file path as per spec.
                metrics = ExecutionMetrics(
                    duration_seconds=0, peak_memory_mb=0, success=False, 
                    error_message=f"Query file not found: {bench.query}"
                )
            
            results[bench.name] = metrics
            
    except Exception as e:
        logger.error(f"Benchmark run failed: {e}")
        # Return what we have or re-raise?
        raise e
    finally:
        driver.teardown()
        
    return results, config

@celery_app.task
def run_benchmark_job(job_data: dict):
    job = BenchmarkJob(**job_data)
    logger.info(f"Starting job for PR #{job.pr_number} @ {job.commit_sha}")
    
    gh_client = GitHubClient(job.installation_id)
    
    # 1. Create Check Run
    try:
        check_run = gh_client.create_check_run(
            job.repo_full_name, 
            job.commit_sha, 
            "SQL Performance CI", 
            "in_progress"
        )
        check_run_id = check_run["id"]
    except Exception as e:
        logger.error(f"Failed to create check run: {e}")
        return

    work_dir = tempfile.mkdtemp()
    git_manager = GitManager(work_dir)
    
    try:
        # 2. Get Token & Clone
        token = gh_client.get_access_token()
        repo_url = f"https://github.com/{job.repo_full_name}.git"
        git_manager.clone_repo(repo_url, token)
        
        # 3. Run Baseline (Main)
        logger.info("Running Baseline...")
        base_results, base_config = run_benchmarks_for_commit(work_dir, job.base_sha, git_manager)
        
        if not base_config:
            # No config in main, maybe new integration?
            # Try PR branch to see if config exists there
            pass

        # 4. Run Candidate (PR)
        logger.info("Running Candidate...")
        cand_results, cand_config = run_benchmarks_for_commit(work_dir, job.commit_sha, git_manager)
        
        if not cand_config:
            gh_client.update_check_run(
                job.repo_full_name, check_run_id, "neutral",
                {"title": "No Config", "summary": "perf-ci.yaml not found."}
            )
            return

        # 5. Compare
        conclusion, report = compare_results(base_results, cand_results, cand_config.benchmarks)
        
        # 6. Report
        gh_client.update_check_run(
            job.repo_full_name, check_run_id, conclusion,
            {"title": "Performance Report", "summary": report}
        )
        
        # Post comment if failed
        if conclusion == "failure":
            gh_client.post_comment(job.repo_full_name, job.pr_number, report)
            
    except Exception as e:
        logger.exception("Job failed")
        gh_client.update_check_run(
            job.repo_full_name, check_run_id, "failure",
            {"title": "Internal Error", "summary": str(e)}
        )
    finally:
        shutil.rmtree(work_dir)

