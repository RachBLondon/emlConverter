#!/usr/bin/env python3
"""Extract PDF attachments from EML files (single file or batch directory)."""

import email
import sys
from pathlib import Path


def extract_pdfs(eml_path: str, output_dir: str | None = None) -> list[str]:
    eml_file = Path(eml_path)
    if not eml_file.exists():
        print(f"Error: file not found: {eml_path}")
        sys.exit(1)

    out_dir = Path(output_dir) if output_dir else eml_file.parent
    out_dir.mkdir(parents=True, exist_ok=True)

    with open(eml_file, "rb") as f:
        msg = email.message_from_bytes(f.read())

    saved = []
    for part in msg.walk():
        content_type = part.get_content_type()
        disposition = part.get("Content-Disposition", "")

        is_pdf = content_type == "application/pdf" or (
            content_type == "application/octet-stream"
            and part.get_filename("").lower().endswith(".pdf")
        )

        if is_pdf and "attachment" in disposition:
            filename = part.get_filename()
            if not filename:
                filename = f"attachment_{len(saved) + 1}.pdf"

            out_path = out_dir / filename
            # Avoid overwriting: append a counter if needed
            stem, suffix = out_path.stem, out_path.suffix
            counter = 1
            while out_path.exists():
                out_path = out_dir / f"{stem}_{counter}{suffix}"
                counter += 1

            out_path.write_bytes(part.get_payload(decode=True))
            print(f"  Saved: {out_path}")
            saved.append(str(out_path))

    if not saved:
        print("  No PDF attachments found.")

    return saved


def extract_pdfs_batch(input_dir: str, output_dir: str | None = None) -> dict[str, list[str]]:
    dir_path = Path(input_dir)
    if not dir_path.is_dir():
        print(f"Error: directory not found: {input_dir}")
        sys.exit(1)

    eml_files = sorted(dir_path.glob("*.eml"))
    if not eml_files:
        print(f"No .eml files found in: {input_dir}")
        return {}

    print(f"Found {len(eml_files)} .eml file(s) in {input_dir}")
    results = {}
    for eml_file in eml_files:
        print(f"\nProcessing: {eml_file.name}")
        if output_dir:
            # Place each file's PDFs in a subdirectory named after the eml (without extension)
            file_out_dir = str(Path(output_dir) / eml_file.stem)
        else:
            file_out_dir = str(eml_file.parent / eml_file.stem)
        saved = extract_pdfs(str(eml_file), file_out_dir)
        results[str(eml_file)] = saved

    total = sum(len(v) for v in results.values())
    print(f"\nDone. Extracted {total} PDF(s) from {len(eml_files)} file(s).")
    return results


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage:")
        print("  Single file:  python3 extract_pdf.py <file.eml> [output_dir]")
        print("  Batch (dir):  python3 extract_pdf.py --batch <input_dir> [output_dir]")
        sys.exit(1)

    if sys.argv[1] == "--batch":
        if len(sys.argv) < 3:
            print("Error: --batch requires an input directory.")
            print("Usage: python3 extract_pdf.py --batch <input_dir> [output_dir]")
            sys.exit(1)
        input_dir = sys.argv[2]
        output_dir = sys.argv[3] if len(sys.argv) > 3 else None
        extract_pdfs_batch(input_dir, output_dir)
    else:
        eml_path = sys.argv[1]
        output_dir = sys.argv[2] if len(sys.argv) > 2 else None
        extract_pdfs(eml_path, output_dir)
