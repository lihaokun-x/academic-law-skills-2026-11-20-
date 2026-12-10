import asyncio
from contextlib import contextmanager
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


SKILLS = Path(__file__).resolve().parents[1] / "skills"


@contextmanager
def installed_skill_project():
    if not SKILLS.is_dir():
        raise SystemExit("skills/ directory not found")
    with tempfile.TemporaryDirectory(prefix="codex-skill-check-") as tmp:
        project = Path(tmp).resolve()
        installed = project / ".agents" / "skills"
        shutil.copytree(SKILLS, installed)
        subprocess.run(["git", "init", "--quiet", "--template=", str(project)], check=True)
        files = sorted(installed.glob("*/SKILL.md"))
        if not files:
            raise SystemExit("No skill files installed")
        yield project, files


async def send(process, message):
    process.stdin.write((json.dumps(message) + "\n").encode("utf-8"))
    await process.stdin.drain()


async def request(process, request_id, method, params):
    await send(process, {"id": request_id, "method": method, "params": params})
    while line := await process.stdout.readline():
        message = json.loads(line)
        if message.get("id") == request_id:
            if "error" in message:
                raise RuntimeError(f"{method}: {message['error']}")
            return message["result"]
    raise RuntimeError(f"Codex App Server exited before answering {method}")


async def discover(codex, project):
    process = await asyncio.create_subprocess_exec(
        codex, "app-server", "--listen", "stdio://",
        cwd=project,
        stdin=asyncio.subprocess.PIPE,
        stdout=asyncio.subprocess.PIPE,
    )
    try:
        async with asyncio.timeout(30):
            await request(process, 1, "initialize", {
                "clientInfo": {"name": "academic-law-skills-check", "version": "1"},
            })
            await send(process, {"method": "initialized"})
            response = await request(process, 2, "skills/list", {
                "cwds": [str(project)],
                "forceReload": True,
            })
    finally:
        if process.returncode is None:
            process.kill()
        await process.wait()
    return response["data"]


def main():
    codex = shutil.which(sys.argv[1] if len(sys.argv) > 1 else "codex")
    if not codex:
        raise SystemExit("Codex CLI executable not found")
    with installed_skill_project() as (project, files):
        installed = project / ".agents" / "skills"
        entries = asyncio.run(discover(codex, project))
        try:
            entry = next(item for item in entries if Path(item["cwd"]) == project)
        except StopIteration:
            raise SystemExit("Codex did not return results for the test project") from None

        for error in entry["errors"]:
            if Path(error["path"]).is_relative_to(installed):
                raise SystemExit(f"{error['path']}: {error['message']}")

        available = {
            (skill["name"], Path(skill["path"]))
            for skill in entry["skills"]
            if skill["scope"] == "repo" and skill["enabled"]
        }
        missing = [file.parent.name for file in files if (file.parent.name, file) not in available]
        if missing:
            raise SystemExit("Missing enabled repository skills: " + ", ".join(missing))
        for file in files:
            print(f"Codex discovered {file.parent.name} from {file.relative_to(project)}")


if __name__ == "__main__":
    main()
