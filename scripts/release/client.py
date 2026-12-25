"""Bounded, GET-only GitHub API client. Tokens never follow artifact redirects."""
import hashlib
import json
from pathlib import Path
import re
import time
import urllib.error
import urllib.parse
import urllib.request

from .core import GateError, positive, require


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def trusted_blob(url):
    parts = urllib.parse.urlsplit(url)
    host = parts.hostname or ''
    require(parts.scheme == 'https' and not parts.username and not parts.password
            and parts.port in (None, 443)
            and any(host.endswith(suffix) for suffix in
                    ('.blob.core.windows.net', '.actions.githubusercontent.com', '.githubusercontent.com')),
            'Unexpected artifact storage redirect')


class BlobRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        trusted_blob(newurl)
        return super().redirect_request(req, fp, code, msg, headers, newurl)


class GitHub:
    def __init__(self, repository, token):
        require(re.fullmatch(r'[A-Za-z0-9_-]+/[A-Za-z0-9_.-]+', repository)
                and '..' not in repository and token, 'Repository/token missing or invalid')
        self.repository = repository
        self.base = 'https://api.github.com/repos/' + repository
        self.headers = {'Authorization': 'Bearer ' + token, 'Accept': 'application/vnd.github+json',
                        'X-GitHub-Api-Version': '2022-11-28', 'User-Agent': 'unkernel-release-preflight'}
        self.opener = urllib.request.build_opener(NoRedirect())

    def get(self, path, missing=False):
        require(path.startswith('/') and not any(x in path for x in ('://', '..', '\n', '\r')), 'Invalid API path')
        request = urllib.request.Request(self.base + path, headers=self.headers, method='GET')
        try:
            with self.opener.open(request, timeout=30) as response:
                content = response.read(8 * 1024 * 1024 + 1)
            require(len(content) <= 8 * 1024 * 1024, 'API response limit exceeded')
            return json.loads(content)
        except urllib.error.HTTPError as error:
            if missing and error.code == 404:
                return None
            raise GateError(f'GitHub read failed: HTTP {error.code}') from None
        except (OSError, ValueError) as error:
            if isinstance(error, GateError):
                raise
            raise GateError('GitHub read unavailable or malformed') from None

    def pages(self, path, field=None):
        result = []
        separator = '&' if '?' in path else '?'
        for page in range(1, 21):
            response = self.get(f'{path}{separator}per_page=100&page={page}')
            items = response[field] if field else response
            require(isinstance(items, list), 'Malformed API collection')
            result.extend(items)
            if len(items) < 100:
                return result
        raise GateError('Pagination limit reached; refusing partial state')

    def download(self, artifact, destination):
        artifact_id = positive(artifact['id'])
        require(0 < artifact['size_in_bytes'] <= 256 * 1024 * 1024, 'Artifact size outside policy')
        request = urllib.request.Request(self.base + f'/actions/artifacts/{artifact_id}/zip', headers=self.headers)
        location = None
        try:
            response = self.opener.open(request, timeout=30)
        except urllib.error.HTTPError as error:
            require(error.code in (301, 302, 303, 307, 308), 'Artifact download unavailable')
            location = error.headers.get('Location', '')
        except OSError:
            raise GateError('Artifact download unavailable') from None
        if location is not None:
            trusted_blob(location)
            # No Authorization header here, including further validated redirects.
            blob = urllib.request.Request(location, headers={'User-Agent': 'unkernel-release-preflight'})
            try:
                response = urllib.request.build_opener(BlobRedirect()).open(blob, timeout=30)
            except (OSError, ValueError):
                raise GateError('Artifact blob unavailable') from None
        destination = Path(destination)
        digest, size, deadline = hashlib.sha256(), 0, time.monotonic() + 120
        try:
            with response, destination.open('xb') as stream:
                while chunk := response.read(1024 * 1024):
                    size += len(chunk)
                    require(size <= artifact['size_in_bytes'] and time.monotonic() < deadline, 'Artifact download limit exceeded')
                    digest.update(chunk)
                    stream.write(chunk)
            require(size == artifact['size_in_bytes'] and 'sha256:' + digest.hexdigest() == artifact['digest'], 'Artifact archive digest/size mismatch')
        except (OSError, ValueError):
            destination.unlink(missing_ok=True)
            raise GateError('Artifact archive failed integrity/availability checks') from None
