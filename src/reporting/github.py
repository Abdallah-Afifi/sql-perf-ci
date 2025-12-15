import time
import jwt
import httpx
from typing import Optional, Dict, Any
from src.core.config import settings
import logging

logger = logging.getLogger(__name__)

class GitHubClient:
    def __init__(self, installation_id: int):
        self.installation_id = installation_id
        self.token = None
        self.base_url = "https://api.github.com"

    def _generate_jwt(self) -> str:
        now = int(time.time())
        payload = {
            "iat": now,
            "exp": now + (10 * 60), # 10 minutes
            "iss": settings.GITHUB_APP_ID
        }
        return jwt.encode(payload, settings.github_private_key_bytes, algorithm="RS256")

    def get_access_token(self) -> str:
        if self.token:
            return self.token

        jwt_token = self._generate_jwt()
        headers = {
            "Authorization": f"Bearer {jwt_token}",
            "Accept": "application/vnd.github.v3+json"
        }
        
        with httpx.Client() as client:
            response = client.post(
                f"{self.base_url}/app/installations/{self.installation_id}/access_tokens",
                headers=headers
            )
            response.raise_for_status()
            self.token = response.json()["token"]
            return self.token

    def post_comment(self, repo_full_name: str, pr_number: int, body: str):
        token = self.get_access_token()
        headers = {
            "Authorization": f"token {token}",
            "Accept": "application/vnd.github.v3+json"
        }
        
        url = f"{self.base_url}/repos/{repo_full_name}/issues/{pr_number}/comments"
        with httpx.Client() as client:
            client.post(url, headers=headers, json={"body": body})

    def create_check_run(self, repo_full_name: str, commit_sha: str, name: str, status: str = "queued"):
        token = self.get_access_token()
        headers = {
            "Authorization": f"token {token}",
            "Accept": "application/vnd.github.v3+json"
        }
        
        url = f"{self.base_url}/repos/{repo_full_name}/check-runs"
        data = {
            "name": name,
            "head_sha": commit_sha,
            "status": status,
            "started_at": time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())
        }
        
        with httpx.Client() as client:
            response = client.post(url, headers=headers, json=data)
            response.raise_for_status()
            return response.json()

    def update_check_run(self, repo_full_name: str, check_run_id: int, conclusion: str, output: Dict[str, Any]):
        token = self.get_access_token()
        headers = {
            "Authorization": f"token {token}",
            "Accept": "application/vnd.github.v3+json"
        }
        
        url = f"{self.base_url}/repos/{repo_full_name}/check-runs/{check_run_id}"
        data = {
            "status": "completed",
            "conclusion": conclusion,
            "completed_at": time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
            "output": output
        }
        
        with httpx.Client() as client:
            client.patch(url, headers=headers, json=data)
