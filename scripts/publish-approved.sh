#!/usr/bin/env bash
set -euo pipefail
# Re-fetch proof inside the publisher: a caller-supplied JSON flag cannot grant access.
python3 -m scripts.release.cli preflight --version "$VERSION" \
  --candidate-run "$CANDIDATE_RUN" --evidence-run "$EVIDENCE_RUN" \
  --require-approval --output "$RUNNER_TEMP/final-release-gate"
package="$RUNNER_TEMP/final-release-gate/package"
python3 - "$package" <<'PY'
import json, os, sys
from pathlib import Path
from scripts.release.artifacts import digest
from scripts.release.core import require
package = Path(sys.argv[1]); gate = json.loads((package / 'gate.json').read_text())
require(gate['release_authorized'] is True and gate['commit'] == os.environ['GITHUB_SHA']
        and gate['version'] == os.environ['VERSION'], 'Publication gate mismatch')
require(digest(package / f"unkernel-native-{gate['version']}-arm64-v8a.apk") == gate['apk_sha256'], 'APK changed after approval')
PY
gh api "repos/$GITHUB_REPOSITORY/branches/main" | python3 scripts/check_release_source.py
git archive --format=tar HEAD | gzip -n > "$package/source.tar.gz"
python3 - "$package" <<'PY'
from pathlib import Path
import sys
from scripts.release.artifacts import digest
package = Path(sys.argv[1])
files = sorted(p for p in package.iterdir() if p.is_file() and p.name != 'SHA256SUMS')
(package / 'SHA256SUMS').write_text(''.join(digest(p) + '  ' + p.name + '\n' for p in files))
PY
channel="$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["channel"])' "$package/gate.json")"
flags=()
if test "$channel" = prerelease; then flags+=(--prerelease); else test "$channel" = stable; fi
gh release create "v$VERSION" "$package"/* --repo "$GITHUB_REPOSITORY" \
  --target "$GITHUB_SHA" --title "Unkernel Native Android v$VERSION" \
  --generate-notes "${flags[@]}"
mkdir "$RUNNER_TEMP/published-check"
gh release download "v$VERSION" --repo "$GITHUB_REPOSITORY" \
  --pattern "unkernel-native-$VERSION-arm64-v8a.apk" --dir "$RUNNER_TEMP/published-check"
cmp "$package/unkernel-native-$VERSION-arm64-v8a.apk" \
  "$RUNNER_TEMP/published-check/unkernel-native-$VERSION-arm64-v8a.apk"
gh api "repos/$GITHUB_REPOSITORY/git/ref/tags/v$VERSION" > "$RUNNER_TEMP/published-tag.json"
python3 - "$package" "$RUNNER_TEMP/published-tag.json" <<'PY'
import json, os, sys
from pathlib import Path
from scripts.release.core import require
gate = json.loads((Path(sys.argv[1]) / 'gate.json').read_text())
tag = json.loads(Path(sys.argv[2]).read_text())
require(tag['object']['type'] == 'commit' and tag['object']['sha'] == os.environ['GITHUB_SHA'], 'Published tag mismatch')
with open(os.environ['GITHUB_OUTPUT'], 'a') as out:
    out.write('release_issue=' + str(gate['release_issue']) + '\n')
PY
issue="$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["release_issue"])' "$package/gate.json")"
python3 - "$package" "$RUNNER_TEMP/completed-version.json" <<'PY'
import json, os, re, sys
from pathlib import Path
from scripts.release.client import GitHub
from scripts.release.core import verify_issues
package = Path(sys.argv[1]); spec = json.loads((package / 'release-requirements.json').read_text())
client = GitHub(os.environ['GITHUB_REPOSITORY'], os.environ['GH_TOKEN'])
issue = client.get(f"/issues/{spec['release_issue']}")
children = [client.get(f'/issues/{n}') for n in spec['mandatory_tasks']]
native = client.pages(f"/issues/{spec['release_issue']}/sub_issues")
verify_issues(spec, issue, children, native)
# Only formally tracked checklist items can exist here, verified above.
body = re.sub(r'^- \[ \]', '- [x]', issue['body'], flags=re.M)
Path(sys.argv[2]).write_text(json.dumps({'body': body}))
PY
gh api "repos/$GITHUB_REPOSITORY/issues/$issue" --method PATCH \
  --input "$RUNNER_TEMP/completed-version.json" > /dev/null
gh issue close "$issue" --repo "$GITHUB_REPOSITORY" --reason completed \
  --comment "Published v$VERSION from the approved candidate. APK bytes and source tag verified. See release assets for evidence and checksums."
