#!/usr/bin/env python3
"""Build DASHBOARD_REPORTv2.pdf.

The Markdown's front matter — logo, title, subtitle, QR, highlights, team table —
becomes the cover page; everything from "## Contents" onward is set by the
publish-markdown-pdf pipeline (pandoc -> Chromium -> pypdf) with a printed
contents page, running header and folios. The two PDFs are then merged, the
bookmark tree is rebuilt with the cover offset, and the metadata is written.

The finished file is also copied to app/public/report/ under a reader-friendly
name, which is what the home page's "View report" button opens.

    python scripts/build-v2-pdf.py                 # build docs/DASHBOARD_REPORTv2.pdf
    python scripts/build-v2-pdf.py --keep-temp     # keep intermediates for debugging
"""

from __future__ import annotations

import argparse
import html
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import pymupdf
from pypdf import PdfReader, PdfWriter

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
DOCS = ROOT / "docs"
SOURCE = DOCS / "DASHBOARD_REPORTv2.md"
OUTPUT = DOCS / "DASHBOARD_REPORTv2.pdf"
APP_REPORT = ROOT / "app" / "public" / "report" / "hong-kong-private-housing-guide.pdf"
SKILL = Path.home() / ".dsh" / "skills" / "publish-markdown-pdf"
MD2PDF = SKILL / "scripts" / "md2pdf.py"
PRINT = SKILL / "scripts" / "print.js"

ACCENT = "#034638"
GOLD = "#8a6a1f"
CREAM = "#f8f2ea"
INK = "#1c2622"
MUTED = "#6b746f"

A4 = (595.276, 841.89)  # points, for the page-size assertion


# ------------------------------------------------------------------ utilities


def fail(message: str) -> "NoReturn":
    raise SystemExit(f"build-v2-pdf: {message}")


def run(cmd: list[str], cwd: Path) -> str:
    result = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True,
                            encoding="utf-8", errors="replace")
    if result.returncode != 0:
        sys.stderr.write(result.stdout + "\n" + result.stderr + "\n")
        fail(f"command failed ({result.returncode}): {' '.join(str(c) for c in cmd)}")
    return result.stdout


def pandoc(markdown: str, workdir: Path) -> str:
    exe = shutil.which("pandoc")
    if not exe:
        fail("pandoc is not on PATH")
    source = workdir / "fragment.md"
    source.write_text(markdown, encoding="utf-8")
    return run([
        exe, str(source),
        # No tex_math_dollars: the prose is full of "HK$…" and a stray pair of
        # dollar signs would otherwise turn table cells into math and swallow rows.
        "-f", "markdown+lists_without_preceding_blankline+smart"
              "-tex_math_dollars+tex_math_single_backslash",
        "-t", "html5", "--wrap=none", "--no-highlight",
    ], cwd=workdir)


def absolutise(fragment: str, base: Path) -> str:
    def rewrite(match: re.Match[str]) -> str:
        src = match.group(2)
        if re.match(r"^[a-z]+:", src, re.I):
            return match.group(0)
        candidate = (base / src).resolve()
        if not candidate.exists():
            fail(f"image not found: {src}")
        return f'<img{match.group(1)}src="{candidate.as_uri()}"{match.group(3)}>'

    return re.sub(r'<img([^>]*?)src="([^"]+)"([^>]*?)>', rewrite, fragment, flags=re.I)


def clear_white(src: Path, out: Path, tolerance: int = 8) -> Path:
    """Turn a logo's solid white backing transparent so it sits on any stock."""
    doc = pymupdf.open(src)
    pix = doc[0].get_pixmap(alpha=False)
    n, width = pix.n, pix.width
    samples = pix.samples
    rgba = bytearray(width * pix.height * 4)
    for index in range(width * pix.height):
        base = index * n
        r, g, b = samples[base], samples[base + 1], samples[base + 2]
        alpha = 0 if (r >= 255 - tolerance and g >= 255 - tolerance and b >= 255 - tolerance) else 255
        rgba[index * 4:index * 4 + 4] = bytes((r, g, b, alpha))
    out_pix = pymupdf.Pixmap(pymupdf.csRGB, pix.width, pix.height, rgba, True)
    out_pix.save(out)
    return out


