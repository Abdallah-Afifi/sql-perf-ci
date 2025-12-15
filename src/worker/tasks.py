from celery import Celery
from src.core.config import settings
from src.core.models import BenchmarkJob

celery_app = Celery("worker", broker=settings.REDIS_URL)

@celery_app.task
def run_benchmark_job(job_data: dict):
    # TODO: Implement full benchmark workflow
    # 1. Clone repo
    # 2. Run baseline
    # 3. Run candidate
    # 4. Compare
    # 5. Report
    print(f"Processing job: {job_data}")
    pass
