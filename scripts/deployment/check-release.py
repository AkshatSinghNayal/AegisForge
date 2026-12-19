"""Fail closed unless the exact current main commit passed every release workflow."""

import json
import os
import re

from safe_http import open_https

WORKFLOWS = ("quality.yml", "security.yml", "deployment-profile.yml")


def request(path):
    repository = os.environ["GITHUB_REPOSITORY"]
    if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", repository):
        raise ValueError("Invalid repository identity")
    url = "https://api.github.com/repos/" + repository + path
    with open_https(
        url,
        headers={
            "Authorization": "Bearer " + os.environ["GITHUB_TOKEN"],
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
        },
        timeout=15,
    ) as response:
        return json.load(response)


def main():
    sha = os.environ["RELEASE_SHA"]
    if not re.fullmatch(r"[0-9a-f]{40}", sha):
        raise ValueError("A full reviewed commit SHA is required")
    if os.environ.get("GITHUB_REF") != "refs/heads/main":
        raise ValueError("Dispatch must use protected main")
    if os.environ.get("RELEASE_ENABLED") != "true":
        raise ValueError("Production release is disabled pending acceptance")
    if request("/git/ref/heads/main")["object"]["sha"] != sha:
        raise ValueError("Release must match current main")
    for workflow in WORKFLOWS:
        runs = request(
            f"/actions/workflows/{workflow}/runs?branch=main&event=push&per_page=100"
        )["workflow_runs"]
        matching = sorted(
            (r for r in runs if r["head_sha"] == sha),
            key=lambda r: (r["run_number"], r.get("run_attempt", 1)),
            reverse=True,
        )
        if not matching or matching[0]["conclusion"] != "success":
            raise ValueError("Required workflow has not passed: " + workflow)
    print("Exact current main commit passed all required release workflows.")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:  # noqa: BLE001 - never echo provider bodies/secrets
        # HTTP errors and provider response bodies can include sensitive data.
        if type(exc) is ValueError:
            print(str(exc))
        else:
            print("Release verification unavailable; deployment refused.")
        raise SystemExit(1) from None