def escape_dollars(markdown: str) -> str:
    """Escape only the dollar signs that pandoc would read as TeX math.

    A "$" followed by a digit (HK$150,000) is plain currency; one followed by
    anything else, or a closing "$" that follows a digit, can open or close a
    math span. Code spans are left alone: pandoc keeps a backslash in them
    literally, so escaping there would print "\\$/ft²".
    """
    def escape(text: str) -> str:
        escaped = re.sub(r"(?<!\\)\$(?!\d)", r"\\$", text)
        return re.sub(r"(?<=[0-9])(?<!\\)\$", r"\\$", escaped)

    parts = re.split(r"(`[^`]*`)", markdown)
    return "".join(part if part.startswith("`") else escape(part) for part in parts)


def wrap_long_table(markdown: str) -> str:
    """Put the terminologies table in a fenced div so it may split across pages.

    Every other table is told to stay on one page; this one is taller than a
    page, so it needs to be allowed to break at a row boundary (CSS targets
    `.longtable table`).
    """
    lines = markdown.splitlines()
    start = next((index for index, line in enumerate(lines)
                  if line.startswith("| Term |")), None)
    if start is None:
        return markdown
    end = start
    while end + 1 < len(lines) and lines[end + 1].startswith("|"):
        end += 1
    return "\n".join(
        lines[:start] + ["::: longtable", ""]
        + lines[start:end + 1]
        + ["", ":::"]
        + lines[end + 1:]
    )


# --------------------------------------------------------------- front matter


def split_source(text: str) -> tuple[str, str]:
    """Front matter (cover) and body (everything from the first numbered section).

    The Markdown's own "## Contents" list is dropped: the PDF prints a generated
    contents page instead, and two contents lists would be one too many.
    """
    marker = "\n## Contents"
    index = text.index(marker)
    front = text[:index]
    body = text[index:].lstrip("\n")
    first_section = body.find("\n## 1.")
    if first_section == -1:
        fail("could not find the first numbered section (## 1.) in the body")
    body = body[first_section:].lstrip("\n")
    return front, body


def parse_front(front: str) -> dict:
    """Pull the cover facts out of the front matter with small, explicit rules."""
    lines = [line.strip() for line in front.splitlines()]

    title = next((line[2:].strip() for line in lines if line.startswith("# ")), "")
    subtitle = ""
    for line in lines:
        if line.startswith(("#", "!", "-", "|", "*Group")) or not line:
            continue
        if line.endswith(":") or re.search(r"https?://", line):
            continue  # the "Highlights:" label and the visit line
        subtitle = line.strip("*").strip()
        break
    url = next((match.group(1) for line in lines
                if (match := re.search(r"(https?://\S+)", line))), "")
    qr = next((match.group(1) for line in lines
               if (match := re.search(r"!\[[^\]]*QR[^\]]*\]\(([^)]+)\)", line, re.I))), "")
    logo = next((match.group(1) for line in lines
                 if (match := re.search(r"!\[[^\]]*Logo[^\]]*\]\(([^)]+)\)", line, re.I))), "")
    group = next((line.strip("*") for line in lines if line.startswith("*Group")), "")

    highlights = []
    for line in lines:
        match = re.match(r"^-\s+(.*)$", line)
        if not match:
            continue
        item = match.group(1)
        lead = re.match(r"^\*\*(.+?)\*\*\s*(.*)$", item)
        if lead:
            highlights.append((lead.group(1).strip(), lead.group(2).strip()))
        else:
            highlights.append(("", item))

    rows = [line for line in lines if line.startswith("|")]
    team = []
    for row in rows[2:]:  # skip head and separator
        cells = [cell.strip() for cell in row.strip("|").split("|")]
        if len(cells) >= 3 and cells[0]:
            team.append(cells[:3])

    return {"title": title, "subtitle": subtitle, "url": url, "qr": qr,
            "logo": logo, "group": group, "highlights": highlights, "team": team}


# ---------------------------------------------------------------------- cover


