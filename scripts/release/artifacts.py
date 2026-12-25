"""Validate archive entries before extraction; parse/verify actual APK metadata."""
import hashlib
import json
from pathlib import Path
import re
import stat
import subprocess
import zipfile

from .core import GateError, require, sha
from .json_data import strict_json

CANDIDATE_FILES = {'candidate.apk', 'candidate.json', 'build.json', 'SHA256SUMS'}


def verify_attestation(apk, repository, commit):
    try:
        subprocess.run(['gh', 'attestation', 'verify', str(apk), '--repo', repository,
                        '--signer-workflow', repository + '/.github/workflows/release.yml',
                        '--source-ref', 'refs/heads/main', '--source-digest', commit,
                        '--deny-self-hosted-runners'], check=True, stdout=subprocess.DEVNULL,
                       stderr=subprocess.DEVNULL, timeout=90)
    except (OSError, subprocess.SubprocessError):
        raise GateError('Candidate provenance attestation rejected or unavailable') from None


def digest(path):
    with Path(path).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def extract(archive, destination, expected):
    destination = Path(destination)
    require(not destination.exists(), 'Extraction destination already exists')
    try:
        with zipfile.ZipFile(archive) as bundle:
            infos = bundle.infolist()
            names = [info.filename for info in infos]
            require(set(names) == set(expected) and len(names) == len(set(names)), 'Unknown, missing or duplicate archive entry')
            require(sum(i.file_size for i in infos) <= 256 * 1024 * 1024, 'Uncompressed archive too large')
            for info in infos:
                require(info.filename == Path(info.filename).name and '\\' not in info.filename, 'Archive path traversal')
                require(stat.S_IFMT(info.external_attr >> 16) in (0, stat.S_IFREG), 'Nonregular archive entry')
                require(not info.flag_bits & 1, 'Encrypted archive entry')
                require(info.file_size <= (256 * 1024 * 1024 if info.filename.endswith('.apk') else 1024 * 1024), 'Entry too large')
            destination.mkdir()
            for info in infos:
                with bundle.open(info) as source, (destination / info.filename).open('xb') as target:
                    size = 0
                    while chunk := source.read(1024 * 1024):
                        size += len(chunk)
                        require(size <= info.file_size, 'Entry size mismatch')
                        target.write(chunk)
                require(size == info.file_size, 'Incomplete archive entry')
    except (zipfile.BadZipFile, OSError, RuntimeError) as error:
        raise GateError('Artifact archive unreadable') from error


def json_file(path):
    require(Path(path).stat().st_size <= 1024 * 1024, 'JSON file too large')
    return strict_json(Path(path).read_text())


def apk_metadata(apk, tools):
    def command(name, *arguments):
        try:
            result = subprocess.run([str(Path(tools) / name), *arguments], check=True,
                                    capture_output=True, text=True, timeout=60)
            return result.stdout
        except (OSError, subprocess.SubprocessError):
            raise GateError('APK verifier unavailable or APK verification failed') from None

    certificate_output = command('apksigner', 'verify', '--verbose', '--print-certs', str(apk))
    certificates = re.findall(r'Signer #[0-9]+ certificate SHA-256 digest: ([0-9A-Fa-f:]+)', certificate_output)
    require(len(certificates) == 1, 'Expected exactly one APK signer')
    certificate = sha(certificates[0].replace(':', '').lower())
    command('zipalign', '-c', '-P', '16', '4', str(apk))
    badging = command('aapt', 'dump', 'badging', str(apk))
    package = re.search(r"^package: name='([^']+)' versionCode='([0-9]+)' versionName='([^']+)'", badging, re.M)
    native = re.search(r'^native-code:(.*)$', badging, re.M)
    require(package and native, 'APK identity/ABI missing')
    require(re.findall(r"'([^']+)'", native.group(1)) == ['arm64-v8a'], 'APK ABI mismatch')
    return {'package': package.group(1), 'version_code': int(package.group(2)),
            'version': package.group(3), 'certificate_sha256': certificate, 'abi': 'arm64-v8a'}


def verify_candidate(folder, candidate_run, spec, policy, repository, commit, actual_metadata):
    try:
        candidate = json_file(Path(folder) / 'candidate.json')
        build = json_file(Path(folder) / 'build.json')
        expected = {'schema_version': 1, 'kind': 'signed-apk-candidate', 'repository': repository,
                    'commit': commit, 'version': spec['version'], 'build_run': candidate_run['id'],
                    'build_attempt': candidate_run['run_attempt'], 'apk_file': 'candidate.apk',
                    'abi': 'arm64-v8a'}
        require(all(type(candidate[k]) is type(v) and candidate[k] == v for k, v in expected.items()), 'Candidate identity mismatch')
        require(candidate['apk_sha256'] == digest(Path(folder) / 'candidate.apk'), 'Candidate APK digest mismatch')
        require(build['commit'] == commit and build['version'] == spec['version'] and build['ref'] == 'refs/heads/main', 'Build metadata mismatch')
        require(candidate['certificate_sha256'] == sha(policy['certificate_sha256']), 'Unapproved signing certificate')
        require(candidate['version_code'] == spec['version_code'], 'Android versionCode mismatch')
        require(actual_metadata == {'package': policy['application_id'], 'version_code': spec['version_code'],
                                   'version': spec['version'], 'certificate_sha256': policy['certificate_sha256'],
                                   'abi': 'arm64-v8a'}, 'Actual signed APK identity mismatch')
        sums = (Path(folder) / 'SHA256SUMS').read_text().splitlines()
        expected_sums = [digest(Path(folder) / name) + '  ' + name for name in sorted(('candidate.apk', 'candidate.json', 'build.json'))]
        require(sums == expected_sums, 'Checksum file mismatch')
        return candidate
    except (KeyError, TypeError, ValueError, OSError) as error:
        if isinstance(error, GateError):
            raise
        raise GateError('Incomplete candidate metadata') from error
