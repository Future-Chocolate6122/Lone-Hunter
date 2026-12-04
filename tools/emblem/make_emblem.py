#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-or-later
"""Lone Hunter's emblem: a brushed rune after the Hunter's Mark, drawn here from scratch (no traced art), in gold
with blood that rises in it as the launcher is set up.

    make_emblem.py OUT_DIR [--preview FILE]

Writes into OUT_DIR (normally launcher/assets):
  emblem-bone.png   the rune in old gold (not set up yet)
  emblem-blood.png  the blood inside its golden rim (bbport_theme.emblem_fill raises it step by step)
  emblem.png        the finished emblem: blood with a golden rim
and with --icons the window and program icons (launcher/bloodborne.ico, launcher/bloodborne.png). Pillow only; a
fixed seed, so the same files every time.
"""
import math
import random
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter

W, H = 640, 1000          # the art's size (the launcher scales it)
SCALE = 3                 # drawn larger, then reduced: smooth edges
GOLD = [(84, 58, 20), (150, 112, 48), (214, 178, 104), (246, 226, 168)]
RIM_GOLD = [(120, 86, 34), (196, 156, 78), (240, 212, 142), (255, 240, 196)]
BLOOD = [(46, 2, 4), (112, 8, 12), (168, 18, 20), (214, 58, 48)]

# The strokes, in art pixels: (points, width, taper at start, taper at end). The tall stem with its leaf-like tip,
# the fork, the open diamond below and the hook on the right.
STROKES = [
    ([(320, 34), (316, 120), (324, 230), (316, 320), (323, 430), (317, 520), (325, 640), (318, 760), (324, 880),
      (321, 944)], 58, 0.1, 0.35),
    ([(318, 76), (330, 112), (324, 170)], 30, 0.3, 0.5),                        # the tip's leaf
    ([(322, 500), (262, 546), (196, 598), (132, 648), (80, 690)], 50, 1.0, 0.6),        # fork, left, to its point
    ([(76, 688), (118, 728), (166, 770), (216, 812)], 44, 0.7, 0.15),               # back in, open below
    ([(324, 488), (376, 496), (420, 520), (438, 560), (442, 650)], 40, 1.0, 0.15),  # the hook on the right
    ([(460, 516), (502, 570), (540, 628), (574, 676)], 46, 0.4, 0.65),              # right, out to its point
    ([(576, 676), (540, 714), (496, 756), (452, 798)], 42, 0.7, 0.15),              # back in, open below
    ([(322, 892), (302, 932), (292, 966)], 22, 0.9, 0.1),                           # the split at the foot
    ([(322, 892), (342, 934), (350, 964)], 20, 0.9, 0.1),
]
# Drips under the arms: (x, y, length, width).
DRIPS = [(112, 672, 70, 18), (178, 612, 96, 20), (244, 560, 56, 16), (152, 750, 62, 16), (514, 594, 88, 18),
         (552, 654, 50, 14), (498, 764, 80, 18), (440, 640, 66, 16), (336, 604, 46, 14), (306, 830, 52, 14)]


def along(points, step):
    """Points every `step` pixels along a polyline, with how far along (0..1) each is."""
    out, total = [], sum(math.dist(a, b) for a, b in zip(points, points[1:]))
    done = 0.0
    for a, b in zip(points, points[1:]):
        length = math.dist(a, b)
        n = max(1, int(length / step))
        for i in range(n):
            t = i / n
            out.append(((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t), (done + length * t) / total))
        done += length
    out.append((points[-1], 1.0))
    return out


