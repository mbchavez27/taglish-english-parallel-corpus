"""Helpers for annotator workbooks.

``add_guide_sheet`` copies an annotation guideline (one of the ``.md`` files in
``02-corpus-construction/01-annotation-guidelines/``) into a sheet of the workbook, so annotators
have the rules next to the items. The ``.md`` file stays the single source: workbooks are
regenerated from it, and its changes are logged in that folder's ``CHANGELOG.md``.
"""

import re
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill

_LINK_RE = re.compile(r"\[([^\]]+)\]\([^)]+\)")
_HEADER_FILL = PatternFill("solid", fgColor="DDDDDD")
_WRAP = Alignment(wrap_text=True, vertical="top")


def _plain(text: str) -> str:
    """Markdown inline markup → plain text (links keep their text; backticks and ** are dropped)."""
    text = _LINK_RE.sub(r"\1", text)
    return text.replace("**", "").replace("`", "").strip()


def _table_cells(line: str) -> list[str]:
    return [_plain(c) for c in line.strip().strip("|").split("|")]


def add_guide_sheet(wb: Workbook, title: str, guideline: Path, index: int | None = None) -> None:
    """
    Render a guideline markdown file into a read-only-style sheet.

    Headings become bold rows, paragraphs and bullets wrap in column A, and markdown tables become
    real cell tables with a grey header row.

    Args:
        wb: The workbook to add the sheet to.
        title: Sheet name (at most 31 characters).
        guideline: Path to the guideline ``.md`` file.
        index: Position of the sheet in the workbook; appended when None.
    """
    ws = wb.create_sheet(title[:31], index)
    widths = {1: 60}
    in_table = False
    pending: list[str] = []  # the current paragraph or bullet, joined across wrapped lines

    def flush() -> None:
        if pending:
            ws.append([" ".join(pending)])
            ws.cell(row=ws.max_row, column=1).alignment = _WRAP
            pending.clear()

    for raw in guideline.read_text(encoding="utf-8").splitlines():
        line = raw.rstrip()
        if line.startswith("|"):
            flush()
            if re.fullmatch(r"\|?\s*:?-{3,}.*", line.replace(" ", "")):
                continue  # the |---|---| separator
            cells = _table_cells(line)
            ws.append(cells)
            row = ws.max_row
            for j, value in enumerate(cells, start=1):
                cell = ws.cell(row=row, column=j)
                cell.alignment = _WRAP
                if not in_table:
                    cell.font = Font(bold=True)
                    cell.fill = _HEADER_FILL
                widths[j] = max(widths.get(j, 12), min(60, len(value) + 2))
            in_table = True
            continue
        in_table = False
        if not line.strip():
            flush()
            ws.append([])
            continue
        heading = re.match(r"^(#{1,4})\s+(.*)", line)
        if heading:
            flush()
            ws.append([_plain(heading.group(2))])
            ws.cell(row=ws.max_row, column=1).font = Font(bold=True, size={1: 16, 2: 13}.get(len(heading.group(1)), 11))
            continue
        bullet = re.match(r"^(\s*)(?:[*-]|\d+\.)\s+(.*)", line)
        if bullet:
            flush()
            pending.append("    " * (len(bullet.group(1)) // 2) + "• " + _plain(bullet.group(2)))
        else:
            pending.append(_plain(line))  # continues the paragraph or bullet above
    flush()
    for j, w in widths.items():
        ws.column_dimensions[ws.cell(row=1, column=j).column_letter].width = w
