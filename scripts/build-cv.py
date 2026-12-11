#!/usr/bin/env python3
"""Build the public CV from src/data/profile.json.

Usage: python3 scripts/build-cv.py
Requires reportlab. The PDF is committed as a static website asset; the normal
Astro build does not need a Python environment.
"""

from __future__ import annotations

import argparse
import json
import os
from datetime import datetime, timezone
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT, TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import (
    HRFlowable,
    KeepTogether,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)


ROOT = Path(__file__).resolve().parents[1]
INK = colors.HexColor("#172B3B")
BLUE = colors.HexColor("#0B5CAD")
MUTED = colors.HexColor("#566573")
LINE = colors.HexColor("#CFD9E1")
WIDTH, HEIGHT = A4
MARGIN = 44
CONTENT = WIDTH - 2 * MARGIN


def clean(value: str) -> str:
    return value.replace("\u2013", "-").replace("\u2014", "-").replace("\u2011", "-")


def txt(value: str) -> str:
    return escape(clean(value))


STYLES = {
    "name": ParagraphStyle(
        "CVName", fontName="Helvetica-Bold", fontSize=28, leading=31,
        textColor=INK, spaceAfter=5,
    ),
    "headline": ParagraphStyle(
        "CVHeadline", fontName="Helvetica-Bold", fontSize=12.7, leading=17,
        textColor=BLUE, spaceAfter=9,
    ),
    "contact": ParagraphStyle(
        "CVContact", fontName="Helvetica", fontSize=9.1, leading=13,
        textColor=MUTED, spaceAfter=3,
    ),
    "summary": ParagraphStyle(
        "CVSummary", fontName="Helvetica", fontSize=10.4, leading=15.2,
        textColor=INK, spaceAfter=10,
    ),
    "section": ParagraphStyle(
        "CVSection", fontName="Helvetica-Bold", fontSize=10.2, leading=14,
        textColor=BLUE, spaceBefore=11, spaceAfter=7, keepWithNext=True,
    ),
    "entity": ParagraphStyle(
        "CVEntity", fontName="Helvetica-Bold", fontSize=11.2, leading=14.2,
        textColor=INK, spaceAfter=0, keepWithNext=True,
    ),
    "role": ParagraphStyle(
        "CVRole", fontName="Helvetica-Bold", fontSize=9.4, leading=13.0,
        textColor=MUTED, spaceAfter=3, keepWithNext=True,
    ),
    "date": ParagraphStyle(
        "CVDate", fontName="Helvetica", fontSize=8.6, leading=14.2,
        textColor=MUTED, alignment=TA_RIGHT,
    ),
    "body": ParagraphStyle(
        "CVBody", fontName="Helvetica", fontSize=9.7, leading=13.3,
        textColor=INK, spaceAfter=2,
    ),
    "bullet": ParagraphStyle(
        "CVBullet", fontName="Helvetica", fontSize=9.5, leading=13.1,
        textColor=INK, leftIndent=9, firstLineIndent=-9, spaceAfter=1,
    ),
    "strength": ParagraphStyle(
        "CVStrength", fontName="Helvetica", fontSize=9.2, leading=13.0,
        textColor=MUTED, spaceAfter=3,
    ),
    "subhead": ParagraphStyle(
        "CVSubhead", fontName="Helvetica-Bold", fontSize=19, leading=23,
        textColor=INK, spaceAfter=13,
    ),
}


def link(label: str, url: str, color: str = "#172B3B") -> str:
    return f'<link href="{escape(url, {chr(34): "&quot;"})}" color="{color}">{txt(label)}</link>'


def para(value: str, style: str = "body") -> Paragraph:
    return Paragraph(txt(value), STYLES[style])


def section(title: str) -> list:
    return [para(title.upper(), "section")]


def heading_row(label: str, date: str, url: str = "") -> Table:
    name = link(label, url) if url else txt(label)
    row = Table(
        [[Paragraph(name, STYLES["entity"]), para(date, "date")]],
        colWidths=[CONTENT - 166, 166], hAlign="LEFT",
    )
    row.setStyle(TableStyle([
        ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (-1, -1), 0),
        ("TOPPADDING", (0, 0), (-1, -1), 0),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ]))
    return row


