"""Pinned deployment tooling, official archives, SHA256 verified before extraction."""

import hashlib
import io
import os
import sys
import zipfile
from pathlib import Path

from safe_http import open_https

TOOLS = {
    "terraform": (
        "https://releases.hashicorp.com/terraform/1.17.3/",
        "terraform_1.17.3_linux_amd64.zip",
        "terraform_1.17.3_SHA256SUMS",
        "terraform",
        "c020da3e2b9e6ab1484119034bfe4233aa2b1669fc10e2455edded020ccd0510",
    ),
    "render": (
        "https://github.com/render-oss/cli/releases/download/v2.45.0/",
        "cli_2.45.0_linux_amd64.zip",
        "cli_2.45.0_SHA256SUMS",
        "cli_v2.45.0",
        "376a8d260e2ca94f7c809c0360644477ba8ff4f9c2582eb8723109e6ddd6a860",
    ),
}


def download(url):
    with open_https(url, timeout=60, release_redirects=True) as response:
        return response.read()


def main():
    tool, directory = sys.argv[1:]
    base, archive, sums, member, trusted_checksum = TOOLS[tool]
    checksum = next(
        row.split()[0]
        for row in download(base + sums).decode().splitlines()
        if row.split()[-1].lstrip("*") == archive
    )
    data = download(base + archive)
    if (
        checksum != trusted_checksum
        or hashlib.sha256(data).hexdigest() != trusted_checksum
    ):
        raise ValueError("Tool archive integrity check failed")
    path = Path(directory)
    path.mkdir(parents=True, exist_ok=True)
    target = path / tool
    with zipfile.ZipFile(io.BytesIO(data)) as source:
        target.write_bytes(source.read(member))
    os.chmod(target, 0o700)
    print("Installed pinned, checksum-verified " + tool)


if __name__ == "__main__":
    main()
