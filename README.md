# Eveno Business Model Canvas

The Eveno pitch deck and a small, dependency-free Python tool for validating the PowerPoint package and extracting its text. The presentation itself is `Eveno-Pitch-Deck.pptx`.

> **Content note:** The deck is a June 2019 draft. Slides 8–10, 13, and 14 still contain template text or placeholders such as “Lorem ipsum” and `$XXXXX`; these need owner review rather than automated replacement.

## Prerequisites

- Git
- Python 3.9 or newer
- PowerPoint, Keynote, or LibreOffice only if you want to view or edit the slides (not required by the tools)

No runtime third-party packages, credentials, or configuration files are required.

## Setup

```sh
git clone git@github.com:amirphl/Eveno-Business-Model-Canvas.git
cd Eveno-Business-Model-Canvas
python3 -m venv .venv
. .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e .
```

On Windows, activate the environment with `.venv\Scripts\activate` and use `python` instead of `python3`.

## Run

From the repository root, validate the checked-in presentation:

```sh
eveno-deck validate
```

Expected output:

```text
Valid presentation: Eveno-Pitch-Deck.pptx (15 slides)
```

Extract all slide text to review or search it:

```sh
eveno-deck text > deck-text.txt
```

Both commands accept another PPTX path, for example `eveno-deck validate path/to/deck.pptx`. `python -m eveno_deck validate` is equivalent to the console command. Validation reports malformed XML, missing package parts, duplicate or encrypted archive members, oversized archives, and broken internal relationships. External links are not fetched.

## Test and build

Run the unit and CLI smoke tests, including validation of the real deck:

```sh
python -m unittest discover -s tests -v
```

Build a wheel (pip installs the setuptools build backend in an isolated environment):

```sh
python -m pip wheel --no-deps .
```

The wheel is written to the current directory. To remove generated build artifacts, delete `build/`, `src/eveno_deck.egg-info/`, and the generated `.whl` file.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). Please do not commit exported slide text, virtual environments, or build artifacts. Preserve the original deck unless a change explicitly concerns its content.

## License

No license has been selected. The repository owner must choose and add one before others have explicit permission to copy, modify, or distribute this work.
