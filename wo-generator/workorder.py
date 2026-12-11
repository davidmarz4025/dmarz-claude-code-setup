"""Render one car's work order as a PDF: Cover, Mechanical, Additionals.

Production renders from an Excel template; this repo uses reportlab so it runs
self-contained. Layout mirrors the real document: a Code 128 barcode by the car
number on each sheet, a "Picked By" column on Mechanical and Additionals, and 20
blank handwriting rows on the Additionals page. New-since-last-issue lines are
highlighted (daily revision runs).
"""
from __future__ import annotations

from pathlib import Path

from reportlab.graphics.barcode import code128
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (PageBreak, Paragraph, SimpleDocTemplate, Spacer,
                                Table, TableStyle)

from datasource import BomLine

HIGHLIGHT = colors.HexColor("#FFF2A8")
NAVY = colors.HexColor("#1F3A5F")
_styles = getSampleStyleSheet()


def _barcode(value: str):
    return code128.Code128(value, barHeight=0.35 * inch, barWidth=0.012 * inch)


def _sheet_header(car: str, sheet: str) -> Table:
    t = Table(
        [[Paragraph(f"<b>MECHANICAL WORK ORDER &mdash; {sheet}</b>", _styles["Title"]), _barcode(car)],
         [Paragraph(f"Car: <b>{car}</b>", _styles["Normal"]), ""]],
        colWidths=[4.8 * inch, 2.4 * inch],
    )
    t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "MIDDLE")]))
    return t


def _mechanical_table(lines: list[BomLine], new_keys: set[str]) -> Table:
    rows = [["Line", "Part Number", "Description", "Qty", "Issued Qty", "Date", "Picked By"]]
    style = [("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
             ("BACKGROUND", (0, 0), (-1, 0), NAVY),
             ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
             ("FONTSIZE", (0, 0), (-1, -1), 8)]
    for i, ln in enumerate(lines, start=1):
        rows.append([ln.line_no, ln.part_number, ln.description, f"{ln.quantity:g}", "", "", ""])
        if ln.key in new_keys:  # highlight lines added since the last issued WO
            style.append(("BACKGROUND", (0, i), (-1, i), HIGHLIGHT))
    t = Table(rows, colWidths=[0.5 * inch, 1.3 * inch, 2.6 * inch, 0.5 * inch,
                               0.7 * inch, 0.8 * inch, 0.9 * inch])
    t.setStyle(TableStyle(style))
    return t


def _additionals_table(rows_n: int = 20) -> Table:
    data = [["Part Number", "Description", "Qty", "Issued Qty", "Date", "Picked By"]]
    data += [["", "", "", "", "", ""] for _ in range(rows_n)]
    t = Table(data, colWidths=[1.4 * inch, 2.6 * inch, 0.5 * inch, 0.7 * inch, 0.8 * inch, 0.9 * inch],
              rowHeights=[0.26 * inch] * len(data))
    t.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                           ("BACKGROUND", (0, 0), (-1, 0), NAVY),
                           ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                           ("FONTSIZE", (0, 0), (-1, -1), 8)]))
    return t


def render_car_wo(car: str, lines: list[BomLine], out_path: Path,
                  new_keys: set[str] | None = None) -> Path:
    new_keys = new_keys or set()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    doc = SimpleDocTemplate(str(out_path), pagesize=letter,
                            topMargin=0.5 * inch, bottomMargin=0.5 * inch)
    story = [
        _sheet_header(car, "Cover"), Spacer(1, 0.2 * inch),
        Paragraph("Repair work order &mdash; mechanical scope. Issued Qty / Date / "
                  "Picked By are completed on the floor.", _styles["Normal"]),
        PageBreak(),
        _sheet_header(car, "Mechanical"), Spacer(1, 0.15 * inch),
        _mechanical_table(lines, new_keys),
        PageBreak(),
        _sheet_header(car, "Additionals"), Spacer(1, 0.15 * inch),
        _additionals_table(),
    ]
    doc.build(story)
    return out_path
