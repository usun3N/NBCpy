# Contributing

## Development Setup

```bash
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -U pip
python -m pip install -e ".[dev]"
```

## Checks

```bash
python -m pytest
python -m ruff check .
python -m mypy
python -m build
python -m twine check dist/*
```

Do not commit real API keys. Use environment variables for live smoke tests.
