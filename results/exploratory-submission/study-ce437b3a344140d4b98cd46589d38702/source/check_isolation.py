"""Engineering probe for the Stage 2 worker boundary; requires a running local Docker."""
import argparse
import json
import re
import shutil
import subprocess
from pathlib import Path
from uuid import uuid4

from prepare_olist import POLICY, ROOT, ROLES, digest

PROBE = """
import csv, errno, json, os, socket, sys
from pathlib import Path
spec = json.load(sys.stdin)
data = Path('/data')
assert os.geteuid() != 0
assert {p.name for p in data.iterdir()} == set(spec['headers'])
for name, expected in spec['headers'].items():
    with (data/name).open(encoding='utf-8-sig', newline='') as f:
        reader = csv.reader(f)
        assert next(reader) == expected
        assert next(reader)
try:
    (data/'write-test').touch()
except OSError as e:
    assert e.errno == errno.EROFS
else:
    raise AssertionError('data mount writable')
for forbidden in spec['forbidden']:
    assert not Path(forbidden).exists(), forbidden
# IFF_UP identifies enabled interfaces. Linux can list idle tunnel devices.
interfaces = {name:int(Path('/sys/class/net', name, 'flags').read_text(), 16)
              for _, name in socket.if_nameindex()}
enabled = sorted(name for name, flags in interfaces.items() if flags & 1)
assert enabled == ['lo'], interfaces
routes4 = Path('/proc/net/route').read_text().splitlines()[1:]
routes6 = Path('/proc/net/ipv6_route').read_text().splitlines()
assert all(line.split()[0] == 'lo' for line in routes4), routes4
assert all(line.split()[-1] == 'lo' for line in routes6), routes6
with socket.socket() as sock:
    sock.settimeout(1)
    outbound_errno = sock.connect_ex(('192.0.2.1', 443))
    assert outbound_errno == errno.ENETUNREACH, outbound_errno
assert not any(k in os.environ for k in ('OPENAI_API_KEY','GITHUB_TOKEN','GH_TOKEN'))
p = Path('/work/fresh-check')
assert not p.exists()
p.write_text('private scratch')
print(json.dumps({'readable':sorted(spec['headers']), 'nonroot':True, 'read_only_data':True,
                  'denied_paths':spec['forbidden'], 'interface_flags':interfaces, 'enabled_interfaces':enabled,
                  'ipv4_routes':routes4, 'ipv6_routes':routes6, 'outbound_errno':outbound_errno, 'fresh_scratch':True}))
"""


def worker_command(docker, image, view, code=PROBE, name=None):
    identity = ["--name", name] if name else []
    return [docker, "run", *identity, "--rm", "-i", "--network=none", "--read-only",
            "--user=65534:65534", "--cap-drop=ALL", "--security-opt=no-new-privileges",
            "--pids-limit=64", "--memory=512m", "--cpus=1",
            "--mount", f"type=bind,source={view},target=/data,readonly",
            "--tmpfs", "/work:rw,nosuid,nodev,size=32m,mode=1777", "--workdir=/work",
            image, "python", "-IB", "-c", code]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("preparation")
    parser.add_argument("--image", default="python:3.14-slim",
                        help="Previously pulled local image; probe records its immutable ID")
    args = parser.parse_args()
    if not re.fullmatch(r"prep-[a-f0-9]{32}", args.preparation):
        parser.error("Expected a preparation ID")
    docker = shutil.which("docker")
    if not docker:
        parser.exit(2, "Isolation unverified: Docker CLI unavailable.\n")
    image = subprocess.check_output([docker, "image", "inspect", "-f", "{{.Id}}", args.image],
                                    text=True).strip()
    if not re.fullmatch(r"sha256:[a-f0-9]{64}", image):
        raise ValueError("Unexpected image ID")
    run = args.preparation
    report = ROOT / "results/development" / run
    manifest = json.loads((report / "profile.json").read_text())
    if digest(POLICY) != manifest["policy_sha256"]:
        raise ValueError("View policy changed since preparation")
    policy = json.loads(POLICY.read_text())
    views = ROOT / "data/derived/restricted" / run
    evidence = report / f"isolation-{uuid4().hex}.jsonl"
    with evidence.open("x") as log:
        for role in (*ROLES, "full"):
            view = views / role
            headers = {s["file"]:s["columns"] if role == "full" else s["roles"][role]
                       for s in policy.values() if role == "full" or role in s["roles"]}
            if view.resolve() != view or {p.name for p in view.iterdir()} != set(headers):
                raise ValueError(f"Unexpected role directory: {role}")
            for name in headers:
                file = view / name
                if file.is_symlink() or digest(file) != manifest["view_sha256"][f"{role}/{name}"]:
                    raise ValueError(f"View changed: {file}")
            denied = [str(ROOT / "data/raw/olist.zip"), str(report / "profile.json"),
                      str(ROOT / ".git"), "/var/run/docker.sock"]
            denied.extend(str(views / peer) for peer in (*ROLES, "full") if peer != role)
            result = subprocess.run(worker_command(docker, image, view), text=True, timeout=90,
                                    input=json.dumps({"headers":headers, "forbidden":denied}),
                                    capture_output=True)
            log.write(json.dumps({"role":role, "image":image, "exit":result.returncode,
                                  "stdout":result.stdout, "stderr":result.stderr}) + "\n")
            log.flush()
            result.check_returncode()
    print(evidence)


if __name__ == "__main__":
    main()
