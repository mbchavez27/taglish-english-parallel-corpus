"""Guide sheets render a guideline's headings, bullets and tables."""

from openpyxl import Workbook

from tagenpc.workbook import add_guide_sheet


def test_guide_sheet_renders_markdown(tmp_path):
    md = tmp_path / "g.md"
    md.write_text("# Title\n\nSee [the log](CHANGELOG.md).\n\n* **Loanwords** count\n  as `EN`\n\n"
                  "| Label | Use |\n|---|---|\n| `taglish` | both |\n", encoding="utf-8")
    wb = Workbook()
    add_guide_sheet(wb, "Guide - Test", md)
    rows = [[c for c in r if c is not None] for r in wb["Guide - Test"].iter_rows(values_only=True)]
    rows = [r for r in rows if r]
    assert rows == [["Title"], ["See the log."], ["• Loanwords count as EN"], ["Label", "Use"], ["taglish", "both"]]
    assert wb["Guide - Test"]["A1"].font.bold
