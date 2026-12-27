"""Project-relative files and immutable output versions."""

import hashlib
import io
import json
import ntpath
import os
import re
import tempfile
import zipfile
from pathlib import Path, PureWindowsPath

from PIL import Image, ImageOps

PICTURES = {".png": "PNG", ".jpeg": "JPEG", ".jpg": "JPEG", ".webp": "WEBP"}
_IMAGE_FORMATS = tuple(dict.fromkeys(PICTURES.values()))
REPORTS = {".txt", ".md", ".csv", ".json"}
MAX_SIZE = 32 * 1024 * 1024


def digest(data):
    return hashlib.sha256(data).hexdigest()


def _reserved_windows_name(part: str) -> bool:
    # Apply Windows rules on every host so project files remain portable.
    if hasattr(ntpath, "isreserved"):
        return ntpath.isreserved(part)
    return PureWindowsPath(part).is_reserved()  # Python 3.11 and 3.12


def project_file(root: Path, name: str):
    parts = name.replace("\\", "/").split("/")
    if any(
        not p
        or p.startswith(".")
        or p.endswith((" ", "."))
        or re.search(r'[<>:"|?*\x00-\x1f]', p)
        or _reserved_windows_name(p)
        or p.casefold() in {"node_modules", "venv", "credentials.json", "auth.json"}
        for p in parts
    ):
        raise ValueError(f"Use a portable relative project path: {name}")
    path = root
    for part in parts:
        path = path / part
        if path.is_symlink() or getattr(path, "is_junction", lambda: False)():
            raise ValueError(f"Linked paths are unsupported: {name}")
    if not path.resolve().is_relative_to(root):
        raise ValueError("Path leaves this project")
    return path


def read(path):
    if not path.is_file() or path.stat().st_size > MAX_SIZE:
        raise ValueError(f"Expected a regular file up to 32 MiB: {path.name}")
    return path.read_bytes()


def picture(data):
    with Image.open(io.BytesIO(data), formats=_IMAGE_FORMATS) as img:
        if img.width * img.height > 32_000_000:
            raise ValueError("Image is over 32 megapixels")
        img.load()
        return ImageOps.exif_transpose(img)


def encode(img, suffix=".png"):
    if suffix not in PICTURES:
        raise ValueError("Choose PNG, JPEG or WebP for image output")
    image_format = PICTURES[suffix]
    stream = io.BytesIO()
    if image_format == "JPEG":
        if "A" in img.getbands():
            raise ValueError("Choose PNG or WebP to preserve alpha")
        img = img.convert("RGB")
    img.save(stream, format=image_format, quality=93)
    if stream.tell() > MAX_SIZE:
        raise ValueError("Encoded image exceeds 32 MiB")
    return stream.getvalue()


def extract(path, data):
    ext = path.suffix.lower()
    if ext in PICTURES:
        picture(data)
        return None
    if ext == ".pdf":
        from pypdf import PdfReader

        pdf = PdfReader(io.BytesIO(data))
        if pdf.is_encrypted or len(pdf.pages) > 100:
            raise ValueError("Provide an unlocked PDF of at most 100 pages")
        pages = [page.extract_text() for page in pdf.pages]
        if not any(p.strip() for p in pages):
            raise ValueError("Scanned PDF needs OCR or page screenshots")
        return "\n".join(f"Page {n}\n{p}" for n, p in enumerate(pages, 1))
    if ext == ".xlsx":
        from openpyxl import load_workbook

        with zipfile.ZipFile(io.BytesIO(data)) as archive:
            if sum(f.file_size for f in archive.infolist()) > MAX_SIZE:
                raise ValueError("Workbook is too large uncompressed")
        book = load_workbook(io.BytesIO(data), read_only=True)
        try:
            lines = []
            for sheet in book:
                if (sheet.max_column or 0) > 256 or (sheet.max_row or 0) > 10000:
                    raise ValueError("Use a smaller worksheet")
                lines.append(sheet.title)
                for row in sheet.iter_rows(values_only=True):
                    lines.append(json.dumps(row, default=str, ensure_ascii=False))
            return "\n".join(lines)
        finally:
            book.close()
    if ext not in REPORTS | {
        ".py",
        ".js",
        ".ts",
        ".jsx",
        ".tsx",
        ".css",
        ".html",
        ".rs",
        ".go",
        ".java",
        ".cpp",
        ".sql",
        ".diff",
        ".patch",
        ".yaml",
        ".yml",
        ".toml",
        ".log",
    }:
        raise ValueError(f"Unsupported attachment type: {ext}")
    return data.decode("utf-8-sig")


def write_atomic(path, data, replace=False):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as staged:
        temp = Path(staged.name)
        try:
            staged.write(data)
            staged.flush()
            os.fsync(staged.fileno())
        except BaseException:
            staged.close()
            temp.unlink(missing_ok=True)
            raise
    try:
        if replace:
            os.replace(temp, path)
        else:
            os.link(temp, path)
    finally:
        temp.unlink(missing_ok=True)


def publish(root, item, data):
    path = project_file(root, item["output"])
    if digest(data) != item["sha256"]:
        raise ValueError("Stored version failed verification")
    if not path.exists():
        write_atomic(path, data)
    if digest(read(path)) != item["sha256"]:
        raise FileExistsError(
            f"Different file already exists: {path.name}. Export to a new name."
        )
