#!/usr/bin/env python3
from __future__ import annotations

import argparse
import math
import os
import shutil
import subprocess
import sys
import tempfile
from io import BytesIO
from pathlib import Path
from typing import Literal

import cv2
import numpy as np
from PIL import Image

TARGET_MASTER_HEIGHT = 2739
DEFAULT_REMBG_MODEL = 'isnet-general-use'
REMBG_MODELS = [
    'isnet-general-use',
    'u2net',
    'u2netp',
    'silueta',
    'u2net_human_seg',
    'isnet-anime',
]
IPHONE_SPECS = [
    ('Compact', 1125, 2001, 858, 1827, 148, 204),
    ('Standard', 1170, 2532, 1096, 2334, 55, 234),
    ('Max', 1290, 2796, 1215, 2586, 58, 252),
]
APPLE_PRESETS = {
    'mac-menu-bar-icon': {
        'fit': 'visible-width',
        'visible_width': 20 / 22,
        'opaque': False,
        'outputs': [
            ('22pt@1x', 22, 22),
            ('22pt@2x', 44, 44),
            ('22pt@3x', 66, 66),
        ],
    },
    'mac-brand-mark-square': {
        'fit': 'visible-width',
        'visible_width': 0.80,
        'opaque': False,
        'outputs': [
            ('44@1x', 44, 44),
            ('44@2x', 88, 88),
            ('44@3x', 132, 132),
        ],
    },
    'apple-toolbar-symbol': {
        'fit': 'visible-width',
        'visible_width': 0.82,
        'opaque': False,
        'outputs': [
            ('16', 16, 16),
            ('32', 32, 32),
            ('48', 48, 48),
        ],
    },
    'apple-app-icon-source': {
        'fit': 'contain',
        'margin': 0.12,
        'opaque': True,
        'outputs': [('1024', 1024, 1024)],
    },
    'visionos-app-icon-source': {
        'fit': 'contain',
        'margin': 0.14,
        'opaque': True,
        'outputs': [('1024', 1024, 1024)],
    },
    'watchos-app-icon-source': {
        'fit': 'contain',
        'margin': 0.14,
        'opaque': True,
        'outputs': [('1088', 1088, 1088)],
    },
    'tvos-app-icon-source': {
        'fit': 'contain',
        'margin': 0.16,
        'opaque': True,
        'outputs': [('800x480', 800, 480)],
    },
    'mac-app-iconset': {
        'fit': 'contain',
        'margin': 0.12,
        'opaque': True,
        'outputs': [
            ('16x16@1x', 16, 16),
            ('16x16@2x', 32, 32),
            ('32x32@1x', 32, 32),
            ('32x32@2x', 64, 64),
            ('128x128@1x', 128, 128),
            ('128x128@2x', 256, 256),
            ('256x256@1x', 256, 256),
            ('256x256@2x', 512, 512),
            ('512x512@1x', 512, 512),
            ('512x512@2x', 1024, 1024),
        ],
    },
    'ios-ipados-iconset': {
        'fit': 'contain',
        'margin': 0.12,
        'opaque': True,
        'outputs': [
            ('notification-20@1x', 20, 20),
            ('notification-20@2x', 40, 40),
            ('notification-20@3x', 60, 60),
            ('settings-29@1x', 29, 29),
            ('settings-29@2x', 58, 58),
            ('settings-29@3x', 87, 87),
            ('spotlight-40@1x', 40, 40),
            ('spotlight-40@2x', 80, 80),
            ('spotlight-40@3x', 120, 120),
            ('iphone-app-60@2x', 120, 120),
            ('iphone-app-60@3x', 180, 180),
            ('ipad-app-76@1x', 76, 76),
            ('ipad-app-76@2x', 152, 152),
            ('ipad-pro-app-83.5@2x', 167, 167),
            ('app-store-1024', 1024, 1024),
        ],
    },
    'watchos-iconset': {
        'fit': 'contain',
        'margin': 0.14,
        'opaque': True,
        'outputs': [
            ('home-long-look-38mm', 80, 80),
            ('long-look-42mm', 88, 88),
            ('short-look-38mm', 172, 172),
            ('short-look-42mm', 196, 196),
            ('notification-center-38mm', 48, 48),
            ('notification-center-42mm', 55, 55),
            ('companion-settings@2x', 58, 58),
            ('companion-settings@3x', 87, 87),
        ],
    },
    'imessage-iconset': {
        'fit': 'contain',
        'margin': 0.10,
        'opaque': True,
        'outputs': [
            ('messages-app-store', 1024, 768),
            ('drawer-iphone@2x', 120, 90),
            ('drawer-iphone@3x', 180, 135),
            ('drawer-ipad@2x', 134, 100),
            ('drawer-ipad-pro@2x', 148, 110),
            ('breadcrumb@2x', 54, 40),
            ('breadcrumb@3x', 81, 60),
            ('management-bubble@2x', 64, 48),
            ('management-bubble@3x', 96, 72),
        ],
    },
    'mac-app-store-screenshots': {
        'fit': 'contain',
        'margin': 0.08,
        'opaque': True,
        'outputs': [
            ('1280x800', 1280, 800),
            ('1440x900', 1440, 900),
            ('2560x1600', 2560, 1600),
            ('2880x1800', 2880, 1800),
        ],
    },
    'iphone-store-screenshots': {
        'fit': 'contain',
        'margin': 0.06,
        'opaque': True,
        'outputs': [
            ('6.9-1260x2736-portrait', 1260, 2736),
            ('6.9-2736x1260-landscape', 2736, 1260),
            ('6.9-1290x2796-portrait', 1290, 2796),
            ('6.9-2796x1290-landscape', 2796, 1290),
            ('6.9-1320x2868-portrait', 1320, 2868),
            ('6.9-2868x1320-landscape', 2868, 1320),
            ('6.5-1284x2778-portrait', 1284, 2778),
            ('6.5-2778x1284-landscape', 2778, 1284),
            ('6.5-1242x2688-portrait', 1242, 2688),
            ('6.5-2688x1242-landscape', 2688, 1242),
            ('6.3-1179x2556-portrait', 1179, 2556),
            ('6.3-2556x1179-landscape', 2556, 1179),
            ('6.3-1206x2622-portrait', 1206, 2622),
            ('6.3-2622x1206-landscape', 2622, 1206),
            ('6.1-1170x2532-portrait', 1170, 2532),
            ('6.1-2532x1170-landscape', 2532, 1170),
            ('6.1-1125x2436-portrait', 1125, 2436),
            ('6.1-2436x1125-landscape', 2436, 1125),
            ('6.1-1080x2340-portrait', 1080, 2340),
            ('6.1-2340x1080-landscape', 2340, 1080),
            ('5.5-1242x2208-portrait', 1242, 2208),
            ('5.5-2208x1242-landscape', 2208, 1242),
            ('4.7-750x1334-portrait', 750, 1334),
            ('4.7-1334x750-landscape', 1334, 750),
            ('4-640x1096-portrait-no-status', 640, 1096),
            ('4-640x1136-portrait-status', 640, 1136),
            ('4-1136x600-landscape-no-status', 1136, 600),
            ('4-1136x640-landscape-status', 1136, 640),
            ('3.5-640x920-portrait-no-status', 640, 920),
            ('3.5-640x960-portrait-status', 640, 960),
            ('3.5-960x600-landscape-no-status', 960, 600),
            ('3.5-960x640-landscape-status', 960, 640),
        ],
    },
    'ipad-store-screenshots': {
        'fit': 'contain',
        'margin': 0.06,
        'opaque': True,
        'outputs': [
            ('13-2064x2752-portrait', 2064, 2752),
            ('13-2752x2064-landscape', 2752, 2064),
            ('13-2048x2732-portrait', 2048, 2732),
            ('13-2732x2048-landscape', 2732, 2048),
            ('12.9-2048x2732-portrait', 2048, 2732),
            ('12.9-2732x2048-landscape', 2732, 2048),
            ('11-1488x2266-portrait', 1488, 2266),
            ('11-2266x1488-landscape', 2266, 1488),
            ('11-1668x2420-portrait', 1668, 2420),
            ('11-2420x1668-landscape', 2420, 1668),
            ('11-1668x2388-portrait', 1668, 2388),
            ('11-2388x1668-landscape', 2388, 1668),
            ('11-1640x2360-portrait', 1640, 2360),
            ('11-2360x1640-landscape', 2360, 1640),
            ('10.5-1668x2224-portrait', 1668, 2224),
            ('10.5-2224x1668-landscape', 2224, 1668),
            ('9.7-1536x2008-portrait-no-status', 1536, 2008),
            ('9.7-1536x2048-portrait-status', 1536, 2048),
            ('9.7-2048x1496-landscape-no-status', 2048, 1496),
            ('9.7-2048x1536-landscape-status', 2048, 1536),
            ('9.7-768x1004-portrait-no-status', 768, 1004),
            ('9.7-768x1024-portrait-status', 768, 1024),
            ('9.7-1024x748-landscape-no-status', 1024, 748),
            ('9.7-1024x768-landscape-status', 1024, 768),
        ],
    },
    'apple-tv-store-screenshots': {
        'fit': 'cover',
        'margin': 0.00,
        'opaque': True,
        'outputs': [('1920x1080', 1920, 1080), ('3840x2160', 3840, 2160)],
    },
    'visionos-store-screenshot': {
        'fit': 'cover',
        'margin': 0.00,
        'opaque': True,
        'outputs': [('3840x2160', 3840, 2160)],
    },
    'watch-store-screenshots': {
        'fit': 'contain',
        'margin': 0.04,
        'opaque': True,
        'outputs': [
            ('ultra3-422x514', 422, 514),
            ('ultra2-410x502', 410, 502),
            ('series11-416x496', 416, 496),
            ('series9-396x484', 396, 484),
            ('series6-368x448', 368, 448),
            ('series3-312x390', 312, 390),
        ],
    },
}


