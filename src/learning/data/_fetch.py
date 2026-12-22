"""Download files into the cache, checking their sha256."""

from __future__ import annotations

import hashlib
import os
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

from learning.data._errors import ChecksumError, UnsafeUrlError

_CHUNK = 1 << 20
_TOKEN_VARS = ("LEARNING_TOKEN", "GITHUB_TOKEN")
_GITHUB_HOSTS = {"github.com", "api.github.com"}
ALLOWED_HOSTS = frozenset(_GITHUB_HOSTS | {"huggingface.co", "iqengine.org"})
"""The hosts that a dataset's files can be downloaded from. Adding a dataset on another host adds it here."""


def cache_dir() -> Path:
    """Return the directory that fetched files are saved in.

    It is ``$LEARNING_CACHE`` if set, otherwise ``learning`` in ``$XDG_CACHE_HOME``
    (``~/.cache`` by default).

    Returns:
        The cache directory. It may not exist yet.
    """
    override = os.environ.get("LEARNING_CACHE")
    if override:
        return Path(override)
    return Path(os.environ.get("XDG_CACHE_HOME") or Path.home() / ".cache") / "learning"


def sha256_of(path: Path) -> str:
    """Return the hex sha256 of a file."""
    digest = hashlib.sha256()
    with path.open("rb") as file:
        while chunk := file.read(_CHUNK):
            digest.update(chunk)
    return digest.hexdigest()


def check_url(url: str) -> None:
    """Raise `UnsafeUrlError` unless ``url`` is an HTTPS address, without credentials, on an allowed host.

    ``urlopen`` also opens ``file://`` and other schemes, so the scheme is checked before any download.
    """
    parts = urlsplit(url)
    if parts.scheme != "https" or not parts.hostname or parts.username is not None or parts.password is not None:
        raise UnsafeUrlError(f"{url!r} is not an HTTPS URL without credentials")
    if parts.hostname not in ALLOWED_HOSTS:
        raise UnsafeUrlError(f"{parts.hostname} is not an allowed download host: {', '.join(sorted(ALLOWED_HOSTS))}")


def _request(url: str) -> Request:
    headers = {"User-Agent": "learning"}
    token = next((os.environ[var] for var in _TOKEN_VARS if os.environ.get(var)), None)
    if token and urlsplit(url).hostname in _GITHUB_HOSTS:  # a private repo's release assets
        headers["Authorization"] = f"Bearer {token}"
        headers["Accept"] = "application/octet-stream"
    return Request(url, headers=headers)


def download(url: str, dest: Path, sha256: str) -> None:
    """Download ``url`` to ``dest``, keeping nothing if the sha256 does not match.

    The file is written beside ``dest`` and moved into place once it is complete and checked, so a failed
    or interrupted download never leaves a partial file.

    Args:
        url: The HTTPS address to download.
        dest: Where to save the file. Its folder is created if needed.
        sha256: The expected hex digest of the file.

    Raises:
        UnsafeUrlError: ``url``, or the address a redirect leads to, is not an HTTPS URL on an allowed host.
        ChecksumError: The downloaded bytes do not have the expected digest.
    """
    check_url(url)
    dest.parent.mkdir(parents=True, exist_ok=True)
    # The process ID keeps two processes that download the same file at once, such as two notebooks in a
    # parallel docs build, from writing to one partial file.
    tmp = dest.with_name(f"{dest.name}.{os.getpid()}.part")
    digest = hashlib.sha256()
    try:
        # The URL is checked above: HTTPS, no credentials, and an allowed host.
        with urlopen(_request(url)) as response, tmp.open("wb") as file:  # nosemgrep: dynamic-urllib-use-detected
            if urlsplit(response.geturl()).scheme != "https":  # a redirect must not leave HTTPS
                raise UnsafeUrlError(f"{url!r} redirected to {response.geturl()!r}, which is not HTTPS")
            while chunk := response.read(_CHUNK):
                digest.update(chunk)
                file.write(chunk)
        if digest.hexdigest() != sha256:
            raise ChecksumError(f"{url}: expected sha256 {sha256}, got {digest.hexdigest()}")
        tmp.replace(dest)
    finally:
        tmp.unlink(missing_ok=True)
