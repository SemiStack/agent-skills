#!/usr/bin/env python3
from __future__ import annotations

import argparse
import math
import subprocess
import tempfile
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

UPSCALE_BIN = Path('/Applications/Upscayl.app/Contents/Resources/bin/upscayl-bin')
UPSCALE_MODELS = Path('/Applications/Upscayl.app/Contents/Resources/models')
TARGET_MASTER_HEIGHT = 2739
OUTPUT_SPECS = [
    ('Compact', 1125, 2001, 858, 1827, 148, 204),
    ('Standard', 1170, 2532, 1096, 2334, 55, 234),
    ('Max', 1290, 2796, 1215, 2586, 58, 252),
]


def extract_subject(image: Image.Image) -> Image.Image:
    rgba = np.array(image.convert('RGBA'))
    rgb = rgba[..., :3]
    h, w = rgb.shape[:2]

    mask = np.full((h, w), cv2.GC_PR_BGD, dtype=np.uint8)
    border = max(12, min(h, w) // 30)
    mask[:border, :] = cv2.GC_BGD
    mask[-border:, :] = cv2.GC_BGD
    mask[:, :border] = cv2.GC_BGD
    mask[:, -border:] = cv2.GC_BGD

    white_dist = np.sqrt(np.sum((255 - rgb.astype(np.float32)) ** 2, axis=2))
    mask[white_dist < 10] = cv2.GC_BGD

    cx1, cy1, cx2, cy2 = int(w * 0.14), int(h * 0.10), int(w * 0.90), int(h * 0.98)
    center = np.zeros((h, w), dtype=bool)
    center[cy1:cy2, cx1:cx2] = True
    fg_seed = (white_dist > 34) & center
    mask[fg_seed] = cv2.GC_FGD

    bgd = np.zeros((1, 65), np.float64)
    fgd = np.zeros((1, 65), np.float64)
    cv2.grabCut(rgb, mask, None, bgd, fgd, 5, cv2.GC_INIT_WITH_MASK)
    fg_mask = np.where((mask == cv2.GC_FGD) | (mask == cv2.GC_PR_FGD), 255, 0).astype(np.uint8)

    num_labels, labels, stats, _ = cv2.connectedComponentsWithStats(fg_mask, connectivity=8)
    if num_labels > 1:
        areas = stats[:, cv2.CC_STAT_AREA]
        best = 1 + np.argmax(areas[1:])
        fg_mask = np.where(labels == best, 255, 0).astype(np.uint8)

    fg_mask = cv2.medianBlur(fg_mask, 5)
    fg_mask = cv2.GaussianBlur(fg_mask, (0, 0), 1.2)
    eroded = cv2.erode(fg_mask, np.ones((3, 3), np.uint8), iterations=1)
    alpha = cv2.addWeighted(eroded, 0.72, fg_mask, 0.28, 0)
    alpha = cv2.GaussianBlur(alpha, (0, 0), 0.9)

    rgba[..., 3] = alpha
    out = Image.fromarray(rgba, 'RGBA')

    ys, xs = np.where(alpha > 6)
    left, top, right, bottom = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
    pad = 24
    left = max(0, left - pad)
    top = max(0, top - pad)
    right = min(w, right + pad)
    bottom = min(h, bottom + pad)
    return out.crop((left, top, right, bottom))


def upscale_master(image: Image.Image) -> Image.Image:
    if image.height >= TARGET_MASTER_HEIGHT:
        return image

    if UPSCALE_BIN.exists() and UPSCALE_MODELS.exists():
        with tempfile.TemporaryDirectory() as tmp_dir:
            tmp_dir = Path(tmp_dir)
            src = tmp_dir / 'subject.png'
            out = tmp_dir / 'subject-upscaled.png'
            image.save(src)
            scale = max(2, min(4, math.ceil(TARGET_MASTER_HEIGHT / image.height)))
            subprocess.run([
                str(UPSCALE_BIN),
                '-i', str(src),
                '-o', str(out),
                '-m', str(UPSCALE_MODELS),
                '-n', 'high-fidelity-4x',
                '-z', '4',
                '-s', str(scale),
                '-f', 'png',
            ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            return Image.open(out).convert('RGBA')

    scale = TARGET_MASTER_HEIGHT / image.height
    width = int(round(image.width * scale))
    return image.resize((width, TARGET_MASTER_HEIGHT), Image.Resampling.LANCZOS)


def write_outputs(master: Image.Image, output_dir: Path, basename: str) -> list[Path]:
    output_dir.mkdir(parents=True, exist_ok=True)
    written = []
    for suffix, cw, ch, pw, ph, x, y in OUTPUT_SPECS:
        canvas = Image.new('RGBA', (cw, ch), (0, 0, 0, 0))
        person = master.resize((pw, ph), Image.Resampling.LANCZOS)
        canvas.alpha_composite(person, (x, y))
        out = output_dir / f'{basename}{suffix}@3x.png'
        canvas.save(out)
        written.append(out)
    return written


def main() -> None:
    parser = argparse.ArgumentParser(description='Generate iPhone-ready transparent PNG assets from one image.')
    parser.add_argument('--input', required=True, help='Path to the input image')
    parser.add_argument('--output-dir', required=True, help='Directory for final PNG assets')
    parser.add_argument('--basename', default='HeroPerson', help='Base name for output files')
    args = parser.parse_args()

    input_path = Path(args.input).expanduser().resolve()
    output_dir = Path(args.output_dir).expanduser().resolve()
    if not input_path.exists():
        raise SystemExit(f'Input not found: {input_path}')

    source = Image.open(input_path).convert('RGBA')
    subject = extract_subject(source)
    master = upscale_master(subject)
    written = write_outputs(master, output_dir, args.basename)
    for path in written:
        print(path)


if __name__ == '__main__':
    main()
