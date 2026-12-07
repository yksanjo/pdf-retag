#!/usr/bin/env python3
"""Rebuild a text-based PDF as a tagged PDF (headings, paragraphs, language, title).

This does NOT edit the original file. It extracts text blocks, guesses
headings from font size and weight, writes HTML, and prints that HTML to PDF
with headless Chrome in tagged-PDF mode. The output is a new document.

Usage: python3 pdf_retag.py input.pdf output.pdf --title "Document title" [--lang en-US] [--pages N]
Needs: pymupdf (pip install pymupdf), Google Chrome or Chromium on PATH.
"""
import argparse, collections, html, os, shutil, subprocess, sys, tempfile
import pymupdf


def build_html(src, title, lang, max_pages):
    doc = pymupdf.open(src)
    pages = doc if max_pages is None else doc[:max_pages]
    sizes = collections.Counter()
    for pg in pages:
        for b in pg.get_text("dict")["blocks"]:
            for l in b.get("lines", []):
                for s in l["spans"]:
                    sizes[round(s["size"])] += len(s["text"])
    if not sizes:
        sys.exit("No text found. This file looks scanned; run OCR first (e.g. ocrmypdf).")
    body = sizes.most_common(1)[0][0]
    out = [f'<html lang="{html.escape(lang)}"><head><meta charset="utf-8">'
           f'<title>{html.escape(title)}</title><style>body{{font:12pt serif}}</style></head><body>']
    for i, pg in enumerate(pages):
        if not pg.get_text().strip():
            out.append(f"<p>[Page {i+1}: no text layer, needs OCR]</p>")
            continue
        blocks = [b for b in pg.get_text("dict")["blocks"] if b.get("lines")]
        blocks.sort(key=lambda b: (round(b["bbox"][1] / 4), b["bbox"][0]))
        for b in blocks:
            txt = " ".join("".join(s["text"] for s in l["spans"]).strip() for l in b["lines"]).strip()
            if not txt:
                continue
            spans = [s for l in b["lines"] for s in l["spans"]]
            size = max(s["size"] for s in spans)
            bold = all("bold" in s["font"].lower() or s["flags"] & 16 for s in spans)
            if size >= body + 3 and len(txt) < 120:
                out.append(f"<h1>{html.escape(txt)}</h1>")
            elif (size >= body + 1 or bold) and len(txt) < 100:
                out.append(f"<h2>{html.escape(txt)}</h2>")
            else:
                out.append(f"<p>{html.escape(txt)}</p>")
    out.append("</body></html>")
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("input"); ap.add_argument("output")
    ap.add_argument("--title", required=True)
    ap.add_argument("--lang", default="en-US")
    ap.add_argument("--pages", type=int, default=None)
    a = ap.parse_args()
    chrome = next((c for c in ("google-chrome", "chromium", "chromium-browser") if shutil.which(c)), None)
    if not chrome:
        sys.exit("Chrome or Chromium not found on PATH.")
    with tempfile.TemporaryDirectory() as d:
        h = os.path.join(d, "doc.html")
        open(h, "w", encoding="utf-8").write(build_html(a.input, a.title, a.lang, a.pages))
        subprocess.run([chrome, "--headless=new", "--no-sandbox", "--disable-gpu", "--export-tagged-pdf",
                        "--no-pdf-header-footer", f"--print-to-pdf={os.path.abspath(a.output)}", h],
                       check=True, capture_output=True)
    print("wrote", a.output, "- review it before use")


if __name__ == "__main__":
    main()
