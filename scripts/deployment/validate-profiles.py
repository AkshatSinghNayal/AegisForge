"""Validate deployment configuration against current official platform schemas."""

import json
from pathlib import Path

import jsonschema
import yaml
from safe_http import open_https

ROOT = Path(__file__).resolve().parents[2]


def main():
    for filename, url in (
        ("render.yaml", "https://render.com/schema/render.yaml.json"),
        ("vercel.json", "https://openapi.vercel.sh/vercel.json"),
    ):
        with open_https(url, timeout=30) as response:
            schema = json.load(response)
        document = yaml.safe_load((ROOT / filename).read_text())
        jsonschema.validators.validator_for(schema)(schema).validate(document)
        print(filename + ": official schema valid")


if __name__ == "__main__":
    main()
