import re
from pathlib import Path
from typing import Optional


FILE_CONSTRAINTS = {
    "max_size": 10 * 1024 * 1024,
    "supported_extensions": [".md", ".txt", ".ass", ".srt"],
}

COPY_CONSTRAINTS = {
    "primary_copy": {"max_length": 8, "min_length": 1},
    "secondary_copy": {"max_length": 20, "min_length": 0},
    "subject_element": {"max_length": 50},
}

SUPPORTED_EXTENSIONS = {".md", ".txt", ".ass", ".srt"}
MAX_FILE_SIZE = 10 * 1024 * 1024

_ASS_TAG_PATTERN = re.compile(r"\{[^}]*\}")


def detect_file_type(file_name: str) -> Optional[str]:
    ext = file_name.rsplit(".", 1)[-1].lower() if "." in file_name else ""
    mapping = {
        "md": "script",
        "txt": "text",
        "ass": "subtitle",
        "srt": "subtitle",
    }
    return mapping.get(ext)


def validate_file_size(size: int) -> bool:
    return size <= FILE_CONSTRAINTS["max_size"]


def validate_file_extension(file_name: str) -> bool:
    ext = file_name.rsplit(".", 1)[-1].lower() if "." in file_name else ""
    return f".{ext}" in FILE_CONSTRAINTS["supported_extensions"]


def parse_ass(content: bytes) -> dict:
    text = content.decode("utf-8", errors="replace")
    lines: list[str] = []
    in_events = False

    for line in text.splitlines():
        stripped = line.strip()
        if stripped.lower() == "[events]":
            in_events = True
            continue
        if stripped.startswith("[") and stripped.endswith("]"):
            in_events = False
            continue
        if in_events and stripped.lower().startswith("dialogue:"):
            dialogue_part = stripped[len("dialogue:"):].strip()
            fields = dialogue_part.split(",", 9)
            if len(fields) >= 10:
                raw_text = fields[9]
                clean_text = _ASS_TAG_PATTERN.sub("", raw_text)
                clean_text = clean_text.replace("\\N", "\n").replace("\\n", "\n")
                for text_line in clean_text.split("\n"):
                    text_line = text_line.strip()
                    if text_line:
                        lines.append(text_line)

    return {
        "text": "\n".join(lines),
        "file_type": "subtitle",
        "line_count": len(lines),
    }


def parse_srt(content: bytes) -> dict:
    text = content.decode("utf-8", errors="replace")
    lines: list[str] = []
    blocks = re.split(r"\n\s*\n", text.strip())

    for block in blocks:
        block_lines = block.strip().splitlines()
        if len(block_lines) < 3:
            continue
        for line in block_lines[2:]:
            line = line.strip()
            if line:
                lines.append(line)

    return {
        "text": "\n".join(lines),
        "file_type": "subtitle",
        "line_count": len(lines),
    }


def parse_file(content: bytes, filename: str) -> dict:
    ext = Path(filename).suffix.lower()

    if ext not in SUPPORTED_EXTENSIONS:
        raise ValueError(f"Unsupported format: {ext}")

    if len(content) > MAX_FILE_SIZE:
        raise ValueError("File too large")

    if ext == ".ass":
        return parse_ass(content)
    elif ext == ".srt":
        return parse_srt(content)
    else:
        text = content.decode("utf-8", errors="replace")
        file_type = detect_file_type(filename) or "text"
        return {
            "text": text,
            "file_type": file_type,
            "line_count": len([l for l in text.splitlines() if l.strip()]),
        }
