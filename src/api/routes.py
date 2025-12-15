from fastapi import APIRouter, Request, HTTPException, Header
from src.core.config import settings
from src.core.models import BenchmarkJob
from src.worker.tasks import run_benchmark_job
import hmac
import hashlib
import json

router = APIRouter()

async def verify_github_signature(request: Request, x_hub_signature_256: str = Header(None)):
    if not settings.GITHUB_WEBHOOK_SECRET:
        return # Skip validation if secret not set (dev mode)
        
    if not x_hub_signature_256:
        raise HTTPException(status_code=401, detail="Missing signature")
    
    body = await request.body()
    signature = hmac.new(
        settings.GITHUB_WEBHOOK_SECRET.encode(),
        body,
        hashlib.sha256
    ).hexdigest()
    
    if not hmac.compare_digest(f"sha256={signature}", x_hub_signature_256):
        raise HTTPException(status_code=401, detail="Invalid signature")

@router.post("/webhook")
async def github_webhook(request: Request, x_hub_signature_256: str = Header(None)):
    await verify_github_signature(request, x_hub_signature_256)
    
    payload = await request.json()
    event_type = request.headers.get("X-GitHub-Event")
    
    if event_type == "pull_request":
        action = payload.get("action")
        if action in ["opened", "synchronize", "reopened"]:
            pr = payload["pull_request"]
            job = BenchmarkJob(
                repo_full_name=payload["repository"]["full_name"],
                pr_number=pr["number"],
                commit_sha=pr["head"]["sha"],
                base_sha=pr["base"]["sha"],
                installation_id=payload.get("installation", {}).get("id", 0)
            )
            
            # Enqueue job
            run_benchmark_job.delay(job.model_dump())
            return {"status": "queued", "job_id": job.commit_sha}
            
    return {"status": "ignored"}
