"""Validation and text extraction for Office Open XML presentations."""

from pathlib import Path, PurePosixPath
import posixpath
import re
from zipfile import BadZipFile, ZipFile
from xml.etree import ElementTree

MAX_ARCHIVE_SIZE = 100 * 1024 * 1024
MAX_MEMBER_SIZE = 25 * 1024 * 1024
MAX_MEMBERS = 2_000
RELATIONSHIPS_NAMESPACE = "http://schemas.openxmlformats.org/package/2006/relationships"
TEXT_NAMESPACE = "http://schemas.openxmlformats.org/drawingml/2006/main"


class PresentationError(ValueError):
    """Raised when a presentation is missing or structurally invalid."""


def _slide_number(name):
    match = re.fullmatch(r"ppt/slides/slide(\d+)\.xml", name)
    return int(match.group(1)) if match else None


def _relationship_source(name):
    path = PurePosixPath(name)
    if name == "_rels/.rels":
        return ""
    if path.parent.name != "_rels" or not path.name.endswith(".rels"):
        return None
    return str(path.parent.parent / path.name[:-5])


def _relationship_target(source, target):
    if target.startswith("/"):
        normalized = posixpath.normpath(target.lstrip("/"))
    else:
        normalized = posixpath.normpath(posixpath.join(posixpath.dirname(source), target))
    if normalized == ".." or normalized.startswith("../"):
        raise PresentationError(f"Relationship target escapes the archive: {target}")
    return normalized


def _check_relationships(archive, name, members):
    root = ElementTree.fromstring(archive.read(name))
    source = _relationship_source(name)
    if source is None:
        raise PresentationError(f"Invalid relationship path: {name}")
    if source and source not in members:
        raise PresentationError(f"Relationship source is missing: {source}")
    for relationship in root.findall(f"{{{RELATIONSHIPS_NAMESPACE}}}Relationship"):
        target = relationship.get("Target")
        if not target:
            raise PresentationError(f"Relationship without a target in {name}")
        if relationship.get("TargetMode") == "External":
            continue
        resolved = _relationship_target(source, target)
        if resolved not in members:
            raise PresentationError(f"Broken relationship in {name}: {resolved}")


def validate_presentation(path):
    """Validate a presentation and return its slide count."""
    path = Path(path)
    if not path.is_file():
        raise PresentationError(f"Presentation not found: {path}")
    try:
        with ZipFile(path) as archive:
            infos = archive.infolist()
            names = [info.filename for info in infos]
            members = set(names)
            if len(infos) > MAX_MEMBERS:
                raise PresentationError(f"Archive contains more than {MAX_MEMBERS} members")
            if len(members) != len(names):
                raise PresentationError("Archive contains duplicate member names")
            if any(info.flag_bits & 0x1 for info in infos):
                raise PresentationError("Encrypted archives are not supported")
            if any(info.file_size > MAX_MEMBER_SIZE for info in infos):
                raise PresentationError(f"An archive member exceeds {MAX_MEMBER_SIZE} bytes")
            if sum(info.file_size for info in infos) > MAX_ARCHIVE_SIZE:
                raise PresentationError(f"Uncompressed archive exceeds {MAX_ARCHIVE_SIZE} bytes")
            for required in ("[Content_Types].xml", "_rels/.rels", "ppt/presentation.xml"):
                if required not in members:
                    raise PresentationError(f"Required presentation part is missing: {required}")
            for info in infos:
                if info.is_dir():
                    continue
                name = info.filename
                if name.endswith((".xml", ".rels")):
                    try:
                        ElementTree.fromstring(archive.read(name))
                    except ElementTree.ParseError as error:
                        raise PresentationError(f"Invalid XML in {name}: {error}") from error
                if name.endswith(".rels"):
                    _check_relationships(archive, name, members)
            slide_count = sum(_slide_number(name) is not None for name in members)
            if slide_count == 0:
                raise PresentationError("Presentation contains no slides")
            return slide_count
    except (BadZipFile, RuntimeError) as error:
        raise PresentationError(f"Invalid or unreadable presentation: {error}") from error


def extract_text(path):
    """Return slide-numbered paragraphs in presentation order."""
    with ZipFile(path) as archive:
        slides = sorted(
            (name for name in archive.namelist() if _slide_number(name) is not None),
            key=_slide_number,
        )
        output = []
        for name in slides:
            root = ElementTree.fromstring(archive.read(name))
            output.append(f"Slide {_slide_number(name)}")
            for paragraph in root.iter(f"{{{TEXT_NAMESPACE}}}p"):
                text = "".join(
                    node.text or "" for node in paragraph.iter(f"{{{TEXT_NAMESPACE}}}t")
                ).strip()
                if text:
                    output.append(text)
            output.append("")
        return "\n".join(output)
