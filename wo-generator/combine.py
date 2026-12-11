"""Combine per-car work-order PDFs into one packet for printing.

The floor prints the packet single-sided (a print setting); here we simply
concatenate each car's pages in order.
"""
from __future__ import annotations

from pathlib import Path


def combine_pdfs(pdf_paths: list[Path], out_path: Path) -> Path:
    from pypdf import PdfReader, PdfWriter  # lazy import
    writer = PdfWriter()
    for p in pdf_paths:
        for page in PdfReader(str(p)).pages:
            writer.add_page(page)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with open(out_path, "wb") as fh:
        writer.write(fh)
    return out_path
