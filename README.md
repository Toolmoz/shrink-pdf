[![Toolmoz — Shrink PDF](docs/banner.svg)](https://toolmoz.com/categories/files/)

# Shrink PDF

[![Tests](https://github.com/Toolmoz/shrink-pdf/actions/workflows/test.yml/badge.svg)](https://github.com/Toolmoz/shrink-pdf/actions/workflows/test.yml) [![MIT licence](https://img.shields.io/badge/license-MIT-2852c8)](LICENSE) ![Python 3.12 to 3.14](https://img.shields.io/badge/python-3.12–3.14-166353)

Compress PDF content streams and remove duplicate objects. Optionally recompress RGB photos. Keep the original bytes if the rewrite is larger.

**[Download ZIP](https://github.com/Toolmoz/shrink-pdf/archive/refs/heads/main.zip)** · [Related tools on Toolmoz](https://toolmoz.com/categories/files/) · [Report a problem](https://github.com/Toolmoz/shrink-pdf/issues)

## Quick start

Use Python 3.12–3.14. Download and extract the ZIP, open a terminal in the project folder and use a virtual environment.

```sh
python -m venv .venv
# macOS or Linux
source .venv/bin/activate
# On Windows PowerShell use .\.venv\Scripts\Activate.ps1 instead
python -m pip install -r requirements.txt
python demo.py
```

The demo creates a new folder with sample files. To run against your own local files, replace the filenames below.

```sh
python shrink_pdf.py report.pdf compact.pdf
```

Run `python shrink_pdf.py --help` for options. Input files stay on your computer.

For a photo-heavy scan, opt into JPEG recompression. Start with a copy and check small text and faces at full zoom.

```sh
python shrink_pdf.py scan.pdf email.pdf --jpeg-quality 75
```

## How it works

1. Read the document and reject encrypted PDFs, empty documents and detected forms or permission dictionaries.
2. Compress page instructions and consolidate duplicate objects. The default path leaves image quality alone.
3. With `--jpeg-quality 1–95`, try smaller JPEGs for eligible RGB photos. Indexed colours, transparency masks and many specialised colour spaces are skipped.
4. Compare byte counts and check the page count of a smaller rewrite. If the rewrite would grow, the output gets the original bytes.

The destination must be new. Compression depends on the input. An optimised PDF may stay the same size. This utility rewrites PDF structure and can invalidate digital signatures. Do not use it on signed documents or as a redaction tool. It processes the entire file in memory.

## Use from Python

```python
from pathlib import Path
from shrink_pdf import shrink

data = Path("report.pdf").read_bytes()
compact = shrink(data)
print(len(data) - len(compact), "bytes saved")
```

See [pypdf's file size guide](https://pypdf.readthedocs.io/en/stable/user/file-size.html) for the techniques behind this project.

## Tests and contributions

Run `python -m unittest discover -v` after installing the dependencies. GitHub Actions tests three Python versions and runs the demo. For bug reports include the command or browser version, a small reproducible input, the expected output and what happened. Please use synthetic examples instead of personal files.

Code and examples are available under the [MIT licence](LICENSE). Built by [Toolmoz](https://toolmoz.com/) · [All projects](https://github.com/Toolmoz).
