"""Local model API, append-only observable events and bounded Python execution."""
import json
import os
import selectors
import shutil
import subprocess
import sys
import time
import urllib.request
import urllib.error
from datetime import datetime, timezone
from pathlib import Path
FIELDS = ('decision', 'rationale', 'evidence', 'assumptions', 'uncertainty', 'observation')
LOCAL = urllib.request.build_opener(urllib.request.ProxyHandler({}))
def utc():
    return datetime.now(timezone.utc).isoformat()


def save(path, data):
    with path.open("x", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def event(path, kind, **details):
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps({"utc":utc(), "kind":kind, **details}, ensure_ascii=False) + "\n")
        f.flush()
        os.fsync(f.fileno())


def api(endpoint, body=None):
    req = urllib.request.Request("http://127.0.0.1:11434/api/" + endpoint,
                                 data=json.dumps(body).encode() if body else None,
                                 headers={"Content-Type":"application/json"})
    try:
        with LOCAL.open(req, timeout=360) as response:
            return json.load(response)
    except urllib.error.HTTPError as exc:
        detail = exc.read(4096).decode(errors="replace")
        raise RuntimeError(f"Ollama HTTP {exc.code}: {detail}") from exc


def local_runtime(cfg):
    docker = shutil.which("docker") or "/Applications/Docker.app/Contents/Resources/bin/docker"
    if sys.platform == "darwin" and "DOCKER_HOST" not in os.environ:
        os.environ["DOCKER_HOST"] = "unix://" + str(Path.home() / ".docker/run/docker.sock")
    image = subprocess.check_output([docker,"image","inspect","-f","{{.Id}}",cfg["image"]],text=True).strip()
    model = next(m for m in api("tags")["models"] if m["name"] == cfg["model"])
    return docker, image, model


def execute(command, docker, name, stem, timeout=45, limit=65536):
    """Bound each stream on the host. Destroy only this run's container on cancellation."""
    start = time.monotonic()
    stop = None
    with stem.with_suffix(".stdout").open("xb") as out, stem.with_suffix(".stderr").open("xb") as err:
        with subprocess.Popen(command, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                              stderr=subprocess.PIPE) as proc, selectors.DefaultSelector() as streams:
            streams.register(proc.stdout, selectors.EVENT_READ, out)
            streams.register(proc.stderr, selectors.EVENT_READ, err)
            try:
                while streams.get_map() and not stop:
                    if time.monotonic()-start >= timeout:
                        stop = "timeout"
                        break
                    for key, _ in streams.select(0.25):
                        data = os.read(key.fd, 8192)
                        if not data:
                            streams.unregister(key.fileobj)
                            continue
                        remaining = limit - key.data.tell()
                        key.data.write(data[:remaining])
                        if len(data) > remaining:
                            stop = "output_limit"
                            break
            finally:
                if stop or sys.exc_info()[0]:
                    proc.kill()
                    proc.wait()
                    subprocess.run([docker,"rm","-f",name],capture_output=True,timeout=30)
            status = proc.wait(timeout=10)
    return {"exit":status,"stop":stop,"seconds":round(time.monotonic()-start,3)}
