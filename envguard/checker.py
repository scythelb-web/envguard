from pathlib import Path
from envguard.schema import load_schema


def parse_env(path: str) -> dict:
    """Parse a .env file into a dict. Handles comments, blank lines, quotes."""
    result = {}
    if not Path(path).exists():
        return result

    for line in Path(path).read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if "=" not in line:
            continue

        key, _, value = line.partition("=")
        key = key.strip()
        value = value.strip()

        # Strip quotes
        if len(value) >= 2:
            if (value.startswith('"') and value.endswith('"')) or \
               (value.startswith("'") and value.endswith("'")):
                value = value[1:-1]

        # Remove inline comments after value (handle spaces before #)
        if " #" in value:
            value = value.split(" #")[0].strip()

        result[key] = value

    return result


def check_type(value: str, expected: str) -> bool:
    """Check if value matches expected type."""
    t = expected.rstrip("?")
    if t == "string":
        return True  # everything is a string in .env
    elif t == "number":
        try:
            float(value)
            return True
        except ValueError:
            return False
    elif t == "boolean":
        return value.lower() in ("true", "false", "1", "0", "yes", "no")
    return False


def validate(schema_path: str, env_path: str = ".env") -> list[dict]:
    """Validate .env against schema. Returns list of issues."""
    schema = load_schema(schema_path)
    env = parse_env(env_path)
    issues = []

    for key, spec in schema.items():
        required = not spec.endswith("?")
        expected_type = spec.rstrip("?")

        if key not in env:
            if required:
                issues.append({
                    "key": key,
                    "type": "missing",
                    "message": f"Missing required key: {key} (expected {expected_type})"
                })
            continue

        if not check_type(env[key], spec):
            issues.append({
                "key": key,
                "type": "type_mismatch",
                "message": f"{key}: expected {expected_type}, got '{env[key]}'"
            })

    # Check for unused keys
    for key in env:
        if key not in schema:
            issues.append({
                "key": key,
                "type": "unused",
                "message": f"Unused key in .env: {key} (not in schema)"
            })

    return issues
