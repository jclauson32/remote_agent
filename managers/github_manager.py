from github import Github
from pathlib import Path
import os
import subprocess

class GitHubManager:
    def __init__(self, token: str, repo_url: str):
        self.github = Github(token)
        self.repo_url = repo_url
        self.token = token
        
    def parse_repo(self) -> tuple:
        parts = self.repo_url.rstrip('/').split('/')
        owner, repo = parts[-2], parts[-1].replace('.git', '')
        return owner, repo
    
    def create_pr(self, branch_name: str, base_branch: str, title: str, body: str = "") -> str:
        owner, repo_name = self.parse_repo()
        repo = self.github.get_repo(f"{owner}/{repo_name}")
        
        pr = repo.create_pull(
            title=title,
            body=body,
            head=branch_name,
            base=base_branch
        )
        return pr.html_url
    
    def clone_and_prepare(self, workdir: str, branch_name: str, base_branch: str) -> str:
        repo_dir = Path(workdir) / "repo"
        owner, repo_name = self.parse_repo()
        
        subprocess.run(
            ["git", "clone", self.repo_url, str(repo_dir)],
            check=True
        )
        
        subprocess.run(
            ["git", "checkout", "-b", branch_name, base_branch],
            cwd=str(repo_dir),
            check=True
        )
        
        return str(repo_dir)
    
    def commit_and_push(self, repo_dir: str, commit_message: str) -> None:
        subprocess.run(["git", "add", "."], cwd=repo_dir, check=True)
        subprocess.run(["git", "commit", "-m", commit_message], cwd=repo_dir, check=True)
        subprocess.run(["git", "push", "origin", "HEAD"], cwd=repo_dir, check=True)