def cover_html(facts: dict, base: Path, eyebrow: str, footer: str,
               logo_override: Path | None = None) -> str:
    logo_source = logo_override or (base / facts["logo"] if facts["logo"] else None)
    logo = logo_source.resolve().as_uri() if logo_source else ""
    qr = (base / facts["qr"]).resolve().as_uri() if facts["qr"] else ""

    highlights = "".join(
        f"<li><p><b>{html.escape(lead)}</b>"
        f'{(" " + html.escape(body)) if body else ""}</p></li>'
        for lead, body in facts["highlights"]
    )

    journey = [
        ("1", "Market pulse", "Do you want to be a buyer or a tenant?"),
        ("2", "District explorer", "Where do you plan to live?"),
        ("3", "Shortlist", "Which estates should you visit?"),
    ]
    flow = '<span class="chev" aria-hidden="true">→</span>'.join(
        f'<div class="step"><span class="n">{number}</span>'
        f'<span class="t">{html.escape(name)}</span>'
        f'<span class="q">{html.escape(question)}</span></div>'
        for number, name, question in journey
    )

    team_rows = "".join(
        "<tr>"
        f'<th scope="row">{html.escape(name)}</th>'
        f'<td class="sid">{html.escape(student_id)}</td>'
        f"<td>{html.escape(role)}</td>"
        "</tr>"
        for name, student_id, role in facts["team"]
    )

    visit = ""
    if facts["url"]:
        shown = facts["url"].replace("https://", "").replace("http://", "")
        visit = (
            '<div class="visit">'
            f'<a class="url" href="{html.escape(facts["url"])}">{html.escape(shown)}</a>'
            '<span class="scan">Scan the QR code or open the address above</span>'
            "</div>"
        )

    css = f"""
    @page {{ size: A4; margin: 0; }}
    :root {{ --accent: {ACCENT}; --gold: {GOLD}; --cream: {CREAM};
             --ink: {INK}; --muted: {MUTED}; }}
    * {{ box-sizing: border-box; }}
    html, body {{ margin: 0; padding: 0; height: 296.8mm; overflow: hidden; }}
    html {{ -webkit-print-color-adjust: exact; print-color-adjust: exact; }}
    body {{ font-family: Georgia, "Times New Roman", serif; color: var(--ink);
            background: var(--cream); }}
    .cover {{ position: relative; height: 296.8mm; padding: 15mm 20mm 0;
              display: flex; flex-direction: column; }}
    .cover::after {{ content: ""; position: absolute; left: 0; right: 0; bottom: 0;
                     height: 11mm; background: var(--accent); }}
    .cover::before {{ content: ""; position: absolute; left: 0; right: 0;
                      bottom: 11mm; height: 1.2mm; background: var(--gold); }}

    .topline {{ display: flex; justify-content: space-between; align-items: baseline;
                font-family: "Segoe UI", Arial, sans-serif; font-size: 7.2pt;
                font-weight: 600; letter-spacing: .18em; text-transform: uppercase;
                color: var(--accent); padding-bottom: 2.4mm;
                border-bottom: .6pt solid #d9cec0; }}
    .topline .right {{ color: var(--muted); font-weight: 400; }}
    /* The logotype already carries the title; keep it off the flex stretch so it
       renders at its own 1276 x 302 aspect ratio. */
    .logo {{ display: block; align-self: flex-start; height: 40mm; width: auto; }}

    .rule {{ width: 26mm; height: 1.3pt; background: var(--gold); margin: 1mm 0 6mm; }}
    .subtitle {{ font-family: "Segoe UI", Arial, sans-serif; font-size: 11.5pt;
                 line-height: 1.4; font-weight: 600; color: var(--accent);
                 max-width: 152mm; margin: 0 0 9mm; }}

    .flow {{ display: flex; align-items: stretch; gap: 2.4mm; }}
    .step {{ flex: 1 1 0; min-width: 0; display: flex; flex-direction: column;
             gap: 1.3mm; padding: 4.2mm 3.4mm 4.4mm; background: #fffdf9;
             border: .6pt solid #e2d7c9; border-top: 2.2pt solid var(--accent); }}
    .step .n {{ font-family: "Segoe UI", Arial, sans-serif; font-size: 7.4pt;
                font-weight: 700; color: var(--gold); letter-spacing: .1em; }}
    .step .t {{ font-family: "Segoe UI", Arial, sans-serif; font-size: 10.2pt;
                font-weight: 700; color: var(--ink); }}
    .step .q {{ font-size: 7.6pt; line-height: 1.35; color: var(--muted); }}
    .chev {{ align-self: center; font-family: "Segoe UI", Arial, sans-serif;
             font-size: 10pt; color: var(--gold); }}

    .split {{ display: flex; gap: 9mm; align-items: flex-start; margin-top: 10mm; }}
    .highlights {{ flex: 1 1 auto; min-width: 0; }}
    .label {{ font-family: "Segoe UI", Arial, sans-serif; font-size: 7.2pt;
              font-weight: 700; letter-spacing: .18em; text-transform: uppercase;
              color: var(--gold); margin: 0 0 2.6mm; }}
    /* A blank line under the HIGHLIGHTS label, before the first bullet. */
    .highlights ul {{ list-style: none; margin: 4.5mm 0 0; padding: 0; }}
    .highlights li {{ position: relative; padding-left: 4.6mm; margin: 0 0 4.8mm; }}
    .highlights li::before {{ content: ""; position: absolute; left: 0; top: 2.2mm;
                              width: 2.4mm; height: .7mm; background: var(--gold); }}
    .highlights p {{ margin: 0; font-size: 9pt; line-height: 1.5; color: #2c3530; }}
    .highlights b {{ color: var(--ink); }}

    .qrbox {{ flex: 0 0 50mm; text-align: center; }}
    .qrbox img {{ width: 46mm; height: 46mm; display: block; margin: 10mm auto 3mm;
                  border: .6pt solid #ded3c6; background: #fff; padding: 1.4mm; }}
    .visit {{ text-align: left; }}
    .visit .url {{ display: block; font-family: "Segoe UI", Arial, sans-serif;
                   font-size: 8.4pt; font-weight: 700; color: var(--accent);
                   text-decoration: none; letter-spacing: .01em; }}
    .visit .scan {{ display: block; font-size: 7pt; line-height: 1.35; color: var(--muted);
                    margin-top: 1.2mm; }}

    .team {{ margin-top: auto; padding-bottom: 15mm; }}
    .team-head {{ display: flex; justify-content: space-between; align-items: baseline;
                  border-bottom: 1.1pt solid var(--accent); padding-bottom: 1.6mm; }}
    .team-head .label {{ margin: 0; color: var(--accent); }}
    .team-head .group {{ font-family: "Segoe UI", Arial, sans-serif; font-size: 8pt;
                         font-weight: 700; color: var(--gold); }}
    table {{ width: 100%; border-collapse: collapse; table-layout: fixed;
             font-family: "Segoe UI", Arial, sans-serif; font-size: 7.8pt;
             line-height: 1.34; margin-top: 1.6mm; }}
    th, td {{ text-align: left; vertical-align: top; padding: 1.8mm 2.6mm 1.8mm 0;
              border-bottom: .5pt solid #e4dacd; }}
    th {{ width: 22mm; font-weight: 700; color: var(--ink); }}
    td.sid {{ width: 21mm; color: var(--muted); font-variant-numeric: tabular-nums; }}
    tr:last-child th, tr:last-child td {{ border-bottom: 0; }}

    .foot {{ position: absolute; left: 20mm; right: 20mm; bottom: 3.6mm;
             display: flex; justify-content: space-between;
             font-family: "Segoe UI", Arial, sans-serif; font-size: 6.6pt;
             letter-spacing: .12em; text-transform: uppercase; color: #cfd8d3; }}
    """
    return (
        '<!doctype html><html lang="en"><head><meta charset="utf-8">'
        f"<title>{html.escape(facts['title'])}</title><style>{css}</style></head>"
        '<body><div class="cover">'
        f'<div class="topline"><span>{html.escape(eyebrow)}</span>'
        f'<span class="right">Hong Kong Private Housing Guide</span></div>'
        f'<img class="logo" src="{logo}" alt="Hong Kong Private Housing Guide">'
        '<div class="rule"></div>'
        f'<p class="subtitle">{html.escape(facts['subtitle'])}</p>'
        f'<div class="flow">{flow}</div>'
        '<div class="split"><div class="highlights">'
        '<p class="label">Highlights</p>'
        f"<ul>{highlights}</ul></div>"
        f'<div class="qrbox"><img src="{qr}" alt="QR code for the app">{visit}</div>'
        "</div>"
        f'<div class="team"><div class="team-head"><span class="label">Team</span>'
        f'<span class="group">{html.escape(facts["group"])}</span></div>'
        "<table><tbody>" + team_rows + "</tbody></table></div>"
        f'<div class="foot"><span>{html.escape(footer)}</span>'
        "<span>VisualGroup24 · COMP7507</span></div>"
        "</div></body></html>"
    )


