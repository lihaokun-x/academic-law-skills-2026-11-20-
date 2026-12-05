from http.server import BaseHTTPRequestHandler, HTTPServer
import json
from queue import Queue
import shutil
import subprocess
import sys
from threading import Thread

from check_codex_discovery import installed_skill_project


SKILL_BLOCK_START = "<skill>\n<name>"


class ResponsesFixture(BaseHTTPRequestHandler):
    def do_POST(self):
        if self.path != "/v1/responses":
            self.send_error(404)
            return
        body = self.rfile.read(int(self.headers["Content-Length"]))
        self.server.requests.put(json.loads(body))

        events = [
            {"type": "response.created", "response": {"id": "resp_fixture"}},
            {
                "type": "response.output_item.done",
                "item": {
                    "id": "msg_fixture",
                    "type": "message",
                    "role": "assistant",
                    "content": [{"type": "output_text", "text": "Fixture received."}],
                },
            },
            {"type": "response.completed", "response": {"id": "resp_fixture"}},
        ]
        data = "".join(
            f"event: {event['type']}\ndata: {json.dumps(event)}\n\n" for event in events
        ).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *_):
        pass


def request_texts(codex, project, fixture, prompt):
    url = f"http://127.0.0.1:{fixture.server_port}/v1"
    result = subprocess.run(
        [
            codex, "exec", "--ephemeral", "--json", "--sandbox", "read-only",
            "-c", 'model_provider="skill-check"',
            "-c", 'cli_auth_credentials_store="ephemeral"',
            "-c", 'web_search="disabled"',
            "-c", 'model_providers.skill-check.name="Local test fixture"',
            "-c", f'model_providers.skill-check.base_url="{url}"',
            "-c", "model_providers.skill-check.request_max_retries=0",
            "-c", "model_providers.skill-check.stream_max_retries=0",
            prompt,
        ],
        cwd=project, text=True, capture_output=True, timeout=45,
    )
    if result.returncode:
        raise SystemExit(f"Codex CLI fixture turn failed:\n{result.stderr}\n{result.stdout}")
    if fixture.requests.qsize() != 1:
        raise SystemExit("Expected exactly one model request for the fixture turn")
    request = fixture.requests.get_nowait()
    return [
        part["text"]
        for item in request["input"]
        if item.get("role") == "user"
        for part in item["content"]
        if part.get("type") == "input_text"
    ]


def selected_skill_matches(texts, file):
    blocks = [text for text in texts if SKILL_BLOCK_START in text]
    if len(blocks) != 1 or blocks[0].count(SKILL_BLOCK_START) != 1:
        return False
    name = file.parent.name
    body = file.read_text(encoding="utf-8").split("\n---\n", 1)[1].strip()
    return all(
        marker in blocks[0]
        for marker in (f"<name>{name}</name>", f"<path>{file}</path>", body)
    )


def main():
    codex = shutil.which(sys.argv[1] if len(sys.argv) > 1 else "codex")
    if not codex:
        raise SystemExit("Codex CLI executable not found")
    with installed_skill_project() as (project, files):
        with HTTPServer(("127.0.0.1", 0), ResponsesFixture) as fixture:
            fixture.requests = Queue()
            worker = Thread(target=fixture.serve_forever, daemon=True)
            worker.start()
            try:
                prompt = "This is a synthetic test of the model request."
                control = request_texts(codex, project, fixture, prompt)
                if any(SKILL_BLOCK_START in text for text in control):
                    raise SystemExit("The control request unexpectedly included a skill body")
                for file in files:
                    name = file.parent.name
                    texts = request_texts(codex, project, fixture, f"${name} {prompt}")
                    if not selected_skill_matches(texts, file):
                        raise SystemExit(f"Missing or incorrect selected skill body: {name}")
                    print(f"Codex included the selected skill body: {name}")
                print("The control request included no selected skill body.")
            finally:
                fixture.shutdown()
                worker.join()


if __name__ == "__main__":
    main()
