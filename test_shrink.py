from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from PIL import Image
from pypdf import PdfReader, PdfWriter
from pypdf.generic import DecodedStreamObject, NameObject

from shrink_pdf import process, shrink


def sample(encrypted=False):
    document = PdfWriter()
    for _ in range(2):
        page = document.add_blank_page(width=250, height=250)
        stream = DecodedStreamObject()
        stream.set_data(b"0 0 100 50 re S\n" * 2000)
        page[NameObject("/Contents")] = document._add_object(stream)
    if encrypted:
        document.encrypt("sample")
    buffer = BytesIO()
    document.write(buffer)
    return buffer.getvalue()


class Tests(unittest.TestCase):
    def test_streams_preserve_drawing_instructions(self):
        data = sample()
        compact = shrink(data)
        self.assertLess(len(compact), len(data) // 2)
        pages = PdfReader(BytesIO(compact)).pages
        self.assertEqual(len(pages), 2)
        self.assertEqual(pages[1].get_contents().get_data(), b"0 0 100 50 re S\n" * 2000)

    def test_repeated_run_never_grows(self):
        data = shrink(sample())
        self.assertLessEqual(len(shrink(data)), len(data))

    def test_lossy_mode_reencodes_photos(self):
        raw = BytesIO()
        Image.effect_noise((384, 384), 80).convert("RGB").save(raw, "PDF", quality=95)
        original = raw.getvalue()
        smaller = shrink(original, quality=45)
        self.assertLess(len(smaller), len(original) * 0.85)
        self.assertEqual(PdfReader(BytesIO(smaller)).pages[0].images[0].image.size, (384, 384))

    def test_reject_invalid_quality_and_encryption(self):
        with self.assertRaises(ValueError):
            shrink(sample(), 0)
        with self.assertRaisesRegex(ValueError, "Encrypted"):
            shrink(sample(True))

    def test_no_overwrite(self):
        with TemporaryDirectory() as tmp:
            source = Path(tmp) / "sample.pdf"
            data = sample()
            source.write_bytes(data)
            with self.assertRaises(FileExistsError):
                process(source, source)
            self.assertEqual(source.read_bytes(), data)
