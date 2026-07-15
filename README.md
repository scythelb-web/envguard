# 🔒 EnvGuard

**Validate your .env files against a schema.** Never ship with a broken config again.

<p align="center">
  <img src="https://img.shields.io/badge/python-3.10+-blue" alt="Python 3.10+">
  <img src="https://img.shields.io/badge/license-MIT-green" alt="MIT">
  <img src="https://img.shields.io/badge/status-open%20source-58a6ff" alt="Open Source">
</p>

## Why?

Every project ships with a broken `.env` at least once. Missing `DATABASE_URL`. Wrong port. Typo in a key. You don't find out until the app crashes — or worse, in production.

**EnvGuard catches these before they bite you.** Define a schema, run one command, and get a clear report of what's wrong.

## Features

- ✅ **Missing key detection** — required keys not in `.env`
- 🔢 **Type validation** — string, number, boolean
- ❓ **Optional keys** — add `?` suffix (`SENDGRID_KEY: "string?"`)
- 🔍 **Unused key detection** — keys in `.env` but not in schema
- 🎨 **Colored output** — red for errors, yellow for warnings
- 🤖 **CI-friendly** — exit code 1 on errors, 0 on pass
- ⚡ **Auto-generate schemas** — `envguard init` guesses types from existing `.env`

## Quick Start

```bash
pip install git+https://github.com/scythelb-web/envguard.git
```

Or clone and install:

```bash
git clone https://github.com/scythelb-web/envguard.git
cd envguard
pip install -e .
```

### 1. Create a schema

```bash
envguard init
```

This reads your `.env` and generates `.env.schema.json`:

```json
{
  "DATABASE_URL": "string",
  "PORT": "number",
  "DEBUG": "boolean",
  "SENDGRID_KEY": "string?"
}
```

Mark optional keys with `?` — they won't trigger a "missing" error.

### 2. Check your .env

```bash
envguard check
```

### 3. Add to CI

```yaml
# GitHub Actions
- name: Validate .env
  run: |
    pip install git+https://github.com/scythelb-web/envguard.git
    envguard check
```

Or as a pre-commit hook:

```yaml
# .pre-commit-config.yaml
- repo: local
  hooks:
    - id: envguard
      name: Validate .env
      entry: envguard check
      language: system
      files: '\.env$'
```

## Commands

| Command | Description |
|---------|-------------|
| `envguard check [schema]` | Validate `.env` against schema |
| `envguard init` | Generate schema from existing `.env` |

Options:
- `--env PATH` — custom `.env` path (default: `.env`)
- `-o PATH` — custom output for `init` (default: `.env.schema.json`)

## Schema Format

```json
{
  "KEY_NAME": "type?"
}
```

Types: `string`, `number`, `boolean`
Suffix `?` means optional.

## Example Output

```
✖ Missing required keys:
  • DATABASE_URL
  • SENDGRID_KEY

⚠ Type mismatches:
  • PORT: expected number, got 'three thousand'

ℹ Unused keys:
  • OLD_DEPRECATED_KEY (in .env but not in schema)

4 issues found.
```

## License

MIT — use it, fork it, ship it.