def find_upscayl() -> tuple[Path, Path] | None:
    env_bin = os.environ.get('UPSCALE_BIN')
    env_models = os.environ.get('UPSCALE_MODELS')
    if env_bin and env_models:
        bin_path = Path(env_bin).expanduser().resolve()
        model_path = Path(env_models).expanduser().resolve()
        if bin_path.exists() and model_path.exists():
            return bin_path, model_path

    which_bin = shutil.which('upscayl-bin')
    if which_bin:
        bin_path = Path(which_bin).resolve()
        model_path = bin_path.parent.parent / 'models'
        if model_path.exists():
            return bin_path, model_path

    common_bins = [
        Path('/Applications/Upscayl.app/Contents/Resources/bin/upscayl-bin'),
        Path.home() / 'Applications/Upscayl.app/Contents/Resources/bin/upscayl-bin',
    ]
    for bin_path in common_bins:
        model_path = bin_path.parent.parent / 'models'
        if bin_path.exists() and model_path.exists():
            return bin_path, model_path

    return None


def alpha_bounds(alpha: np.ndarray, threshold: int = 6) -> tuple[int, int, int, int] | None:
    ys, xs = np.where(alpha > threshold)
    if xs.size == 0 or ys.size == 0:
        return None
    return xs.min(), ys.min(), xs.max() + 1, ys.max() + 1


