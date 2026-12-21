"""Makes the Lone Hunter icon as .ico and .png from launcher/assets/logo.png (the round logo on a transparent
background, no tile behind it). Needs Pillow.
usage: make_icon.py launcher/bloodborne.ico launcher/bloodborne.png"""
import sys
from pathlib import Path

from PIL import Image, ImageFilter

LOGO = Path(__file__).resolve().parents[2] / 'launcher' / 'assets' / 'logo.png'
SIZES = (16, 20, 24, 32, 40, 48, 64, 96, 128, 256)  # what Windows asks for at 100-200 % scaling


def icon(size):
    """The logo scaled to the whole square, sharpened at the smallest sizes, where every pixel counts."""
    logo = Image.open(LOGO).convert('RGBA').resize((size, size), Image.LANCZOS)
    if size <= 48:
        logo = logo.filter(ImageFilter.UnsharpMask(radius=0.6, percent=70, threshold=1))
    return logo


images = [icon(size) for size in SIZES]
images[-1].save(sys.argv[1], sizes=[(s, s) for s in SIZES], append_images=images[:-1])
icon(256).save(sys.argv[2])
