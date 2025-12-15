# SQL Performance CI

**CI for Data Performance.**
Automatically detect performance regressions in your SQL queries and data pipelines at pull request time.

## What is this?
SQL Performance CI is a GitHub-integrated tool that runs your SQL changes against a local DuckDB instance, compares execution time and resource usage against the main branch, and blocks the PR if regressions exceed your defined thresholds.

## Features (MVP)
- **DuckDB Backend:** Fast, in-process analytical SQL execution.
- **Automated Benchmarking:** Runs queries on both the PR branch and the main branch.
- **Regression Detection:** Fails CI if execution time increases by >10% (configurable).
- **GitHub Integration:** Posts detailed performance reports directly to your PR.

## How it works
1. You add a `perf-ci.yaml` configuration file to your repo.
2. You install the GitHub App.
3. On every PR, the system:
   - Clones your repo.
   - Runs benchmarks on the `main` branch (Baseline).
   - Runs benchmarks on the `PR` branch (Candidate).
   - Compares the results.
   - Reports back to GitHub.

## Configuration (`perf-ci.yaml`)
```yaml
version: 1
benchmarks:
  - name: "monthly_revenue"
    query: "queries/revenue.sql"
    tables:
      orders: "data/orders.parquet"
    thresholds:
      max_time_increase: 10%
```

## Development
### Prerequisites
- Python 3.10+
- Docker (optional, for full worker isolation)
- Redis (for the job queue)

### Setup
```bash
pip install -r requirements.txt
uvicorn src.api.main:app --reload
```