def crop_to_alpha(image: Image.Image, pad: int = 24) -> Image.Image:
    rgba = np.array(image.convert('RGBA'))
    alpha = rgba[..., 3]
    bounds = alpha_bounds(alpha)
    if bounds is None:
        return Image.fromarray(rgba, 'RGBA')

    h, w = alpha.shape[:2]
    left, top, right, bottom = bounds
    left = max(0, left - pad)
    top = max(0, top - pad)
    right = min(w, right + pad)
    bottom = min(h, bottom + pad)
    return Image.fromarray(rgba, 'RGBA').crop((left, top, right, bottom))


def alpha_quality(image: Image.Image) -> tuple[bool, str]:
    rgba = np.array(image.convert('RGBA'))
    alpha = rgba[..., 3]
    total = alpha.size
    visible = int(np.count_nonzero(alpha > 8))
    transparent = int(np.count_nonzero(alpha < 8))
    partial = int(np.count_nonzero((alpha > 8) & (alpha < 248)))

    if visible == 0:
        return False, 'empty alpha'

    visible_ratio = visible / total
    transparent_ratio = transparent / total
    partial_ratio = partial / total

    if visible_ratio < 0.003:
        return False, f'alpha subject too small ({visible_ratio:.3%})'
    if visible_ratio > 0.985:
        return False, f'alpha subject too large ({visible_ratio:.3%})'
    if transparent_ratio < 0.01:
        return False, f'almost no transparent background ({transparent_ratio:.3%})'

    bounds = alpha_bounds(alpha)
    if bounds is None:
        return False, 'no alpha bounds'

    left, top, right, bottom = bounds
    bbox_area = (right - left) * (bottom - top)
    bbox_ratio = bbox_area / total
    if bbox_ratio < 0.004:
        return False, f'alpha bounds too small ({bbox_ratio:.3%})'

    if partial_ratio < 0.0002 and visible_ratio < 0.05:
        return False, 'mask looks too hard-edged and tiny'

    return True, (
        f'visible={visible_ratio:.1%}, transparent={transparent_ratio:.1%}, '
        f'partial={partial_ratio:.1%}'
    )


