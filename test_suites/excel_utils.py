"""Shared Excel report generator for UniLink test suites."""
from __future__ import annotations

import json
import os
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

HEADER_FILL = PatternFill(start_color="1E293B", end_color="1E293B", fill_type="solid")
SUBHEADER_FILL = PatternFill(start_color="334155", end_color="334155", fill_type="solid")
TITLE_FILL = PatternFill(start_color="4F46E5", end_color="4F46E5", fill_type="solid")
PASS_FILL = PatternFill(start_color="DCFCE7", end_color="DCFCE7", fill_type="solid")
FAIL_FILL = PatternFill(start_color="FEE2E2", end_color="FEE2E2", fill_type="solid")
SKIP_FILL = PatternFill(start_color="FEF9C3", end_color="FEF9C3", fill_type="solid")
ZEBRA_FILL = PatternFill(start_color="F8FAFC", end_color="F8FAFC", fill_type="solid")

HEADER_FONT = Font(bold=True, color="FFFFFF", size=11)
TITLE_FONT = Font(bold=True, color="FFFFFF", size=15)
BOLD_FONT = Font(bold=True, color="0F172A", size=11)
PASS_FONT = Font(bold=True, color="166534", size=10)
FAIL_FONT = Font(bold=True, color="991B1B", size=10)
SKIP_FONT = Font(bold=True, color="854D0E", size=10)

THIN_BORDER = Border(
    left=Side(style="thin", color="CBD5E1"),
    right=Side(style="thin", color="CBD5E1"),
    top=Side(style="thin", color="CBD5E1"),
    bottom=Side(style="thin", color="CBD5E1"),
)


def _style_status_cell(cell, status: str) -> None:
    norm = status.strip().lower()
    if norm == "passed":
        cell.fill = PASS_FILL
        cell.font = PASS_FONT
    elif norm == "failed":
        cell.fill = FAIL_FILL
        cell.font = FAIL_FONT
    else:
        cell.fill = SKIP_FILL
        cell.font = SKIP_FONT
    cell.alignment = Alignment(horizontal="center", vertical="center")


