"""Helpers for annotator workbooks.

``add_task_sheet`` writes the blind sheet annotators fill: ``item_id``, ``sentence``, one column per
field (with a dropdown where the labels are fixed) and ``notes``.

``add_guide_sheet`` copies an annotation guideline (one of the ``.md`` files in
``02-corpus-construction/01-annotation-guidelines/``) into a sheet of the workbook, so annotators
have the rules next to the items. The ``.md`` file stays the single source: workbooks are
regenerated from it, and its changes are logged in that folder's ``CHANGELOG.md``.
"""

import re
from pathlib import Path

import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation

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


def add_task_sheet(wb: Workbook, title: str, items: pd.DataFrame, columns: dict[str, list[str] | None]) -> None:
    """
    A blind task sheet: item_id, sentence, then one column per field, then notes.

    Args:
        wb: The workbook to add the sheet to.
        title: Sheet name.
        items: Rows with ``item_id`` and ``sentence``, in the order annotators see them.
        columns: Field name → allowed labels (a dropdown), or None for free text.
    """
    ws = wb.create_sheet(title)
    headers = ["item_id", "sentence", *columns, "notes"]
    ws.append(headers)
    for cell in ws[1]:
        cell.font = Font(bold=True)
        cell.fill = _HEADER_FILL
    for row in items[["item_id", "sentence"]].itertuples(index=False):
        ws.append([row.item_id, row.sentence] + [None] * (len(columns) + 1))
    last = len(items) + 1
    for j, (name, allowed) in enumerate(columns.items(), start=3):
        col = ws.cell(row=1, column=j).column_letter
        if allowed:
            dv = DataValidation(type="list", formula1='"' + ",".join(allowed) + '"', allow_blank=True)
            ws.add_data_validation(dv)
            dv.add(f"{col}2:{col}{last}")
        ws.column_dimensions[col].width = 14
    ws.column_dimensions["A"].width = 9
    ws.column_dimensions["B"].width = 90
    ws.column_dimensions[ws.cell(row=1, column=len(headers)).column_letter].width = 30
    for r in range(2, last + 1):
        ws.cell(row=r, column=2).alignment = _WRAP
    ws.freeze_panes = "C2"
