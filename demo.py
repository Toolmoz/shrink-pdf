"""Build a small sample using generated artwork. No downloads needed."""
from pathlib import Path
from tempfile import mkdtemp
from PIL import Image, ImageDraw
from shrink_pdf import process

folder = Path(mkdtemp(prefix="toolmoz-", dir="."))
art = Image.new("RGB", (1280, 800), "#bed5ff")
pen = ImageDraw.Draw(art)
pen.ellipse((802, 120, 1020, 338), fill="#ffbe5e")
pen.polygon([(0, 515), (410, 175), (1150, 800), (0, 800)], fill="#355ad3")
pen.polygon([(0, 800), (770, 355), (1280, 635), (1280, 800)], fill="#193263")
art.save(folder / "coast.png")
art.save(folder / "input.pdf", quality=100)
before, after = process(folder / "input.pdf", folder / "compact.pdf", quality=72)
print(f"{before:,} -> {after:,} bytes ({1 - after / before:.1%} saved)")
print("Demo files:", folder)
