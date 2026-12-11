# Contributing

## Development workflow

1. Fork the repository and create a focused branch from `master`.
2. Follow the setup commands in [README.md](README.md).
3. Keep unrelated presentation-content and tooling changes in separate pull requests.
4. Add or update unit tests for behavior changes. Tests use Python's standard `unittest` framework.
5. Run the checks before opening a pull request:

   ```sh
   python -m unittest discover -s tests -v
   eveno-deck validate
   python -m pip wheel --no-deps .
   ```

6. Describe user-visible changes, checks performed, and any deck-content decisions in the pull request.

## Style

Follow PEP 8 and the existing standard-library-only implementation. Keep XML handling within `presentation.py`, command-line behavior in `cli.py`, and avoid introducing runtime dependencies without discussing the need first.

## Presentation changes

PowerPoint files are binary and difficult to review. Include a clear description of changed slides and before/after screenshots where useful. Do not replace draft business figures with invented values; ask the owner to supply or approve content.
