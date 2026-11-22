#!/usr/bin/env python3
"""Render the brand lockup — vector house mark + Outfit wordmark — as a crisp PNG.

The old app-report/logo_with_text.png was a screen capture (1239 x 302): the
cover prints it 163.8 mm wide, so its pixels were stretched to roughly 190 dpi,
which is why it looked soft. This script recomposes the lockup from the real
sources instead:

    mark    app/public/logo-mark.svg          (vector, unchanged)
    type    Outfit 700 / 600, loaded from Google Fonts, matching .brand-name
            and .brand-sub in app/src/styles.css

and screenshots it at a high device scale factor. The white canvas is kept on
purpose: the build's clear_white() step turns it into transparency for the cream
cover, and the 4.10:1 canvas proportions are those of the old capture, so the
cover's fixed 40 mm height still prints it at the same 163.8 mm width.

    python scripts/make-logo.py                       # writes docs/app-report/logo_with_text.png
    python scripts/make-logo.py --scale 4 --out x.png # larger, elsewhere
    python scripts/make-logo.py --layout stacked \\
        --out docs/app-report/logo-with-text-stacked.png   # three-line gold subtitle
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MARK = ROOT / "app" / "public" / "logo-mark.svg"
DEFAULT_OUT = ROOT / "docs" / "app-report" / "logo_with_text.png"
SHOT = (Path.home() / ".dsh" / "skills" / "browser-screenshot-puppeteer"
        / "scripts" / "shot.js")

# The app draws the lockup at 28 px mark / 12.5 px name / 8 px sub with an 8 px
# gap. Everything below is that layout multiplied by BASE, so the proportions
# stay exactly those of the running app.
BASE = 12.8


def lockup_html(mark_svg: str, layout: str = "wide") -> str:
    # "stacked" reproduces the first, narrower composition in which the gold
    # line breaks over three lines (PRIVATE / HOUSING / GUIDE).
    stacked = layout == "stacked"
    width = "1280px" if stacked else "max-content"
    wordmark_width = "100%" if stacked else "max-content"
    wrap = "normal" if stacked else "nowrap"

    mark = re.sub(r"<\?xml[^>]*\?>", "", mark_svg).strip()
    # Drop the svg's own width/height so CSS governs its size.
    mark = re.sub(r'(<svg[^>]*?)\s(?:width|height)="[^"]*"', r"\1", mark, count=2)
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Outfit:wght@600;700&display=swap" rel="stylesheet">
<style>
  html, body {{ margin: 0; padding: 0; background: #fff; }}
  #logo {{ display: inline-flex; align-items: center; gap: {8 * BASE:g}px;
           width: {width}; }}
  #logo svg {{ display: block; flex: 0 0 auto;
               width: {28 * BASE:g}px; height: {28 * BASE:g}px; }}
  .wordmark {{ display: flex; flex-direction: column; width: {wordmark_width}; }}
  .name {{ display: block; font-family: Outfit, sans-serif; font-weight: 700;
           font-size: {12.5 * BASE:g}px; line-height: 1.06;
           letter-spacing: -0.01em; color: #121b17; white-space: nowrap; }}
  .sub {{ display: block; font-family: Outfit, sans-serif; font-weight: 600;
          font-size: {8 * BASE:g}px; line-height: 1.2;
          letter-spacing: 0.13em; margin-right: -0.13em;   /* trim the last kern */
          text-transform: uppercase; color: #8a6a1f; white-space: {wrap}; }}
</style></head>
<body>
<div id="logo">
  {mark}
  <div class="wordmark">
    <span class="name">Hong Kong</span>
    <span class="sub">Private housing guide</span>
  </div>
</div>
</body></html>
"""


def pad_to_aspect(path: Path, aspect: float) -> None:
    """Give the tight render the canvas proportions of the previous asset.

    The cover fixes the logo's height (40 mm) rather than its width, so the
    canvas aspect ratio decides how wide it prints. The old screen capture was
    1239 x 302 (4.10:1) with white bands above and below the lockup; matching
    that keeps the cover's proportions unchanged while the artwork itself is
    now sharp.
    """
    import pymupdf  # noqa: PLC0415

    pix = pymupdf.Pixmap(str(path))
    width, height = pix.width, pix.height
    if width / height <= aspect:  # already as tall (or taller) than the target
        return
    canvas_height = round(width / aspect)
    doc = pymupdf.open()
    page = doc.new_page(width=width, height=canvas_height)  # 1 unit = 1 px at 72 dpi
    page.draw_rect(page.rect, color=None, fill=(1, 1, 1), overlay=False)
    top = (canvas_height - height) / 2
    page.insert_image(pymupdf.Rect(0, top, width, top + height), filename=str(path))
    page.get_pixmap(dpi=72).save(str(path))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--scale", type=float, default=2.0,
                        help="device scale factor (2 x 1960 px layout is ~1100 dpi at 40 mm tall)")
    parser.add_argument("--aspect", type=float, default=4.10,
                        help="canvas width:height; 4.10 keeps the previous cover size at 40 mm tall")
    parser.add_argument("--layout", choices=("wide", "stacked"), default="wide",
                        help="wide: one-line gold subtitle; stacked: three-line subtitle")
    args = parser.parse_args()

    if not MARK.is_file():
        raise SystemExit(f"missing mark: {MARK}")
    if not SHOT.is_file():
        raise SystemExit(f"missing screenshot helper: {SHOT}")

    workdir = Path(tempfile.mkdtemp(prefix="logo-"))
    html = workdir / "logo.html"
    html.write_text(lockup_html(MARK.read_text(encoding="utf-8"), args.layout),
                    encoding="utf-8")

    out = args.out.resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run([
        "node", str(SHOT), str(html), str(out),
        "--sel=#logo", "--width=3200", "--height=800",
        f"--scale={args.scale:g}", "--wait=#logo", "--json",
    ], check=True, cwd=workdir)

    pad_to_aspect(out, args.aspect)

    # Report the real pixel size and what that means at the cover's width.
    import pymupdf  # noqa: PLC0415  (only needed for the size check)

    pix = pymupdf.Pixmap(out)
    cover_height = 40  # mm, as the cover sets it
    dpi = pix.width / ((pix.width / pix.height * cover_height) / 25.4)
    print(f"\n{out}\n  {pix.width} x {pix.height} px  "
          f"({pix.width / pix.height:.3f}:1)  ~{dpi:.0f} dpi at {cover_height} mm tall")


if __name__ == "__main__":
    main()
