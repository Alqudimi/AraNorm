"""Example 19: The built-in HTTP server.

Demonstrates running the stdlib-only HTTP service in a background thread
and calling its endpoints with urllib (no third-party dependencies). For
production use: python -m aranorm.cli serve --host 127.0.0.1 --port 8765
"""

import json
import threading
import urllib.error
import urllib.request

from aranorm import PipelineConfig
from aranorm.core.runtime import PipelineRuntime
from aranorm.server import create_server


def post_json(base_url: str, path: str, payload: dict) -> dict:
    """POST a JSON payload and return the decoded response."""
    request = urllib.request.Request(
        base_url + path,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=10) as response:
        return json.loads(response.read())


def get_json(base_url: str, path: str) -> dict:
    """GET a JSON endpoint and return the decoded response."""
    with urllib.request.urlopen(base_url + path, timeout=10) as response:
        return json.loads(response.read())


# ── 1. Start the server on an ephemeral port, in a daemon thread ──────────────
runtime = PipelineRuntime(PipelineConfig(preset="standard"))
try:
    server = create_server(runtime, "127.0.0.1", port=0)  # port 0 = ephemeral
    port = server.server_address[1]
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
except OSError as error:
    print(f"Could not start the AraNorm server — skipping this example: {error}")
    raise SystemExit(0) from error

base_url = f"http://127.0.0.1:{port}"
print(f"Server listening on {base_url} (daemon thread)")

try:
    # ── 2. Health and readiness probes ────────────────────────────────────────
    print(f"GET /health/live : {get_json(base_url, '/health/live')}")
    ready = get_json(base_url, "/health/ready")
    print(f"GET /health/ready: status={ready['status']} " f"ready={ready['ready']} generation={ready['generation']}")
    description = get_json(base_url, "/v1/describe")
    print(f"GET /v1/describe : {sorted(description)[:4]}...")
    print()

    # ── 3. Normalize one text ─────────────────────────────────────────────────
    result = post_json(base_url, "/v1/normalize", {"text": "أهـلاً وَسَهـلاً https://example.com"})["result"]
    print(
        f"POST /v1/normalize: {result['normalized_text']!r} "
        f"(dialect {result['dialect']}, {result['dialect_confidence']:.0%})"
    )
    print()

    # ── 4. Batch normalization ────────────────────────────────────────────────
    batch = post_json(
        base_url,
        "/v1/batch",
        {"texts": ["شلونكم يا أهل الخليج؟", "إزيك عامل إيه؟"], "workers": 1},
    )
    print(f"POST /v1/batch: {batch['count']} results")
    for item in batch["results"]:
        print(f"  {item['dialect']:4} {item['normalized_text']}")
    print()

    # ── 5. Error handling: the API rejects bad payloads with clean codes ──────
    for payload in ({}, {"text": 123}):
        try:
            post_json(base_url, "/v1/normalize", payload)
        except urllib.error.HTTPError as error:
            body = json.loads(error.read())
            print(f"HTTP {error.code}: {body['error']['code']} — " f"{body['error']['message']}")
finally:
    # ── 6. Shut the server down cleanly ───────────────────────────────────────
    server.shutdown()
    server.server_close()
    thread.join(timeout=5)
    print("\nServer stopped cleanly.")
