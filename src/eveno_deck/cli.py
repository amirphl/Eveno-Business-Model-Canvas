"""Command-line interface for the Eveno deck tools."""

import argparse
from pathlib import Path
import sys

from .presentation import PresentationError, extract_text, validate_presentation

def build_parser():
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)
    for command, help_text in (
        ("validate", "check the PPTX package and its relationships"),
        ("text", "print slide text"),
    ):
        subparser = subparsers.add_parser(command, help=help_text)
        subparser.add_argument(
            "presentation",
            nargs="?",
            type=Path,
            default=Path("Eveno-Pitch-Deck.pptx"),
            help="PPTX file to inspect (defaults to ./Eveno-Pitch-Deck.pptx)",
        )
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        if args.command == "validate":
            slides = validate_presentation(args.presentation)
            print(f"Valid presentation: {args.presentation} ({slides} slides)")
        else:
            validate_presentation(args.presentation)
            print(extract_text(args.presentation), end="")
    except PresentationError as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
