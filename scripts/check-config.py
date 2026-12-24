"""Validate shared version and workflow guardrails using only the standard library."""
import argparse
import re
import tomllib
from pathlib import Path

root = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser()
parser.add_argument('--release')
args = parser.parse_args()
manifest = tomllib.loads((root / 'native/Cargo.toml').read_text())
lock = tomllib.loads((root / 'native/Cargo.lock').read_text())
version = manifest['package']['version']
assert lock['package'][0]['version'] == version
android = (root / 'app/build.gradle.kts').read_text()
assert f'versionName = "{version}"' in android
assert re.search(r'versionCode = [1-9][0-9]*', android)
for pattern in ['.github/workflows/*.yml', '.github/actions/*/action.yml']:
    for path in root.glob(pattern):
        source = path.read_text()
        assert 'pull_request_target:' not in source, path
        for reference in re.findall(r'^\s*(?:-\s*)?uses:\s*(\S+)', source, re.M):
            assert reference.startswith('./') or re.fullmatch(r'[^@\s]+@[a-f0-9]{40}', reference), (path, reference)
if args.release is not None:
    assert re.fullmatch(r'[0-9]+\.[0-9]+\.[0-9]+', args.release), 'Use MAJOR.MINOR.PATCH'
    assert args.release == version, 'Release version must match Cargo and Android'
print(f'Configuration checks passed: {version}')
