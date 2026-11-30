# Contributing

Thanks for your interest in improving `egyptian-national-id`!

## Ground rules

- **Never use a real person's national ID number** in code, tests,
  examples, issues, or pull requests. Construct synthetic numbers with
  `egyptian_national_id.compute_check_digit` instead, exactly as the
  existing tests do.
- Keep the library **zero-dependency** and fully offline. Pull requests
  that add runtime dependencies or network calls will not be accepted.
- Keep checksum verification **opt-in**. The check-digit scheme is
  unofficial / reverse-engineered; don't make it stricter by default.
- This library parses and validates only — features that generate or
  fabricate full national ID numbers are out of scope.

## Development setup

```bash
git clone https://github.com/baselprof2020/egyptian-national-id.git
cd egyptian-national-id
python -m venv .venv && source .venv/bin/activate
pip install -e .
pip install pytest
```

## Running the tests

```bash
pytest
```

Please make sure the full suite passes on Python 3.9–3.12 before
opening a pull request, and add tests for any behavior you change.

## Pull requests

1. Fork the repo and create a feature branch.
2. Make your change, with tests and doc updates where relevant.
3. Describe *what* changed and *why* in the pull request description.

By contributing, you agree that your contributions are licensed under
the project's MIT license.
