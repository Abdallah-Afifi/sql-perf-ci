# SQL Performance CI

Catch slow SQL before it merges. SQL Performance CI is a GitHub App that runs the SQL queries in a pull request against the same queries on `main`, using DuckDB, and fails the PR's check when a query gets slower than the threshold you set.

![status](https://img.shields.io/badge/status-MVP-orange)

## How it works

```
GitHub webhook ──▶ API (FastAPI) ──▶ Redis ──▶ worker (Celery) ──▶ GitHub Checks API + PR comment
```

1. A `pull_request` event reaches the API, which verifies the webhook signature and queues a job.
2. The worker clones the repository, checks out `main`, loads the tables named in `perf-ci.yaml` into an in-memory DuckDB, and times each query.
3. It does the same on the PR's head commit.
4. It compares the two, posts a report on the PR, and sets the check to failed if any query regressed past its threshold.

Example report, from [a demo pull request](https://github.com/Abdallah-Afifi/sql-perf-ci-demo/pull/6) that added a slow join:

| Benchmark | Status | Time (Base) | Time (PR) | Delta |
|---|---|---|---|---|
| count_users_benchmark | ✅ | 0.0003s | 0.0002s | -36.77% |
| orders_report_benchmark | ❌ | 0.0002s | 0.0032s | +1305.62% |

## Configuration

Add `perf-ci.yaml` to the repository being tested:

```yaml
version: 1
benchmarks:
  - name: "monthly_revenue"
    query: "queries/revenue.sql"      # path to a .sql file in the repo
    tables:
      orders: "data/orders.parquet"   # CSV or Parquet
    thresholds:
      max_time_increase: 10%          # default 10%
```

## Running it

You need a GitHub App with pull request and checks permissions, and its webhook pointed at `/webhook` on this service.

```bash
cp .env.example .env    # fill in the App ID, base64 private key and webhook secret
docker compose up --build
```

This starts the API on port 8000, a Celery worker and Redis.

## Tests

```bash
pip install -r requirements.txt pytest
pytest -q
```

## Project layout

- `src/api` — webhook endpoint and signature check
- `src/worker` — the benchmark job: clone, checkout, run, compare, report
- `src/engine` — the benchmark driver interface and the DuckDB driver
- `src/reporting` — comparison, Markdown report, GitHub Checks and comments
- `ARCHITECTURE.md` — design and decisions

## Limitations

This is an MVP.

- Each query is timed once per branch, so very fast queries are noisy. Repeated runs with a median are the next step.
- Only execution time is compared. Memory tracking is not implemented yet.
- DuckDB is the only engine. The driver interface in `src/engine/base.py` is where others would plug in.
