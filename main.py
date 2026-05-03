#!/usr/bin/env python3
import argparse
import os
import sys
import tempfile
from pathlib import Path
from dotenv import load_dotenv

from config import Config
from managers.docker_manager import DockerManager
from managers.github_manager import GitHubManager

def main():
    load_dotenv()
    
    parser = argparse.ArgumentParser(description='Run OpenCode with Odoo + PostgreSQL')
    parser.add_argument('--odoo-version', default='19.0', help='Odoo version')
    parser.add_argument('--prompt', required=True, help='Prompt for OpenCode')
    parser.add_argument('--repo', required=True, help='GitHub repo URL')
    parser.add_argument('--branch', default='opencode-changes', help='Branch name for PR')
    parser.add_argument('--base-branch', default='main', help='Base branch to branch off from and merge back into')
    parser.add_argument('--pr-title', help='PR title')
    
    args = parser.parse_args()
    
    config = Config(
        odoo_version=args.odoo_version,
        github_token=os.getenv('GITHUB_TOKEN', ''),
        gemini_api_key=os.getenv('GEMINI_API_KEY', ''),
        github_repo_url=args.repo,
        prompt=args.prompt,
    )
    config.validate()
    
    with tempfile.TemporaryDirectory() as workdir:
        print(f"Working directory: {workdir}")
        
        docker_mgr = DockerManager(config, workdir)
        github_mgr = GitHubManager(config.github_token, config.github_repo_url)
        
        try:
            print("Starting Odoo + PostgreSQL...")
            docker_mgr.start_services()
            
            print("Cloning repository...")
            repo_dir = github_mgr.clone_and_prepare(workdir, args.branch, args.base_branch)
            
            print("Running OpenCode with prompt...")
            output = docker_mgr.run_opencode(config.prompt)
            print(f"OpenCode output: {output}")
            
            print("Committing and pushing changes...")
            github_mgr.commit_and_push(repo_dir, f"OpenCode: {args.prompt[:50]}")
            
            print("Creating pull request...")
            pr_url = github_mgr.create_pr(
                args.branch,
                args.base_branch,
                args.pr_title or f"OpenCode: {args.prompt[:50]}",
                f"Automated changes by OpenCode\n\nPrompt: {config.prompt}"
            )
            print(f"PR created: {pr_url}")
            
        finally:
            print("Stopping services...")
            docker_mgr.stop_services()

if __name__ == '__main__':
    main()
