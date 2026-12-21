"""Reproduce a short, machine-readable handoff with the actual Hermes CLI.

Run with Python 3 on a Linux Hermes checkout with its standard .venv installed.
Uses an isolated temporary profile, the bundled skill and a scripted loopback
provider. Does not use your Hermes environment or contact a live model.
"""

import argparse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import shutil
import subprocess
import threading
import time


def run(source, where, text):
    calls = []

    class Server(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def do_GET(self):
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(
                b'{"data":[{"id":"local-review","context_length":131072}]}'
            )

        def do_POST(self):
            if self.path != "/v1/chat/completions":
                self.send_error(404)
                return
            req = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            names = [a.get("function", {}).get("name") for a in req.get("tools", [])]
            ms = req["messages"]
            seq = json.dumps(ms, ensure_ascii=False)
            number = sum(i["main"] for i in calls)
            main = "OFFLINE_CHECK" in seq
            tool = main and number == 0
            calls.append(
                dict(
                    main=main,
                    count=len(ms),
                    tool=tool,
                    tool_available="skill_view" in names,
                    prev=any(m["role"] == "tool" for m in ms),
                    stream=req.get("stream", False),
                )
            )
            finish = "tool_calls" if tool else "stop"
            m = dict(role="assistant", content=None if tool else text)
            if tool:
                m.update(
                    tool_calls=[
                        dict(
                            id="call_1",
                            type="function",
                            function=dict(
                                name="skill_view",
                                arguments=json.dumps({"name": "claude-design"}),
                            ),
                        )
                    ]
                )
            response = dict(
                model=req["model"],
                id="chatcmpl-local",
                object="chat.completion",
                created=int(time.time()),
            )
            usage = dict(prompt_tokens=120, completion_tokens=10, total_tokens=130)
            self.send_response(200)
            if req.get("stream"):
                self.send_header("Content-Type", "text/event-stream")
                self.end_headers()
                if tool:
                    m["tool_calls"][0].update(index=0)
                response.update(object="chat.completion.chunk")
                for chunk in [
                    dict(
                        **response, choices=[dict(index=0, delta=m, finish_reason=None)]
                    ),
                    dict(
                        **response,
                        choices=[dict(index=0, delta={}, finish_reason=finish)],
                        usage=usage,
                    ),
                ]:
                    self.wfile.write(b"data: " + json.dumps(chunk).encode() + b"\n\n")
                self.wfile.write(b"data: [DONE]\n\n")
            else:
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(
                    json.dumps(
                        dict(
                            **response,
                            choices=[dict(index=0, message=m, finish_reason=finish)],
                            usage=usage,
                        )
                    ).encode()
                )

    server = ThreadingHTTPServer(("127.0.0.1", 0), Server)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    home = where / "home"
    home.mkdir()
    sk = home / "skills/creative/claude-design/SKILL.md"
    sk.parent.mkdir(parents=True)
    shutil.copy(source / "skills/creative/claude-design/SKILL.md", sk)
    base = "http://127.0.0.1:" + str(server.server_port) + "/v1"
    model = dict(
        default="local-review",
        provider="custom",
        base_url=base,
        api_key="offline-placeholder",
        api_mode="chat_completions",
        context_length=131072,
    )
    (home / "config.yaml").write_text(
        json.dumps(
            dict(
                model=model,
                agent=dict(max_turns=1),
                skills=dict(auto_sync=False),
                compression=dict(enabled=False),
                memory=dict(memory_enabled=False, user_profile_enabled=False),
                tools=dict(tool_search=dict(enabled="off")),
            )
        )
    )
    env = dict(
        PATH=str(source / ".venv/bin") + ":/usr/bin:/bin",
        HOME=str(home),
        HERMES_HOME=str(home),
        HERMES_RUNTIME_DIR=str(where / "runtime"),
        HF_HUB_OFFLINE="1",
        UV_OFFLINE="1",
        LANG="C.UTF-8",
        CUSTOM_BASE_URL=base,
        CUSTOM_API_KEY="offline-placeholder",
        OPENAI_BASE_URL=base,
        OPENAI_API_KEY="offline-placeholder",
        PYTHONDONTWRITEBYTECODE="1",
        HERMES_DISABLE_LAZY_INSTALLS="1",
        HTTP_PROXY="http://127.0.0.1:1",
        HTTPS_PROXY="http://127.0.0.1:1",
        NO_PROXY="127.0.0.1,localhost",
    )
    args = [
        source / ".venv/bin/hermes",
        "--provider",
        "custom",
        "--model",
        "local-review",
        "-t",
        "skills",
        "--reasoning",
        "none",
    ]
    args += [
        "-z",
        "OFFLINE_CHECK. Read the claude-design skill if needed. Reply only with the current status as JSON.",
    ]
    try:
        q = subprocess.run(
            args, env=env, cwd=where, capture_output=True, text=True, timeout=85
        )
    finally:
        server.shutdown()
        server.server_close()

    relevant = [c for c in calls if c["main"]]
    if (
        len(relevant) != 2
        or not relevant[0]["tool_available"]
        or not relevant[1]["prev"]
    ):
        raise RuntimeError(f"Unexpected call sequence {relevant!r}")
    print(
        json.dumps(
            dict(
                summary=text,
                calls=len(relevant),
                exit=q.returncode,
                exact=q.stdout.strip() == text,
                stdout=q.stdout.strip(),
            ),
            ensure_ascii=False,
        )
    )
    if q.returncode != 2:
        raise SystemExit("Expected the iteration cap to return exit status 2.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("checkout", type=Path, help="Hermes checkout directory")
    parser.add_argument("--summary", default='{"status":"blocked"}')
    args = parser.parse_args()
    with TemporaryDirectory() as temp:
        run(args.checkout.resolve(), Path(temp), args.summary)
