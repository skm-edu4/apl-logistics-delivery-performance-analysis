"""
APL Logistics — Document builder
================================
Converts the Markdown deliverables (research paper + executive summary) into
formatted Word (.docx) documents, embedding the generated figures.

Run:  python src/build_docs.py
"""

from __future__ import annotations

import re
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / "reports"
FIGURES = ROOT / "outputs" / "figures"

SOURCES = ["research_paper.md", "executive_summary.md"]

HEADING_COLORS = {
    0: RGBColor(0x1A, 0x2B, 0x3C),
    1: RGBColor(0x1A, 0x2B, 0x3C),
    2: RGBColor(0x1F, 0x4E, 0x79),
    3: RGBColor(0x2C, 0x5F, 0x8A),
    4: RGBColor(0x3A, 0x3A, 0x3A),
}

INLINE_RE = re.compile(r"(\*\*.+?\*\*|`[^`]+?`|\*[^*]+?\*)")
IMAGE_RE = re.compile(r"^!\[(.*?)\]\((.*?)\)\s*$")
LINK_RE = re.compile(r"\[([^\]]+)\]\(([^)]*)\)")


# --------------------------------------------------------------------------
def shade_cell(cell, hex_color: str) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hex_color)
    tc_pr.append(shd)


def add_runs(par: "docx.text.paragraph.Paragraph", text: str, base_bold: bool = False) -> None:
    """Render **bold**, *italic* and `code` inline spans."""
    # Markdown links become "label (url)" so Word readers still get the address.
    text = LINK_RE.sub(
        lambda m: f"{m.group(1)} ({m.group(2)})" if m.group(2) else m.group(1),
        text,
    )
    for part in INLINE_RE.split(text):
        if not part:
            continue
        if part.startswith("**") and part.endswith("**") and len(part) > 4:
            run = par.add_run(part[2:-2])
            run.bold = True
        elif part.startswith("`") and part.endswith("`") and len(part) > 2:
            run = par.add_run(part[1:-1])
            run.font.name = "Consolas"
            run.font.color.rgb = RGBColor(0xA0, 0x30, 0x30)
            run.font.size = Pt(9.5)
        elif part.startswith("*") and part.endswith("*") and len(part) > 2:
            run = par.add_run(part[1:-1])
            run.italic = True
        else:
            run = par.add_run(part)
        if base_bold and not (part.startswith("**") and part.endswith("**")):
            run.bold = run.bold or base_bold


def is_table_line(line: str) -> bool:
    return line.strip().startswith("|") and line.strip().endswith("|")


def is_separator(line: str) -> bool:
    return bool(re.fullmatch(r"\|[\s:\-|]+\|", line.strip()))


def split_row(line: str) -> list[str]:
    return [c.strip() for c in line.strip().strip("|").split("|")]


