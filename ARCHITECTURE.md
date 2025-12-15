# System Architecture

## High-Level Overview
The system follows an event-driven, stateless worker architecture.

```ascii
GitHub Webhook -> API Gateway -> Redis Queue -> Worker Node -> GitHub API
```

## Core Components

### 1. API Service (`src/api`)
- **Tech:** FastAPI
- **Role:** Receives webhooks from GitHub, validates signatures, and enqueues `BenchmarkJob` payloads to Redis.
- **State:** Stateless.

### 2. Worker Service (`src/worker`)
- **Tech:** Celery + Python
- **Role:** Consumes jobs, orchestrates the benchmark workflow.
- **Workflow:**
  1. Clone Repo.
  2. Checkout Baseline (Main) -> Run Benchmarks -> Store Metrics.
  3. Checkout Candidate (PR) -> Run Benchmarks -> Store Metrics.
  4. Compare & Report.

### 3. Benchmark Engine (`src/engine`)
- **Tech:** DuckDB (v1)
- **Role:** Executes SQL queries in a controlled environment.
- **Isolation:** Runs in-process for MVP, but designed to be wrapped in Docker later.

### 4. Reporting (`src/reporting`)
- **Tech:** GitHub Checks API
- **Role:** Formats results into Markdown tables and updates the PR status (Pass/Fail).

## Data Flow
1. **Trigger:** `pull_request` event.
2. **Execution:** Worker runs `setup()` -> `run_query()` -> `teardown()` for both branches.
3. **Analysis:** `Delta = Metrics(PR) - Metrics(Main)`.
4. **Decision:** If `Delta > Threshold`, fail the check.

## Key Decisions
- **DuckDB:** Chosen for speed and simplicity (no external DB service required).
- **No Persistent History:** Each PR is a fresh comparison to ensure fairness against the *current* state of main.
- **Local Execution:** Data files must be present in the repo (or downloadable via script) to ensure reproducibility.
