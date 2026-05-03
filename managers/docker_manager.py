import docker
import subprocess
import time
import os
from jinja2 import Template
from pathlib import Path

class DockerManager:
    def __init__(self, config, workdir: str):
        self.config = config
        self.workdir = workdir
        self.client = docker.from_env()
        self.project_name = "odoo-opencode"
        
    def generate_compose_file(self) -> str:
        template_path = Path(__file__).parent.parent / "templates" / "docker-compose.yml.j2"
        template = Template(template_path.read_text())
        return template.render(
            ODOO_VERSION=self.config.odoo_version,
            POSTGRES_PASSWORD=self.config.postgres_password,
            POSTGRES_USER=self.config.postgres_user,
            POSTGRES_DB=self.config.postgres_db,
            GEMINI_API_KEY=self.config.gemini_api_key,
            GITHUB_TOKEN=self.config.github_token,
        )
    
    def start_services(self) -> None:
        compose_content = self.generate_compose_file()
        compose_file = Path(self.workdir) / "docker-compose.yml"
        compose_file.write_text(compose_content)
        
        subprocess.run(
            ["docker", "compose", "-f", str(compose_file), "up", "-d"],
            cwd=self.workdir,
            check=True
        )
        self._wait_for_odoo()
    
    def _wait_for_odoo(self, timeout: int = 120) -> None:
        start = time.time()
        while time.time() - start < timeout:
            try:
                container = self.client.containers.get(f"{self.project_name}-odoo-1")
                if container.status == "running":
                    return
            except:
                pass
            time.sleep(5)
        raise TimeoutError("Odoo failed to start")
    
    def run_opencode(self, prompt: str) -> str:
        container = self.client.containers.get(f"{self.project_name}-opencode-1")
        result = container.exec_run(
            f'opencode --prompt "{prompt}"',
            environment={
                "GEMINI_API_KEY": self.config.gemini_api_key,
                "GITHUB_TOKEN": self.config.github_token,
            },
            stream=True
        )
        
        output = []
        for chunk in result.output:
            output.append(chunk.decode())
        return "".join(output)
    
    def stop_services(self) -> None:
        compose_file = Path(self.workdir) / "docker-compose.yml"
        subprocess.run(
            ["docker", "compose", "-f", str(compose_file), "down", "-v"],
            cwd=self.workdir,
            check=True
        )