def checkerboard_preview(image: Image.Image, tile: int = 32) -> Image.Image:
    rgba = image.convert('RGBA')
    w, h = rgba.size
    yy, xx = np.indices((h, w))
    checks = ((xx // tile + yy // tile) % 2).astype(np.uint8)
    board = np.where(checks[..., None] == 0, 230, 190).astype(np.uint8)
    board = np.repeat(board, 3, axis=2)
    bg = Image.fromarray(board, 'RGB').convert('RGBA')
    bg.alpha_composite(rgba)
    return bg


def write_debug_outputs(image: Image.Image, output_dir: Path, basename: str, method: str) -> list[Path]:
    output_dir.mkdir(parents=True, exist_ok=True)
    rgba = image.convert('RGBA')
    alpha = rgba.getchannel('A')
    mask_path = output_dir / f'{basename}{method}AlphaMask.png'
    preview_path = output_dir / f'{basename}{method}CheckerPreview.png'
    alpha.save(mask_path)
    checkerboard_preview(rgba).save(preview_path)
    return [mask_path, preview_path]


def extract_subject_grabcut(image: Image.Image) -> Image.Image:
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
    return crop_to_alpha(Image.fromarray(rgba, 'RGBA'))


def extract_subject_rembg(image: Image.Image, model: str) -> Image.Image:
    try:
        from rembg import new_session, remove
    except ImportError as exc:
        raise RuntimeError(
            'rembg is not installed. Run with --with "rembg[cpu]" or use --provider grabcut.'
        ) from exc

    source = image.convert('RGBA')
    input_bytes = BytesIO()
    source.save(input_bytes, format='PNG')
    session = new_session(model)
    output_bytes = remove(
        input_bytes.getvalue(),
        session=session,
        alpha_matting=True,
        alpha_matting_foreground_threshold=240,
        alpha_matting_background_threshold=10,
        alpha_matting_erode_size=10,
    )
    return Image.open(BytesIO(output_bytes)).convert('RGBA')


def extract_subject(
    image: Image.Image,
    provider: Literal['auto', 'rembg', 'grabcut'],
    rembg_model: str,
) -> tuple[Image.Image, str]:
    errors = []

    if provider in {'auto', 'rembg'}:
        try:
            rembg_image = extract_subject_rembg(image, rembg_model)
            ok, reason = alpha_quality(rembg_image)
            if ok:
                return crop_to_alpha(rembg_image), f'rembg:{rembg_model} ({reason})'
            errors.append(f'rembg:{rembg_model} rejected: {reason}')
            if provider == 'rembg':
                raise RuntimeError(errors[-1])
        except Exception as exc:
            errors.append(f'rembg:{rembg_model} failed: {exc}')
            if provider == 'rembg':
                raise

    grabcut_image = extract_subject_grabcut(image)
    ok, reason = alpha_quality(grabcut_image)
    if not ok and provider == 'grabcut':
        raise RuntimeError(f'grabcut rejected: {reason}')
    method = f'grabcut ({reason})'
    if errors:
        method = f'{method}; fallback after ' + '; '.join(errors)
    return grabcut_image, method


def upscale_master(image: Image.Image) -> Image.Image:
    if image.height >= TARGET_MASTER_HEIGHT:
        return image

    found = find_upscayl()
    if found is not None:
        upscale_bin, upscale_models = found
        with tempfile.TemporaryDirectory() as tmp_dir:
            tmp_dir = Path(tmp_dir)
            src = tmp_dir / 'subject.png'
            out = tmp_dir / 'subject-upscaled.png'
            image.save(src)
            scale = max(2, min(4, math.ceil(TARGET_MASTER_HEIGHT / image.height)))
            subprocess.run([
                str(upscale_bin), '-i', str(src), '-o', str(out),
                '-m', str(upscale_models), '-n', 'high-fidelity-4x',
                '-z', '4', '-s', str(scale), '-f', 'png',
            ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            return Image.open(out).convert('RGBA')

    scale = TARGET_MASTER_HEIGHT / image.height
    width = int(round(image.width * scale))
    return image.resize((width, TARGET_MASTER_HEIGHT), Image.Resampling.LANCZOS)


def write_generic(master: Image.Image, output_dir: Path, basename: str) -> Path:
    output_dir.mkdir(parents=True, exist_ok=True)
    out = output_dir / f'{basename}Transparent.png'
    master.save(out)
    return out


def fit_subject_to_canvas(
    subject: Image.Image,
    canvas_size: tuple[int, int],
    *,
    fit: str,
    margin: float,
    visible_width: float | None,
    opaque: bool,
    background: tuple[int, int, int, int],
) -> tuple[Image.Image, Image.Image]:
    rgba = subject.convert('RGBA')
    bounds = alpha_bounds(np.array(rgba)[..., 3])
    if bounds is None:
        raise RuntimeError('Cannot fit asset because the subject has no alpha bounds.')

    left, top, right, bottom = bounds
    glyph = rgba.crop((left, top, right, bottom))
    canvas_w, canvas_h = canvas_size
    glyph_w, glyph_h = glyph.size

    if fit == 'visible-width' and visible_width is not None:
        scale = (canvas_w * visible_width) / glyph_w
        if glyph_h * scale > canvas_h * 0.98:
            scale = (canvas_h * 0.98) / glyph_h
    elif fit == 'cover':
        scale = max(canvas_w / glyph_w, canvas_h / glyph_h)
    else:
        safe_w = canvas_w * (1 - margin * 2)
        safe_h = canvas_h * (1 - margin * 2)
        scale = min(safe_w / glyph_w, safe_h / glyph_h)

    new_size = (max(1, round(glyph_w * scale)), max(1, round(glyph_h * scale)))
    resized = glyph.resize(new_size, Image.Resampling.LANCZOS)
    transparent_canvas = Image.new('RGBA', canvas_size, (0, 0, 0, 0))
    transparent_canvas.alpha_composite(
        resized,
        ((canvas_w - new_size[0]) // 2, (canvas_h - new_size[1]) // 2),
    )
    if opaque:
        canvas = Image.new('RGBA', canvas_size, background)
        canvas.alpha_composite(transparent_canvas)
        return canvas.convert('RGB').convert('RGBA'), transparent_canvas
    return transparent_canvas, transparent_canvas


def asset_report(image: Image.Image, path: Path) -> str:
    rgba = image.convert('RGBA')
    alpha = np.array(rgba)[..., 3]
    bounds = alpha_bounds(alpha)
    if bounds is None:
        return f'{path.name}: empty alpha'
    left, top, right, bottom = bounds
    width, height = rgba.size
    margins = tuple(int(value) for value in (left, top, width - right, height - bottom))
    visible = tuple(int(value) for value in (right - left, bottom - top))
    pct = tuple(
        round(value / (width if index in {0, 2} else height) * 100, 2)
        for index, value in enumerate(margins)
    )
    return (
        f'{path.name}: canvas={width}x{height}, visible={visible[0]}x{visible[1]}, '
        f'margins_px={margins}, margins_pct={pct}'
    )


def write_apple_preset(
    master: Image.Image,
    output_dir: Path,
    basename: str,
    preset_name: str,
    background: tuple[int, int, int, int],
) -> list[Path]:
    preset = APPLE_PRESETS[preset_name]
    output_dir.mkdir(parents=True, exist_ok=True)
    written = []
    reports = []
    for suffix, width, height in preset['outputs']:
        image, report_image = fit_subject_to_canvas(
            master,
            (width, height),
            fit=preset.get('fit', 'contain'),
            margin=float(preset.get('margin', 0.12)),
            visible_width=preset.get('visible_width'),
            opaque=bool(preset.get('opaque', False)),
            background=background,
        )
        out = output_dir / f'{basename}-{preset_name}-{suffix}.png'
        image.save(out)
        written.append(out)
        reports.append(asset_report(report_image, out))

    report_path = output_dir / f'{basename}-{preset_name}-AssetReport.txt'
    report_path.write_text('\n'.join(reports) + '\n', encoding='utf-8')
    written.append(report_path)
    for line in reports:
        print(line, file=sys.stderr)
    return written


def write_iphone(master: Image.Image, output_dir: Path, basename: str) -> list[Path]:
    output_dir.mkdir(parents=True, exist_ok=True)
    written = []
    for suffix, cw, ch, pw, ph, x, y in IPHONE_SPECS:
        canvas = Image.new('RGBA', (cw, ch), (0, 0, 0, 0))
        person = master.resize((pw, ph), Image.Resampling.LANCZOS)
        canvas.alpha_composite(person, (x, y))
        out = output_dir / f'{basename}{suffix}@3x.png'
        canvas.save(out)
        written.append(out)
    return written


def main() -> None:
    parser = argparse.ArgumentParser(description='Extract a subject from one image and write transparent assets.')
    parser.add_argument('--input', required=True, help='Path to the input image')
    parser.add_argument('--output-dir', required=True, help='Directory for output assets')
    parser.add_argument('--basename', default='Subject', help='Base name for output files')
    parser.add_argument('--target', choices=['generic', 'iphone'], default='generic', help='Output target, default generic')
    parser.add_argument(
        '--preset',
        choices=sorted(APPLE_PRESETS.keys()),
        help='Apple-oriented output preset. Use this for menu bar icons, App Store screenshots, Spotlight/Settings icons, and platform icon sets.',
    )
    parser.add_argument(
        '--background',
        default='#FFFFFF',
        help='Background color for opaque presets, as #RRGGBB. Default #FFFFFF.',
    )
    parser.add_argument(
        '--also-generic',
        action='store_true',
        help='When using --preset, also write the generic transparent subject output.',
    )
    parser.add_argument(
        '--provider',
        choices=['auto', 'rembg', 'grabcut'],
        default='auto',
        help='Extraction provider. auto tries rembg first, then falls back to GrabCut.',
    )
    parser.add_argument(
        '--rembg-model',
        choices=REMBG_MODELS,
        default=DEFAULT_REMBG_MODEL,
        help=f'Local rembg model to use when provider is auto or rembg. Default: {DEFAULT_REMBG_MODEL}',
    )
    parser.add_argument('--debug', action='store_true', help='Write alpha mask and checkerboard preview files.')
    args = parser.parse_args()

    input_path = Path(args.input).expanduser().resolve()
    output_dir = Path(args.output_dir).expanduser().resolve()
    if not input_path.exists():
        raise SystemExit(f'Input not found: {input_path}')

    source = Image.open(input_path).convert('RGBA')
    subject, method = extract_subject(source, args.provider, args.rembg_model)
    master = upscale_master(subject)

    background_text = args.background.strip().lstrip('#')
    if len(background_text) != 6:
        raise SystemExit('--background must be a #RRGGBB color')
    background = tuple(int(background_text[i:i + 2], 16) for i in (0, 2, 4)) + (255,)

    outputs = []
    if args.preset:
        outputs.extend(write_apple_preset(master, output_dir, args.basename, args.preset, background))
        if args.also_generic:
            outputs.append(write_generic(master, output_dir, args.basename))
    else:
        outputs.append(write_generic(master, output_dir, args.basename))
    if args.target == 'iphone':
        outputs.extend(write_iphone(master, output_dir, args.basename))
    if args.debug:
        outputs.extend(write_debug_outputs(master, output_dir, args.basename, 'Debug'))

    print(f'Extraction method: {method}', file=sys.stderr)
    for path in outputs:
        print(path)


if __name__ == '__main__':
    main()
