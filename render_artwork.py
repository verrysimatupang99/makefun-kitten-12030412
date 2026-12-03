#!/usr/bin/env python3
"""Development renderer for the shipped kitten artwork.

This tool performs the local finishing pass on the AI-generated source image:
composition crop, gentle rotation, warm photographic colour finishing, a soft
vignette, and JPEG export.  The competition entrypoint ships and copies the
finished artifact so the offline judging run remains dependency-free.
"""

from __future__ import annotations

import argparse
import math
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter

SIZE = 1024


def gamma_lut(gamma: float, offset: float = 0.0) -> list[int]:
    return [
        max(0, min(255, round(255 * ((x / 255) ** gamma) + offset)))
        for x in range(256)
    ]


def warm_grade(im: Image.Image, red_gamma: float, green_gamma: float, blue_gamma: float) -> Image.Image:
    r, g, b = im.split()
    r = r.point(gamma_lut(red_gamma, 1.2))
    g = g.point(gamma_lut(green_gamma, 0.4))
    b = b.point(gamma_lut(blue_gamma, -0.8))
    return Image.merge("RGB", (r, g, b))


def crop_resize(im: Image.Image, keep: float, dx: float, dy: float) -> Image.Image:
    side = round(SIZE * keep)
    cx = SIZE / 2 + dx
    cy = SIZE / 2 + dy
    left = round(cx - side / 2)
    top = round(cy - side / 2)
    left = max(0, min(SIZE - side, left))
    top = max(0, min(SIZE - side, top))
    return im.crop((left, top, left + side, top + side)).resize(
        (SIZE, SIZE), Image.Resampling.LANCZOS
    )


def vignette_mask(size: int, strength: float, center_x: float, center_y: float) -> Image.Image:
    small = 160
    mask = Image.new("L", (small, small))
    px = mask.load()
    assert px is not None
    for y in range(small):
        ny = y / (small - 1)
        for x in range(small):
            nx = x / (small - 1)
            dist = math.hypot((nx - center_x) * 1.08, ny - center_y)
            t = max(0.0, min(1.0, (dist - 0.52) / 0.43))
            smooth = t * t * (3 - 2 * t)
            px[x, y] = round(255 * strength * smooth)
    return mask.resize((size, size), Image.Resampling.BICUBIC)


def scaled_mask(mask: Image.Image, strength: float) -> Image.Image:
    return mask.point([round(x * strength) for x in range(256)])


def eye_pop(im: Image.Image, strength: float) -> Image.Image:
    if not strength:
        return im
    mask = Image.new("L", (SIZE, SIZE), 0)
    draw = ImageDraw.Draw(mask)
    draw.ellipse((365, 462, 475, 550), fill=255)
    draw.ellipse((609, 462, 716, 548), fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(radius=5))
    enhanced = ImageEnhance.Color(im).enhance(1.16)
    enhanced = ImageEnhance.Contrast(enhanced).enhance(1.08)
    enhanced = ImageEnhance.Brightness(enhanced).enhance(1.035)
    return Image.composite(enhanced, im, scaled_mask(mask, strength))


def soften_highlights(im: Image.Image, amount: float) -> Image.Image:
    if not amount:
        return im
    lut = []
    for x in range(256):
        excess = max(0, x - 198)
        lut.append(max(0, min(255, round(x - amount * excess * excess / 57))))
    channels = [channel.point(lut) for channel in im.split()]
    return Image.merge("RGB", channels)


def temper_hot_highlights(im: Image.Image, strength: float) -> Image.Image:
    if not strength:
        return im
    hsv = im.convert("HSV")
    _, saturation, value = hsv.split()
    sat_mask = saturation.point([max(0, min(255, round((x - 150) * 2.4))) for x in range(256)])
    val_mask = value.point([max(0, min(255, round((x - 188) * 3.0))) for x in range(256)])
    mask = ImageChops.multiply(sat_mask, val_mask).filter(ImageFilter.GaussianBlur(radius=2))
    tempered = ImageEnhance.Color(im).enhance(0.74)
    return Image.composite(tempered, im, scaled_mask(mask, strength))


def finish(im: Image.Image, args: argparse.Namespace) -> Image.Image:
    if args.rotate:
        im = im.rotate(
            args.rotate,
            resample=Image.Resampling.BICUBIC,
            expand=False,
            fillcolor=(52, 65, 61),
        )
    im = crop_resize(im, args.keep, args.dx, args.dy)
    im = warm_grade(im, args.red_gamma, args.green_gamma, args.blue_gamma)
    im = ImageEnhance.Color(im).enhance(args.color)
    im = ImageEnhance.Contrast(im).enhance(args.contrast)
    im = soften_highlights(im, args.highlight_soften)
    im = temper_hot_highlights(im, args.hot_highlight_desat)
    im = eye_pop(im, args.eye_pop)
    if args.glow:
        soft = im.filter(ImageFilter.GaussianBlur(radius=14))
        soft = ImageEnhance.Brightness(soft).enhance(1.05)
        im = Image.blend(im, soft, args.glow)
    if args.vignette:
        dark = ImageEnhance.Brightness(im).enhance(0.68)
        mask = vignette_mask(SIZE, args.vignette, args.vignette_x, args.vignette_y)
        im = Image.composite(dark, im, mask)
    if args.sharpen:
        im = im.filter(
            ImageFilter.UnsharpMask(
                radius=args.sharpen_radius,
                percent=args.sharpen,
                threshold=3,
            )
        )
    return im


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", default="artwork-source.webp")
    parser.add_argument("--output", default="artwork.jpg")
    parser.add_argument("--rotate", type=float, default=1.2)
    parser.add_argument("--keep", type=float, default=0.92)
    parser.add_argument("--dx", type=float, default=0.0)
    parser.add_argument("--dy", type=float, default=-22.0)
    parser.add_argument("--red-gamma", type=float, default=0.992)
    parser.add_argument("--green-gamma", type=float, default=1.0)
    parser.add_argument("--blue-gamma", type=float, default=1.012)
    parser.add_argument("--color", type=float, default=1.025)
    parser.add_argument("--contrast", type=float, default=1.025)
    parser.add_argument("--highlight-soften", type=float, default=0.22)
    parser.add_argument("--hot-highlight-desat", type=float, default=0.25)
    parser.add_argument("--eye-pop", type=float, default=0.18)
    parser.add_argument("--glow", type=float, default=0.045)
    parser.add_argument("--vignette", type=float, default=0.11)
    parser.add_argument("--vignette-x", type=float, default=0.52)
    parser.add_argument("--vignette-y", type=float, default=0.48)
    parser.add_argument("--sharpen", type=int, default=22)
    parser.add_argument("--sharpen-radius", type=float, default=1.15)
    parser.add_argument("--quality", type=int, default=95)
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    im = Image.open(args.source).convert("RGB")
    if im.size != (SIZE, SIZE):
        im = im.resize((SIZE, SIZE), Image.Resampling.LANCZOS)
    im = finish(im, args)
    Path(args.output).parent.mkdir(parents=True, exist_ok=True)
    im.save(
        args.output,
        "JPEG",
        quality=args.quality,
        optimize=True,
        progressive=True,
        subsampling=0,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
