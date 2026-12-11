import io
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from zipfile import ZipFile

from eveno_deck.cli import main
from eveno_deck.presentation import PresentationError, extract_text, validate_presentation

ROOT = Path(__file__).resolve().parents[1]
DECK = ROOT / "Eveno-Pitch-Deck.pptx"


def presentation_bytes(slide=True, broken_relationship=False):
    output = io.BytesIO()
    with ZipFile(output, "w") as archive:
        archive.writestr("[Content_Types].xml", "<Types/>")
        archive.writestr("_rels/.rels", "<Relationships/>")
        archive.writestr("ppt/presentation.xml", "<presentation/>")
        if slide:
            archive.writestr(
                "ppt/slides/slide1.xml",
                '<p:sld xmlns:p="urn:test" xmlns:a='
                '"http://schemas.openxmlformats.org/drawingml/2006/main">'
                "<a:p><a:r><a:t>Hello</a:t></a:r><a:r><a:t> Eveno</a:t></a:r></a:p>"
                "</p:sld>",
            )
        if broken_relationship:
            archive.writestr(
                "ppt/_rels/presentation.xml.rels",
                '<Relationships xmlns='
                '"http://schemas.openxmlformats.org/package/2006/relationships">'
                '<Relationship Id="rId1" Type="slide" Target="slides/missing.xml"/>'
                "</Relationships>",
            )
    return output.getvalue()


class PresentationTests(unittest.TestCase):
    def write_presentation(self, directory, data):
        path = Path(directory) / "test.pptx"
        path.write_bytes(data)
        return path

    def test_repository_deck_is_valid(self):
        self.assertEqual(validate_presentation(DECK), 15)

    def test_extracts_paragraph_text(self):
        with tempfile.TemporaryDirectory() as directory:
            path = self.write_presentation(directory, presentation_bytes())
            self.assertEqual(extract_text(path), "Slide 1\nHello Eveno\n")

    def test_rejects_broken_internal_relationship(self):
        with tempfile.TemporaryDirectory() as directory:
            path = self.write_presentation(
                directory, presentation_bytes(broken_relationship=True)
            )
            with self.assertRaisesRegex(PresentationError, "Broken relationship"):
                validate_presentation(path)

    def test_rejects_deck_without_slides(self):
        with tempfile.TemporaryDirectory() as directory:
            path = self.write_presentation(directory, presentation_bytes(slide=False))
            with self.assertRaisesRegex(PresentationError, "no slides"):
                validate_presentation(path)

    def test_rejects_missing_file(self):
        with self.assertRaisesRegex(PresentationError, "not found"):
            validate_presentation("missing.pptx")

    def test_cli_smoke_test(self):
        with patch("sys.stdout", new_callable=io.StringIO) as stdout:
            self.assertEqual(main(["validate", str(DECK)]), 0)
            self.assertIn("15 slides", stdout.getvalue())


if __name__ == "__main__":
    unittest.main()