# ----------------------------------------------------------------- bookmarks


def measure(doc: "pymupdf.Document", headings: list[tuple[int, str, str]],
            skip_pages: int = 0) -> dict[str, int]:
    """Printed page (1-based) of each heading, matched at heading size.

    The generated contents page repeats every heading at body size, so the
    search starts after it (skip_pages); only large type counts as a heading.
    """
    def squash(text: str) -> str:
        return re.sub(r"\s+", "", text).lower()

    def find(text: str, start: int) -> int | None:
        target = squash(text)
        for index in range(start, doc.page_count):
            for block in doc[index].get_text("dict")["blocks"]:
                spans = [span for line in block.get("lines", []) for span in line["spans"]]
                if not spans or max(span["size"] for span in spans) < 12:
                    continue
                if target in squash("".join(span["text"] for span in spans)):
                    return index
        return None

    pages, cursor = {}, skip_pages
    for _level, anchor, text in headings:
        page = find(text, cursor)
        if page is None:
            page = find(text, skip_pages)
        if page is not None:
            pages[anchor] = page + 1
            cursor = page
    return pages


def tag_tables(fragment: str) -> str:
    """Give pandoc's bare tables the classes the print stylesheet expects."""
    def rewrite(match: re.Match[str]) -> str:
        table = match.group(0)
        head = re.search(r"<thead>(.*?)</thead>", table, re.S)
        columns = len(re.findall(r"<th[ >]", head.group(1))) if head else 0
        rows = len(re.findall(r"<tr[ >]", re.search(r"<tbody>(.*?)</tbody>", table, re.S).group(1)
                              if re.search(r"<tbody>(.*?)</tbody>", table, re.S) else ""))
        classes = []
        if columns <= 2 or rows > 8:
            classes.append("continue")  # long reference tables may break across pages
        if columns >= 5:
            classes.append("matrix")
        if not classes:
            return table
        return table.replace("<table>", f'<table class="{" ".join(classes)}">', 1)

    fragment = re.sub(r"<table>.*?</table>", rewrite, fragment, flags=re.S)
    # The terminologies table is longer than a page; start its label on a fresh
    # page rather than stranding the label at the foot of the appendix.
    return fragment.replace("<p><strong>Terminologies</strong></p>",
                            '<p class="new-page"><strong>Terminologies</strong></p>')