def entry(item: dict, space: float = 9) -> KeepTogether:
    parts = [
        heading_row(item["name"], item["period"], item.get("url", "")),
        para(item["role"], "role"),
        para(item["summary"]),
    ]
    parts.extend(para("- " + bullet, "bullet") for bullet in item.get("bullets", []))
    parts.append(Spacer(1, space))
    return KeepTogether(parts)


def footer(canvas: Canvas, doc: SimpleDocTemplate, data: dict) -> None:
    canvas.saveState()
    canvas.setStrokeColor(LINE)
    canvas.setLineWidth(0.55)
    canvas.line(MARGIN, 39, WIDTH - MARGIN, 39)
    canvas.setFillColor(MUTED)
    canvas.setFont("Helvetica", 8.0)
    canvas.drawString(MARGIN, 25, f'{data["name"]}  |  Updated {data["updated"]}')
    canvas.drawRightString(WIDTH - MARGIN, 25, f"{doc.page} / 2")
    canvas.restoreState()


def build(data_path: Path, output_path: Path) -> None:
    data = json.loads(data_path.read_text(encoding="utf-8"))
    # Keep reproducible PDF metadata aligned with the CV's stated revision.
    revision = datetime.strptime(data["updated"], "%d %B %Y").replace(tzinfo=timezone.utc)
    os.environ.setdefault("SOURCE_DATE_EPOCH", str(int(revision.timestamp())))
    output_path.parent.mkdir(parents=True, exist_ok=True)
    doc = SimpleDocTemplate(
        str(output_path), pagesize=A4,
        leftMargin=MARGIN, rightMargin=MARGIN, topMargin=36, bottomMargin=52,
        title=f'{data["name"]} - {data["headline"]}',
        author=data["name"],
        subject="Public CV - venture building, founder roles and engineering experience",
        creator="shylenko.com CV generator",
    )
    story = [para(data["name"], "name"), para(data["headline"], "headline")]
    contact = (
        f'{txt(data["location"])} &nbsp; | &nbsp; '
        f'{link(data["email"], "mailto:" + data["email"], "#0B5CAD")} &nbsp; | &nbsp; '
        f'{link("shylenko.com", data["website"], "#0B5CAD")}'
    )
    social = (
        f'{link("linkedin.com/in/shylenko", data["linkedin"], "#0B5CAD")} &nbsp; | &nbsp; '
        f'{link("github.com/w1ne", data["github"], "#0B5CAD")}'
    )
    story += [
        Paragraph(contact, STYLES["contact"]),
        Paragraph(social, STYLES["contact"]),
        Spacer(1, 10),
        HRFlowable(width="100%", thickness=1.2, color=BLUE),
        Spacer(1, 12),
        para(data["summary"], "summary"),
    ]
    story += section("Current ventures")
    story.extend(entry(item, space=8) for item in data["ventures"])
    story += section("Community")
    story.extend(entry(item, space=0) for item in data["community"])

    story.append(PageBreak())
    story += [para("Experience & background", "subhead")]
    story.extend(entry(item, space=7) for item in data["experience"])
    story += section("Education")
    for item in data["education"]:
        story.append(KeepTogether([
            heading_row(item["institution"], item["period"]),
            para(item["qualification"]), Spacer(1, 7),
        ]))
    story += section("Areas of work")
    story.append(para("; ".join(data["strengths"]), "strength"))
    story += section("Languages")
    story.append(para(" | ".join(data["languages"]), "strength"))

    def page_end(canvas: Canvas, doc: SimpleDocTemplate) -> None:
        footer(canvas, doc, data)

    def invariant_canvas(*args, **kwargs):
        kwargs["invariant"] = True
        return Canvas(*args, **kwargs)

    doc.build(story, onFirstPage=page_end, onLaterPages=page_end, canvasmaker=invariant_canvas)
    print(output_path)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=ROOT / "src/data/profile.json")
    parser.add_argument("--output", type=Path, default=ROOT / "files/Andrii_Shylenko_CV.pdf")
    args = parser.parse_args()
    build(args.data, args.output)
