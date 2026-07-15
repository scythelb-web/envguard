#!/usr/bin/env python3
"""EnvGuard — validate .env files against a schema."""

import sys
import argparse
from pathlib import Path
from envguard.checker import validate

GREEN = "\033[32m"
RED = "\033[31m"
YELLOW = "\033[33m"
CYAN = "\033[36m"
BOLD = "\033[1m"
RESET = "\033[0m"


def main():
    parser = argparse.ArgumentParser(
        description="Validate .env files against a schema",
        prog="envguard",
    )
    sub = parser.add_subparsers(dest="command")

    # envguard check
    check = sub.add_parser("check", help="Validate .env against a schema")
    check.add_argument("schema", nargs="?", default=".env.schema.json",
                       help="Schema file (default: .env.schema.json)")
    check.add_argument("--env", default=".env",
                       help="Env file to check (default: .env)")

    # envguard init
    init = sub.add_parser("init", help="Create a sample schema from .env")
    init.add_argument("--env", default=".env",
                      help="Env file to read (default: .env)")
    init.add_argument("-o", "--output", default=".env.schema.json",
                      help="Output schema file (default: .env.schema.json)")

    args = parser.parse_args()

    if args.command == "init":
        cmd_init(args)
    elif args.command == "check":
        cmd_check(args)
    else:
        parser.print_help()


def cmd_check(args):
    if not Path(args.schema).exists():
        print(f"{RED}✖ Schema not found:{RESET} {args.schema}")
        print(f"  Run {CYAN}envguard init{RESET} to generate one from your .env")
        sys.exit(1)

    if not Path(args.env).exists():
        print(f"{YELLOW}⚠ Env file not found:{RESET} {args.env}")
        print(f"  (only checking for missing required keys)")
        env_path = ".env"
    else:
        env_path = args.env

    issues = validate(args.schema, env_path)

    if not issues:
        print(f"{GREEN}✓ All good!{RESET} {args.env} matches {args.schema}")
        sys.exit(0)

    # Group issues
    missing = [i for i in issues if i["type"] == "missing"]
    type_errs = [i for i in issues if i["type"] == "type_mismatch"]
    unused = [i for i in issues if i["type"] == "unused"]

    if missing:
        print(f"\n{BOLD}{RED}✖ Missing required keys:{RESET}")
        for m in missing:
            print(f"  {RED}•{RESET} {m['key']}")

    if type_errs:
        print(f"\n{BOLD}{YELLOW}⚠ Type mismatches:{RESET}")
        for t in type_errs:
            print(f"  {YELLOW}•{RESET} {t['message']}")

    if unused:
        print(f"\n{BOLD}{CYAN}ℹ Unused keys:{RESET}")
        for u in unused:
            print(f"  {CYAN}•{RESET} {u['key']} (in .env but not in schema)")

    total = len(issues)
    print(f"\n{BOLD}{total} issue{'s' if total != 1 else ''} found.{RESET}")

    # Exit 1 if there are errors (missing or type mismatches), 0 if only warnings (unused)
    has_errors = missing or type_errs
    sys.exit(1 if has_errors else 0)


def cmd_init(args):
    """Generate a schema from an existing .env file with guessed types."""
    from envguard.checker import parse_env

    env = parse_env(args.env)
    if not env:
        print(f"{RED}✖ No .env found or it's empty{RESET}")
        sys.exit(1)

    schema = {}
    for key, value in env.items():
        # Guess the type
        if value.lower() in ("true", "false", "yes", "no"):
            schema[key] = "boolean"
        elif value.isdigit() or (value.startswith("-") and value[1:].isdigit()):
            schema[key] = "number"
        elif value.replace(".", "", 1).isdigit():
            schema[key] = "number"
        else:
            schema[key] = "string"

    import json
    Path(args.output).write_text(json.dumps(schema, indent=2) + "\n")

    print(f"{GREEN}✓ Schema written to {args.output}{RESET}")
    print(f"  Review it and add {CYAN}?{RESET} suffix to optional keys.")
    print(f"  Then run {CYAN}envguard check{RESET}")


if __name__ == "__main__":
    main()
