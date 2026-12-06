"""Offline worker boundary and live probe, shared by tests and the experiment."""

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