def build(md_path: Path, docx_path: Path) -> None:
    lines = md_path.read_text(encoding="utf-8").split("\n")

    doc = Document()

    # page margins + base style
    for section in doc.sections:
        section.top_margin = Inches(0.85)
        section.bottom_margin = Inches(0.85)
        section.left_margin = Inches(0.9)
        section.right_margin = Inches(0.9)
    normal = doc.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(10.5)
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.line_spacing = 1.12

    i = 0
    n = len(lines)
    in_code = False
    code_buf: list[str] = []

    while i < n:
        line = lines[i]

        # ---- fenced code block -----------------------------------------
        if line.strip().startswith("```"):
            if in_code:
                p = doc.add_paragraph()
                p.paragraph_format.left_indent = Inches(0.25)
                p.paragraph_format.space_before = Pt(4)
                p.paragraph_format.space_after = Pt(8)
                run = p.add_run("\n".join(code_buf))
                run.font.name = "Consolas"
                run.font.size = Pt(9)
                code_buf = []
                in_code = False
            else:
                in_code = True
            i += 1
            continue
        if in_code:
            code_buf.append(line)
            i += 1
            continue

        stripped = line.strip()
        if not stripped:
            i += 1
            continue

        # ---- horizontal rule -------------------------------------------
        if re.fullmatch(r"-{3,}", stripped):
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(2)
            pPr = p._p.get_or_add_pPr()
            pbdr = OxmlElement("w:pBdr")
            bottom = OxmlElement("w:bottom")
            bottom.set(qn("w:val"), "single")
            bottom.set(qn("w:sz"), "6")
            bottom.set(qn("w:color"), "BFBFBF")
            pbdr.append(bottom)
            pPr.append(pbdr)
            i += 1
            continue

        # ---- image ------------------------------------------------------
        img = IMAGE_RE.match(stripped)
        if img:
            alt, src = img.group(1), img.group(2)
            path = (md_path.parent / src).resolve()
            if path.exists():
                pic = doc.add_paragraph()
                pic.alignment = WD_ALIGN_PARAGRAPH.CENTER
                pic.paragraph_format.space_before = Pt(8)
                pic.paragraph_format.space_after = Pt(6)
                pic.add_run().add_picture(str(path), width=Inches(6.1))
            i += 1
            continue

        # ---- table ------------------------------------------------------
        if is_table_line(stripped):
            block: list[str] = []
            while i < n and is_table_line(lines[i].strip()):
                block.append(lines[i].strip())
                i += 1
            rows = [split_row(r) for r in block if not is_separator(r)]
            if not rows:
                continue
            n_cols = max(len(r) for r in rows)
            table = doc.add_table(rows=len(rows), cols=n_cols)
            table.style = "Table Grid"
            table.alignment = WD_TABLE_ALIGNMENT.CENTER
            for r_idx, row in enumerate(rows):
                for c_idx in range(n_cols):
                    cell = table.cell(r_idx, c_idx)
                    cell.text = ""
                    par = cell.paragraphs[0]
                    par.paragraph_format.space_before = Pt(2)
                    par.paragraph_format.space_after = Pt(2)
                    value = row[c_idx] if c_idx < len(row) else ""
                    add_runs(par, value)
                    for run in par.runs:
                        run.font.size = Pt(9)
                        if r_idx == 0:
                            run.bold = True
                            run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
                    if r_idx == 0:
                        shade_cell(cell, "1F4E79")
                    elif r_idx % 2 == 0:
                        shade_cell(cell, "EEF3F8")
            doc.add_paragraph().paragraph_format.space_after = Pt(4)
            continue

        # ---- headings ---------------------------------------------------
        m = re.match(r"^(#{1,6})\s+(.*)$", stripped)
        if m:
            level = len(m.group(1))
            text = m.group(2)
            if level == 1:
                h = doc.add_heading("", level=0)
                run = h.add_run(text)
                run.font.size = Pt(20)
                run.font.color.rgb = HEADING_COLORS[0]
            else:
                h = doc.add_heading("", level=min(level, 4))
                run = h.add_run(text)
                run.font.color.rgb = HEADING_COLORS[level]
                run.font.size = Pt([0, 16, 13.5, 12, 11][level])
            h.paragraph_format.space_before = Pt(14 if level <= 2 else 10)
            h.paragraph_format.space_after = Pt(5)
            i += 1
            continue

        # ---- blockquote -------------------------------------------------
        if stripped.startswith(">"):
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Inches(0.3)
            p.paragraph_format.space_before = Pt(4)
            p.paragraph_format.space_after = Pt(8)
            pPr = p._p.get_or_add_pPr()
            pbdr = OxmlElement("w:pBdr")
            left = OxmlElement("w:left")
            left.set(qn("w:val"), "single")
            left.set(qn("w:sz"), "18")
            left.set(qn("w:color"), "1F4E79")
            left.set(qn("w:space"), "8")
            pbdr.append(left)
            pPr.append(pbdr)
            add_runs(p, stripped.lstrip("> ").strip())
            for run in p.runs:
                run.font.size = Pt(10.5)
                run.font.color.rgb = RGBColor(0x2C, 0x3E, 0x50)
            i += 1
            continue

        # ---- bullet list ------------------------------------------------
        if re.match(r"^[-*]\s+", stripped):
            text = re.sub(r"^[-*]\s+", "", stripped)
            p = doc.add_paragraph(style="List Bullet")
            add_runs(p, text)
            p.paragraph_format.space_after = Pt(3)
            i += 1
            continue

        # ---- numbered list ---------------------------------------------
        if re.match(r"^\d+\.\s+", stripped):
            text = re.sub(r"^\d+\.\s+", "", stripped)
            p = doc.add_paragraph(style="List Number")
            add_runs(p, text)
            p.paragraph_format.space_after = Pt(3)
            i += 1
            continue

        # ---- indented code (2-space) ------------------------------------
        if line.startswith("    ") and not stripped.startswith(("-", "*", "#")):
            p = doc.add_paragraph()
            run = p.add_run(stripped)
            run.font.name = "Consolas"
            run.font.size = Pt(9)
            i += 1
            continue

        # ---- plain paragraph (merge continuation lines) ------------------
        buf = [stripped]
        while i + 1 < n:
            nxt = lines[i + 1].strip()
            if (not nxt or nxt.startswith(("#", "|", ">", "- ", "* ", "![" ))
                    or re.match(r"^\d+\.\s", nxt) or nxt.startswith("```")
                    or re.fullmatch(r"-{3,}", nxt)):
                break
            buf.append(nxt)
            i += 1
        p = doc.add_paragraph()
        add_runs(p, " ".join(buf))
        i += 1

    doc.save(str(docx_path))
    print(f"Written: {docx_path}  ({docx_path.stat().st_size / 1024:.0f} KB)")


def main() -> None:
    for name in SOURCES:
        src = REPORTS / name
        if not src.exists():
            print(f"skip (missing): {src}")
            continue
        dst = src.with_suffix(".docx")
        build(src, dst)


if __name__ == "__main__":
    main()