def write_suite_excel_report(
    report_path: str | Path,
    suite_name: str,
    results: list[dict[str, Any]],
) -> Path:
    """Write a formatted Excel test report with Summary and Test Results sheets."""
    out_path = Path(report_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    wb = Workbook()
    summary = wb.active
    summary.title = "Summary"

    total = len(results)
    passed = sum(1 for r in results if str(r.get("status", "")).lower() == "passed")
    failed = sum(1 for r in results if str(r.get("status", "")).lower() == "failed")
    skipped = sum(1 for r in results if str(r.get("status", "")).lower() == "skipped")
    pass_rate = (passed / total * 100.0) if total else 0.0
    total_duration = round(sum(float(r.get("duration", 0.0)) for r in results), 4)
    avg_ms = round((total_duration / total * 1000.0) if total else 0.0, 2)
    generated_at = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")

    # Title banner
    summary.merge_cells("A1:E1")
    summary["A1"] = f"UniLink — {suite_name} Report"
    summary["A1"].font = TITLE_FONT
    summary["A1"].fill = TITLE_FILL
    summary["A1"].alignment = Alignment(horizontal="left", vertical="center", indent=1)
    summary.row_dimensions[1].height = 32

    # Overview KPIs
    summary.append(["Metric", "Value", "", "", ""])
    for col in range(1, 3):
        c = summary.cell(row=2, column=col)
        c.font = HEADER_FONT
        c.fill = HEADER_FILL
        c.alignment = Alignment(horizontal="left", vertical="center")

    kpis = [
        ("Suite Name", suite_name),
        ("Generated At", generated_at),
        ("Total Test Cases", total),
        ("Passed", passed),
        ("Failed", failed),
        ("Skipped", skipped),
        ("Pass Rate", f"{pass_rate:.2f}%"),
        ("Total Duration (s)", total_duration),
        ("Avg Duration / Test (ms)", avg_ms),
    ]
    for label, val in kpis:
        summary.append([label, val])
        row_idx = summary.max_row
        summary.cell(row=row_idx, column=1).font = BOLD_FONT
        summary.cell(row=row_idx, column=1).border = THIN_BORDER
        summary.cell(row=row_idx, column=2).border = THIN_BORDER
        if label == "Passed":
            summary.cell(row=row_idx, column=2).fill = PASS_FILL
            summary.cell(row=row_idx, column=2).font = PASS_FONT
        elif label == "Failed" and failed > 0:
            summary.cell(row=row_idx, column=2).fill = FAIL_FILL
            summary.cell(row=row_idx, column=2).font = FAIL_FONT

    # Module breakdown
    summary.append([])
    summary.append(["Module / Category", "Total", "Passed", "Failed", "Pass Rate"])
    hdr_row = summary.max_row
    for col in range(1, 6):
        c = summary.cell(row=hdr_row, column=col)
        c.font = HEADER_FONT
        c.fill = SUBHEADER_FILL
        c.alignment = Alignment(horizontal="center" if col > 1 else "left", vertical="center")

    by_module: dict[str, dict[str, int]] = defaultdict(lambda: {"total": 0, "passed": 0, "failed": 0})
    for r in results:
        mod = str(r.get("module") or "General")
        by_module[mod]["total"] += 1
        st = str(r.get("status", "")).lower()
        if st == "passed":
            by_module[mod]["passed"] += 1
        elif st == "failed":
            by_module[mod]["failed"] += 1

    for mod, stats in by_module.items():
        rate = (stats["passed"] / stats["total"] * 100.0) if stats["total"] else 0.0
        summary.append([mod, stats["total"], stats["passed"], stats["failed"], f"{rate:.2f}%"])
        r_idx = summary.max_row
        for col in range(1, 6):
            c = summary.cell(row=r_idx, column=col)
            c.border = THIN_BORDER
            if col > 1:
                c.alignment = Alignment(horizontal="center")

    for col_letter, width in {"A": 34, "B": 28, "C": 14, "D": 14, "E": 16}.items():
        summary.column_dimensions[col_letter].width = width

    # Sheet 2: Test Results
    details = wb.create_sheet("Test Results")
    headers = ["Test ID", "Test Case", "Module", "Status", "Duration (s)", "Details"]
    details.append(headers)
    for col in range(1, len(headers) + 1):
        c = details.cell(row=1, column=col)
        c.font = HEADER_FONT
        c.fill = HEADER_FILL
        c.alignment = Alignment(horizontal="center", vertical="center")
    details.row_dimensions[1].height = 24

    for idx, r in enumerate(results, start=1):
        tc_id = r.get("test_id") or f"TC-{idx:03d}"
        name = str(r.get("name") or r.get("nodeid") or f"Test Case {idx}")
        mod = str(r.get("module") or "General")
        status = str(r.get("status") or "Passed")
        duration = round(float(r.get("duration", 0.0)), 4)
        info = str(r.get("details") or "Assertion passed")
        if len(info) > 1000:
            info = info[:997] + "..."

        details.append([tc_id, name, mod, status, duration, info])
        row_idx = details.max_row
        for col in range(1, 7):
            c = details.cell(row=row_idx, column=col)
            c.border = THIN_BORDER
            if idx % 2 == 0 and col != 4:
                c.fill = ZEBRA_FILL
        details.cell(row=row_idx, column=1).alignment = Alignment(horizontal="center", vertical="center")
        _style_status_cell(details.cell(row=row_idx, column=4), status)
        details.cell(row=row_idx, column=5).alignment = Alignment(horizontal="right", vertical="center")

    for col_idx, width in enumerate([12, 64, 24, 14, 15, 65], start=1):
        details.column_dimensions[get_column_letter(col_idx)].width = width

    details.freeze_panes = "A2"
    details.auto_filter.ref = details.dimensions

    wb.save(out_path)
    return out_path


def main_from_json() -> None:
    import argparse

    parser = argparse.ArgumentParser(description="Convert JSON test results to Excel report.")
    parser.add_argument("--input", required=True, help="Path to JSON results file")
    parser.add_argument("--output", required=True, help="Path to output .xlsx file")
    parser.add_argument("--suite-name", required=True, help="Display name for the test suite")
    args = parser.parse_args()

    data = json.loads(Path(args.input).read_text(encoding="utf-8"))
    results = data if isinstance(data, list) else data.get("results", [])
    out = write_suite_excel_report(args.output, args.suite_name, results)
    print(f"Generated Excel report: {out} ({len(results)} test cases)")


if __name__ == "__main__":
    main_from_json()
