#!/usr/bin/env python3
"""
Merge PDF files one after the other (page after page), as listed in a JSON file.

Accepted JSON format:

    {
        "output": "result/merged.pdf",
        "files": [
            "documents/intro.pdf",
            "/absolute/path/to/chapter1.pdf"
        ]
    }

or simply a list:

    ["documents/intro.pdf", "documents/chapter1.pdf"]

Relative paths are resolved from the folder that contains the JSON file.
Files are merged in the order in which they appear in the list.

Usage:
    python merge_pdfs.py               (uses the files.json next to the script)
    python merge_pdfs.py files.json
    python merge_pdfs.py files.json -o output.pdf
"""

import argparse
import json
import sys
from pathlib import Path

from pypdf import PdfReader, PdfWriter

DEFAULT_OUTPUT = "merged.pdf"
DEFAULT_JSON = Path(__file__).resolve().parent / "files.json"


def load_config(json_path: Path) -> tuple[list[Path], Path | None]:
    """Read the JSON file and return (PDFs to merge, optional output path)."""
    try:
        data = json.loads(json_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError(f"Invalid JSON in {json_path}: {exc}") from exc

    output = None
    if isinstance(data, list):
        files = data
    elif isinstance(data, dict):
        files = data.get("files")
        output = data.get("output")
    else:
        raise ValueError("The JSON must be a list or an object with a 'files' key.")

    if not isinstance(files, list) or not files:
        raise ValueError("The 'files' list is missing or empty.")
    if not all(isinstance(f, str) for f in files):
        raise ValueError("Each entry in 'files' must be a string (file path).")

    base_dir = json_path.parent

    def resolve(p: str) -> Path:
        return (base_dir / Path(p).expanduser()).resolve()

    return [resolve(f) for f in files], (resolve(output) if output else None)


def merge_pdfs(pdf_paths: list[Path], output_path: Path) -> int:
    """Merge the PDFs in the given order. Return the total number of pages."""
    missing = [str(p) for p in pdf_paths if not p.is_file()]
    if missing:
        raise FileNotFoundError("File(s) not found:\n  " + "\n  ".join(missing))

    if output_path in pdf_paths:
        raise ValueError(f"The output file {output_path} is one of the input files.")

    writer = PdfWriter()
    for path in pdf_paths:
        reader = PdfReader(path)
        if reader.is_encrypted:
            reader.decrypt("")  # try an empty password; fails otherwise
        writer.append(reader)
        print(f"  + {path} ({len(reader.pages)} page(s))")

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("wb") as fh:
        writer.write(fh)
    return len(writer.pages)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Merge PDF files listed in a JSON file."
    )
    parser.add_argument(
        "files",
        type=Path,
        nargs="?",
        default=DEFAULT_JSON,
        help=f"JSON file listing the PDFs to merge (default: {DEFAULT_JSON})",
    )
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        help=f"Output PDF (overrides the JSON 'output' key; default: {DEFAULT_OUTPUT})",
    )
    args = parser.parse_args()

    try:
        pdf_paths, json_output = load_config(args.files)
        output = (args.output or json_output or Path(DEFAULT_OUTPUT)).resolve()
        print(f"Merging {len(pdf_paths)} file(s):")
        total = merge_pdfs(pdf_paths, output)
    except (OSError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    except Exception as exc:  # PDF read errors (corrupted or encrypted file…)
        print(f"Error while reading/writing PDF: {exc}", file=sys.stderr)
        return 1

    print(f"OK: {output} ({total} pages)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
