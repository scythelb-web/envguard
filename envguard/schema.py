import json
from pathlib import Path


def load_schema(path: str) -> dict:
    """Load a JSON schema file. Returns {key: type_string}."""
    raw = json.loads(Path(path).read_text())
    schema = {}
    for key, spec in raw.items():
        # spec is like "string", "number", "boolean", "string?"
        schema[key] = str(spec).lower()
    return schema