def shape(rng):
    """The rune's alpha mask at SCALE: brushed strokes, ragged edges, drips."""
    size = (W * SCALE, H * SCALE)
    mask = Image.new('L', size, 0)
    draw = ImageDraw.Draw(mask)
    for points, width, start, end in STROKES:
        wobble = rng.uniform(0, math.tau)
        for (x, y), t in along(points, 1.5):
            # thick in the middle, tapering at both ends; the brush loads and runs dry
            ease = lambda u: u * u * (3 - 2 * u)
            taper = start + (1 - start) * ease(min(1.0, t / 0.16)) if t < 0.5 else \
                end + (1 - end) * ease(min(1.0, (1 - t) / 0.22))
            r = width / 2 * max(0.18, taper) * (0.86 + 0.14 * math.sin(t * 23 + wobble)) * rng.uniform(0.9, 1.08)
            dx, dy = rng.uniform(-1.2, 1.2), rng.uniform(-1.2, 1.2)
            draw.ellipse([(x + dx - r) * SCALE, (y + dy - r) * SCALE, (x + dx + r) * SCALE, (y + dy + r) * SCALE],
                         fill=255)
            if rng.random() < 0.08:  # a bristle that strays out of the stroke
                a = rng.uniform(0, math.tau)
                bx, by = x + math.cos(a) * r * 1.25, y + math.sin(a) * r * 1.25
                draw.line([(x * SCALE, y * SCALE), (bx * SCALE, by * SCALE)], fill=255, width=3 * SCALE)
            if rng.random() < 0.03:  # spatter beside the stroke
                a, d, s = rng.uniform(0, math.tau), r * rng.uniform(1.4, 2.4), rng.uniform(1.5, 4)
                sx, sy = x + math.cos(a) * d, y + math.sin(a) * d
                draw.ellipse([(sx - s) * SCALE, (sy - s) * SCALE, (sx + s) * SCALE, (sy + s) * SCALE], fill=255)
    for x, y, length, width in DRIPS:
        for i in range(int(length)):
            t = i / length
            r = width / 2 * (1 - t) ** 1.1 + 1.2
            draw.ellipse([(x - r) * SCALE, (y + i - r) * SCALE, (x + r) * SCALE, (y + i + r) * SCALE], fill=255)
        r = width * 0.26  # the drop at its end
        draw.ellipse([(x - r) * SCALE, (y + length - r) * SCALE, (x + r) * SCALE, (y + length + r) * SCALE], fill=255)
    # ragged edges: noise eats into the outline and adds specks
    noise = Image.effect_noise(size, 110).filter(ImageFilter.GaussianBlur(SCALE * 1.6))
    soft = mask.filter(ImageFilter.GaussianBlur(SCALE * 1.8))
    rough = ImageChops.add(soft, noise, 1, -110)  # noise around 128: the outline frays both ways
    return rough.point(lambda v: 255 if v > 128 else 0).filter(ImageFilter.GaussianBlur(SCALE * 0.5))


def gradient(colors, mask, rng, streak=0.35):
    """A metal or liquid fill: dark at the edges, light along the strokes' upper left, with grain."""
    size = mask.size
    inner = mask.filter(ImageFilter.MinFilter(9)).filter(ImageFilter.GaussianBlur(SCALE * 5))
    sheen = Image.linear_gradient('L').rotate(-35, expand=False).resize(size)
    grain = Image.effect_noise(size, 40).filter(ImageFilter.GaussianBlur(1))
    # dry-brush streaks: noise stretched along the stem
    streaks = Image.effect_noise((size[0] // 10, size[1] // 240), 60).resize(size, Image.BICUBIC)
    tone = ImageChops.add(ImageChops.multiply(inner, sheen), grain, 2, -20)
    tone = Image.blend(tone, ImageChops.add(tone, streaks, 1, -128), streak)
    lut = []
    for v in range(256):
        p = v / 255 * (len(colors) - 1)
        i = min(int(p), len(colors) - 2)
        f = p - i
        lut.append(tuple(round(colors[i][c] + (colors[i + 1][c] - colors[i][c]) * f) for c in range(3)))
    rgb = Image.merge('RGB', [tone.point([lut[v][c] for v in range(256)]) for c in range(3)])
    out = rgb.convert('RGBA')
    out.putalpha(mask)
    return out


def make(out_dir, icons=False):
    rng = random.Random(1845)  # fixed: the same emblem every time
    mask = shape(rng)
    rim = ImageChops.subtract(mask, mask.filter(ImageFilter.MinFilter(7 * SCALE // 2 * 2 + 1)))
    inner = ImageChops.subtract(mask, rim)
    bone = gradient(GOLD, mask, rng)
    blood = gradient(BLOOD, inner, rng, streak=0.1)
    gold_rim = gradient(RIM_GOLD, rim, rng)
    finished = blood.copy()
    finished.alpha_composite(gold_rim)
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    small = lambda image: image.resize((W, H), Image.LANCZOS)
    for name, image in (('emblem-bone.png', bone), ('emblem-blood.png', blood), ('emblem.png', finished)):
        small(image).save(out_dir / name, optimize=True)
    # Small sizes (the side bar, icons): the strokes thickened, else they vanish under 100 px.
    bold = mask.filter(ImageFilter.MaxFilter(13 * SCALE // 2 * 2 + 1))
    bold_rim = ImageChops.subtract(bold, bold.filter(ImageFilter.MinFilter(13 * SCALE // 2 * 2 + 1)))
    compact = gradient(BLOOD, ImageChops.subtract(bold, bold_rim), rng, streak=0.1)
    compact.alpha_composite(gradient(RIM_GOLD, bold_rim, rng))
    small(compact).save(out_dir / 'emblem-small.png', optimize=True)
    if icons:
        icon = small(compact)
        side = max(icon.size)
        square = Image.new('RGBA', (side, side), (0, 0, 0, 0))
        square.alpha_composite(icon, ((side - icon.width) // 2, 0))
        launcher = out_dir.parent
        square.resize((256, 256), Image.LANCZOS).save(launcher / 'bloodborne.png', optimize=True)
        square.save(launcher / 'bloodborne.ico', sizes=[(s, s) for s in (16, 20, 24, 32, 40, 48, 64, 96, 128, 256)])
    return bone, blood, finished


if __name__ == '__main__':
    make(sys.argv[1], icons='--icons' in sys.argv)
