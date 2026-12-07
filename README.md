# pdf-retag

A small Python script that turns a text-based PDF into a tagged PDF with a title, a language, headings and paragraphs.

## What it does
1. Reads the text blocks and font sizes from the PDF (PyMuPDF).
2. Guesses headings (larger or bold, short lines) and paragraphs.
3. Writes HTML and prints it to PDF with headless Chrome in tagged-PDF mode.

## It rebuilds a copy
The output is a new document, not an edited version of the original. Page layout, fonts, page numbers, signatures and images are not preserved. If the original is an official record, keep the original as the record and treat the output as an accessible companion.

## Known limits
- Headings are guesses from font size and weight. A multi-line title can come out as several headings.
- Lines in lists and agendas can merge into one paragraph.
- No table support. Tables come out as plain text.
- No images or alt text.
- Scanned pages (no text layer) are skipped with a placeholder. Run OCR first.
- Reading order is a simple top-to-bottom, left-to-right sort. Multi-column pages can be wrong.
- It needs human review of every output, and a test with a screen reader. Passing an automated checker does not mean the file is accessible.

## Use
```
pip install pymupdf
python3 pdf_retag.py input.pdf output.pdf --title "Document title" --lang en-US
```
Chrome or Chromium must be installed.
