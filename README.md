# EML PDF Extractor

Extracts PDF attachments from `.eml` files. Supports single-file and batch (directory) modes.

## Requirements

- Python 3 (no third-party packages required — uses only the standard library)

## Usage

### Single file

```bash
python3 extract_pdf.py <file.eml> [output_dir]
```

PDFs are saved to `output_dir` if provided, otherwise alongside the `.eml` file.

**Example:**
```bash
python3 extract_pdf.py invoice.eml ./pdfs
```

---

### Batch mode

Process an entire directory of `.eml` files in one go:

```bash
python3 extract_pdf.py --batch <input_dir> [output_dir]
```

Each `.eml` file gets its own subdirectory named after the file (without the `.eml` extension). If `output_dir` is omitted, subdirectories are created alongside the source files.

**Example:**
```bash
python3 extract_pdf.py --batch ./emails ./extracted
```

Given `./emails/` containing `invoice.eml` and `receipt.eml`, this produces:

```
extracted/
  invoice/
    document.pdf
  receipt/
    receipt.pdf
```

---

## Notes

- If a PDF filename already exists in the output directory, a counter is appended (e.g. `document_1.pdf`) to avoid overwriting.
- Only parts with `Content-Disposition: attachment` are extracted.