def headings_of(fragment: str) -> list[tuple[int, str, str]]:
    found = []
    for match in re.finditer(r'<(h[1-3]) id="([^"]*)"[^>]*>(.*?)</\1>', fragment, re.S):
        text = html.unescape(re.sub(r"<[^>]+>", "", match.group(3))).strip()
        if text:
            found.append((int(match.group(1)[1]), match.group(2), re.sub(r"\s+", " ", text)))
    return found


# ---------------------------------------------------------------------- main


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--keep-temp", action="store_true")
    args = parser.parse_args()

    text = SOURCE.read_text(encoding="utf-8")
    front, body = split_source(text)
    facts = parse_front(front)
    if not facts["title"] or not facts["team"]:
        fail("could not parse the front matter (title or team table missing)")

    workdir = Path(tempfile.mkdtemp(prefix="v2pdf-"))
    try:
        # The body keeps the source directory's relative image paths. Dollar signs
        # are escaped for the shared pipeline, whose pandoc reads "$…$" as TeX
        # math: a stray pair would otherwise swallow the table rows between them.
        body_md = DOCS / "_v2-body.md"
        body_for_pdf = wrap_long_table(
            escape_dollars(body).replace(
                "**Terminologies**",
                '<div style="break-before: page"></div>\n\n**Terminologies**',
                1,
            )
        )
        body_md.write_text(body_for_pdf, encoding="utf-8")
        cover_page = workdir / "body.pdf"
        try:
            run([
                sys.executable, str(MD2PDF), str(body_md),
                "-o", str(cover_page),
                "--no-cover", "--toc",
                "--accent", ACCENT,
                "--css", str(DOCS / "dashboard-report-v2.css"),
                "--title", facts["title"],
                "--header", "Hong Kong Private Housing Guide",
                "--author", "COMP7507 Group 24",
            ] + (["--keep-temp"] if args.keep_temp else []), cwd=ROOT)
        finally:
            body_md.unlink(missing_ok=True)

        body_fragment = tag_tables(absolutise(pandoc(body, workdir), DOCS))
        heads = headings_of(body_fragment)

        eyebrow = "COMP7507 · Group 24"
        footer = "Hong Kong Private Housing Guide · 2026"
        logo_clear = workdir / "logo-clear.png"
        if facts["logo"]:
            clear_white((DOCS / facts["logo"]).resolve(), logo_clear)
        (workdir / "cover.html").write_text(
            cover_html(facts, DOCS, eyebrow, footer,
                       logo_override=logo_clear if facts["logo"] else None),
            encoding="utf-8")
        run(["node", str(PRINT), "--in", str(workdir / "cover.html"),
             "--out", str(workdir / "cover.pdf")], cwd=workdir)

        cover = PdfReader(workdir / "cover.pdf")
        if len(cover.pages) != 1:
            fail(f"the cover overflowed onto {len(cover.pages)} pages; shorten the highlights")
        width, height = (float(v) for v in (cover.pages[0].mediabox.width,
                                            cover.pages[0].mediabox.height))
        # Chromium rounds the CSS page box to whole pixels, so allow a point of slack;
        # cover and body must still agree with each other and with A4.
        if abs(width - A4[0]) > 1 or abs(height - A4[1]) > 1:
            fail(f"cover is {width:.1f} x {height:.1f} pt, expected A4 {A4}")

        body_reader = PdfReader(cover_page)
        with pymupdf.open(cover_page) as body_doc:
            # page 0 is the generated contents page
            pages = measure(body_doc, heads, skip_pages=1)

        writer = PdfWriter()
        writer.append(cover)
        # The body carries md2pdf's own bookmark tree; ours is rebuilt below with
        # the cover offset, so importing it as well would duplicate every entry.
        writer.append(body_reader, import_outline=False)

        stack: dict[int, object] = {}
        for level, anchor, heading in heads:
            page = pages.get(anchor)
            if page is None:
                sys.stderr.write(f"build-v2-pdf: no page for heading “{heading}”\n")
                continue
            depth = 1 if level <= 2 else level - 1
            parent = stack.get(depth - 1)
            item = writer.add_outline_item(heading, page, parent=parent)  # +1 for the cover
            stack[depth] = item
            for deeper in [d for d in stack if d > depth]:
                del stack[deeper]

        writer.add_metadata({
            "/Title": facts["title"],
            "/Author": "COMP7507 Group 24",
            "/Subject": facts["subtitle"],
            "/Creator": "md2pdf (pandoc + Chromium + pypdf)",
            "/Producer": "Chromium (Puppeteer) + pypdf",
            "/Keywords": "Hong Kong, housing, rent, buy, dashboard, COMP7507",
        })
        writer.page_mode = "/UseOutlines"
        with OUTPUT.open("wb") as handle:
            writer.write(handle)

        # The home page's "View report" button opens this copy: Vite serves only
        # app/public, so the PDF is published there under a reader-friendly name.
        APP_REPORT.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(OUTPUT, APP_REPORT)

        print(f"\n{OUTPUT}  {len(writer.pages)} pages  "
              f"{OUTPUT.stat().st_size / 1024:.0f} KB")
        print(f"cover 1 page + {len(body_reader.pages)} body pages; "
              f"{len(heads)} bookmarks; TOC measured in pass 2")
        print(f"copied to {APP_REPORT.relative_to(ROOT)}")
    finally:
        if args.keep_temp:
            print(f"build-v2-pdf: intermediates in {workdir}")
        else:
            shutil.rmtree(workdir, ignore_errors=True)


if __name__ == "__main__":
    main()
