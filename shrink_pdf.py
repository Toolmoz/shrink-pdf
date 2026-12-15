"""Reduce local PDF files without overwriting an original or producing a larger copy."""
import argparse
from io import BytesIO
from pathlib import Path
import sys

from pypdf import PdfReader, PdfWriter
from pypdf.generic import IndirectObject


def shrink(data: bytes, quality: int | None = None) -> bytes:
    """Return the smaller of the original and the rewritten PDF."""
    if quality is not None and not 1 <= quality <= 95:
        raise ValueError("JPEG quality must be between 1 and 95.")
    reader = PdfReader(BytesIO(data))
    if reader.is_encrypted:
        raise ValueError("Encrypted PDFs are unsupported.")
    if not reader.pages:
        raise ValueError("This document has no pages.")
    if "/AcroForm" in reader.root_object or "/Perms" in reader.root_object:
        raise ValueError("Use a static, unsigned document without form fields.")

    writer = PdfWriter(clone_from=reader)
    visited = set()
    for page in writer.pages:
        if quality is not None:
            for image in page.images:
                ref = image.indirect_reference
                if not isinstance(ref, IndirectObject) or ref.idnum in visited:
                    continue
                visited.add(ref.idnum)
                obj = ref.get_object()
                # Leave transparency, colour profiles and non-JPEG diagrams intact.
                if (obj.get("/Filter") != "/DCTDecode"
                        or obj.get("/ColorSpace") != "/DeviceRGB"
                        or any(key in obj for key in ("/SMask", "/Mask", "/Decode", "/DecodeParms"))
                        or image.image is None or image.image.mode != "RGB"):
                    continue
                trial = BytesIO()
                image.image.save(trial, "JPEG", quality=quality, optimize=True)
                if trial.tell() < len(image.data):
                    image.replace(image.image, quality=quality, optimize=True)
        page.compress_content_streams()
    writer.compress_identical_objects(remove_duplicates=True, remove_unreferenced=True)
    output = BytesIO()
    writer.write(output)
    if output.tell() >= len(data):
        return data
    output.seek(0)
    if len(PdfReader(output).pages) != len(reader.pages):
        raise ValueError("Page count changed during conversion.")
    return output.getvalue()


def process(source: Path, destination: Path, quality=None):
    if destination.suffix.lower() != ".pdf":
        raise ValueError("Choose a .pdf output file.")
    raw = source.read_bytes()
    result = shrink(raw, quality)
    with destination.open("xb") as output:
        output.write(result)
    return len(raw), len(result)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("destination", type=Path)
    parser.add_argument("--jpeg-quality", type=int, help="Opt into lossy RGB photo compression (1-95)")
    args = parser.parse_args()
    try:
        before, after = process(args.source, args.destination, args.jpeg_quality)
    except Exception as exc:
        sys.exit(f"Could not shrink PDF: {exc}")
    print(f"{before:,} -> {after:,} bytes ({1 - after / before:.1%} saved)")
    if before == after:
        print("Kept the original bytes because the rewrite was no smaller.")


if __name__ == "__main__":
    main()
