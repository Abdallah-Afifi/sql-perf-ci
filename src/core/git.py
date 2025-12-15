import os
import shutil
from git import Repo
from typing import Optional
import logging

logger = logging.getLogger(__name__)

class GitManager:
    def __init__(self, work_dir: str):
        self.work_dir = work_dir

    def clone_repo(self, repo_url: str, token: Optional[str] = None) -> Repo:
        """
        Clones the repository to the work_dir.
        If token is provided, injects it into the URL for auth.
        """
        if os.path.exists(self.work_dir):
            shutil.rmtree(self.work_dir)
        
        os.makedirs(self.work_dir)
        
        auth_url = repo_url
        if token:
            # Inject token: https://x-access-token:TOKEN@github.com/owner/repo.git
            if repo_url.startswith("https://"):
                auth_url = repo_url.replace("https://", f"https://x-access-token:{token}@", 1)
        
        logger.info(f"Cloning {repo_url} to {self.work_dir}")
        return Repo.clone_from(auth_url, self.work_dir)

    def checkout(self, commit_sha: str):
        """
        Checks out a specific commit.
        """
        repo = Repo(self.work_dir)
        logger.info(f"Checking out {commit_sha}")
        repo.git.checkout(commit_sha)
