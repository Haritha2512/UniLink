"""Compile all 8 suite Excel reports into one Master E2E Excel Workbook."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
from pathlib import Path

from openpyxl import Workbook, load_workbook
from openpyxl.chart import BarChart, Reference
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

TITLE_FILL = PatternFill(start_color="4F46E5", end_color="4F46E5", fill_type="solid")
HEADER_FILL = PatternFill(start_color="1E293B", end_color="1E293B", fill_type="solid")
PASS_FILL = PatternFill(start_color="DCFCE7", end_color="DCFCE7", fill_type="solid")
FAIL_FILL = PatternFill(start_color="FEE2E2", end_color="FEE2E2", fill_type="solid")
ZEBRA_FILL = PatternFill(start_color="F8FAFC", end_color="F8FAFC", fill_type="solid")

TITLE_FONT = Font(bold=True, color="FFFFFF", size=16)
HEADER_FONT = Font(bold=True, color="FFFFFF", size=11)
BOLD_FONT = Font(bold=True, color="0F172A", size=11)
PASS_FONT = Font(bold=True, color="166534", size=10)
FAIL_FONT = Font(bold=True, color="991B1B", size=10)

THIN_BORDER = Border(
    left=Side(style="thin", color="CBD5E1"),
    right=Side(style="thin", color="CBD5E1"),
    top=Side(style="thin", color="CBD5E1"),
    bottom=Side(style="thin", color="CBD5E1"),
)

SUITE_SPECS = [
    ("selenium_web_report.xlsx", "Selenium Web", "Selenium Web Tests"),
    ("appium_android_report.xlsx", "Appium Android", "Appium Android Tests"),
    ("unit_test_report.xlsx", "Unit API", "Unit API Tests"),
    ("validation_test_report.xlsx", "Validation", "Validation Tests"),
    ("deployment_test_report.xlsx", "Deployment Status", "Deployment Status Tests"),
    ("load_test_report.xlsx", "Load Performance", "Load Performance Tests"),
    ("vulnerability_test_report.xlsx", "Vulnerability", "Vulnerability Tests"),
    ("full_e2e_report.xlsx", "Full E2E", "Full E2E Tests"),
]


def _find_report(input_dir: Path, filename: str) -> Path | None:
    direct = input_dir / filename
    if direct.exists():
        return direct
    matches = list(input_dir.rglob(filename))
    return matches[0] if matches else None


def compile_master(input_dir: Path, output_path: Path) -> Path:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    master = Workbook()
    summary = master.active
    summary.title = "Executive Summary"

    summary.merge_cells("A1:H1")
    summary["A1"] = "UniLink — Master E2E & Quality Assurance Report"
    summary["A1"].font = TITLE_FONT
    summary["A1"].fill = TITLE_FILL
    summary["A1"].alignment = Alignment(horizontal="left", vertical="center", indent=1)
    summary.row_dimensions[1].height = 34

    generated_at = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    summary.append(["Generated At (UTC)", generated_at])
    summary["A2"].font = BOLD_FONT

    summary.append([])
    table_headers = [
        "Suite Name",
        "Report File",
        "Total Tests",
        "Passed",
        "Failed",
        "Skipped",
        "Pass Rate",
        "Duration (s)",
    ]
    summary.append(table_headers)
    hdr_row = summary.max_row
    for col in range(1, len(table_headers) + 1):
        c = summary.cell(row=hdr_row, column=col)
        c.font = HEADER_FONT
        c.fill = HEADER_FILL
        c.alignment = Alignment(horizontal="center" if col > 2 else "left", vertical="center")
    summary.row_dimensions[hdr_row].height = 24

    grand_total = 0
    grand_passed = 0
    grand_failed = 0
    grand_skipped = 0
    grand_duration = 0.0

    for filename, sheet_name, display_name in SUITE_SPECS:
        report_file = _find_report(input_dir, filename)
        if not report_file:
            raise FileNotFoundError(f"Missing suite report '{filename}' under {input_dir}")

        src_wb = load_workbook(report_file, data_only=True)
        src_sheet = src_wb["Test Results"] if "Test Results" in src_wb.sheetnames else src_wb.active

        rows = list(src_sheet.iter_rows(values_only=True))
        header = list(rows[0]) if rows else ["Test ID", "Test Case", "Module", "Status", "Duration (s)", "Details"]
        data_rows = [list(r) for r in rows[1:] if any(cell is not None for cell in r)]

        total = len(data_rows)
        passed = sum(1 for r in data_rows if len(r) > 3 and str(r[3]).strip().lower() == "passed")
        failed = sum(1 for r in data_rows if len(r) > 3 and str(r[3]).strip().lower() == "failed")
        skipped = sum(1 for r in data_rows if len(r) > 3 and str(r[3]).strip().lower() == "skipped")
        duration = round(sum(float(r[4] or 0.0) for r in data_rows if len(r) > 4), 4)
        rate = (passed / total * 100.0) if total else 0.0

        grand_total += total
        grand_passed += passed
        grand_failed += failed
        grand_skipped += skipped
        grand_duration += duration

        summary.append([
            display_name,
            filename,
            total,
            passed,
            failed,
            skipped,
            f"{rate:.2f}%",
            duration,
        ])
        r_idx = summary.max_row
        for col in range(1, 9):
            c = summary.cell(row=r_idx, column=col)
            c.border = THIN_BORDER
            if col > 2:
                c.alignment = Alignment(horizontal="center")
        summary.cell(row=r_idx, column=4).fill = PASS_FILL
        summary.cell(row=r_idx, column=4).font = PASS_FONT
        if failed > 0:
            summary.cell(row=r_idx, column=5).fill = FAIL_FILL
            summary.cell(row=r_idx, column=5).font = FAIL_FONT

        # Copy suite details into dedicated sheet
        dest = master.create_sheet(sheet_name[:31])
        dest.append(header)
        for col in range(1, len(header) + 1):
            c = dest.cell(row=1, column=col)
            c.font = HEADER_FONT
            c.fill = HEADER_FILL
            c.alignment = Alignment(horizontal="center", vertical="center")
        dest.row_dimensions[1].height = 24

        for idx, row_vals in enumerate(data_rows, start=1):
            dest.append(row_vals)
            d_row = dest.max_row
            status_val = str(row_vals[3]).strip().lower() if len(row_vals) > 3 else ""
            for col in range(1, len(header) + 1):
                c = dest.cell(row=d_row, column=col)
                c.border = THIN_BORDER
                if idx % 2 == 0 and col != 4:
                    c.fill = ZEBRA_FILL
            if len(row_vals) > 3:
                sc = dest.cell(row=d_row, column=4)
                sc.alignment = Alignment(horizontal="center", vertical="center")
                if status_val == "passed":
                    sc.fill = PASS_FILL
                    sc.font = PASS_FONT
                elif status_val == "failed":
                    sc.fill = FAIL_FILL
                    sc.font = FAIL_FONT

        for col_idx, width in enumerate([12, 64, 24, 14, 15, 65], start=1):
            dest.column_dimensions[get_column_letter(col_idx)].width = width
        dest.freeze_panes = "A2"
        dest.auto_filter.ref = dest.dimensions

    # Grand total row
    grand_rate = (grand_passed / grand_total * 100.0) if grand_total else 0.0
    summary.append([
        "TOTAL (ALL SUITES)",
        "8 Reports Compiled",
        grand_total,
        grand_passed,
        grand_failed,
        grand_skipped,
        f"{grand_rate:.2f}%",
        round(grand_duration, 4),
    ])
    tot_row = summary.max_row
    for col in range(1, 9):
        c = summary.cell(row=tot_row, column=col)
        c.font = BOLD_FONT
        c.border = THIN_BORDER
        if col > 2:
            c.alignment = Alignment(horizontal="center")
    summary.cell(row=tot_row, column=4).fill = PASS_FILL
    summary.cell(row=tot_row, column=4).font = PASS_FONT

    for col_idx, width in enumerate([28, 30, 14, 14, 12, 12, 14, 15], start=1):
        summary.column_dimensions[get_column_letter(col_idx)].width = width

    # Add BarChart
    chart = BarChart()
    chart.type = "col"
    chart.style = 10
    chart.title = "Test Cases Passed vs Failed by Suite"
    chart.y_axis.title = "Test Count"
    chart.x_axis.title = "Test Suite"
    data_ref = Reference(summary, min_col=4, max_col=5, min_row=hdr_row, max_row=tot_row - 1)
    cats_ref = Reference(summary, min_col=1, min_row=hdr_row + 1, max_row=tot_row - 1)
    chart.add_data(data_ref, titles_from_data=True)
    chart.set_categories(cats_ref)
    chart.width = 22
    chart.height = 11
    summary.add_chart(chart, f"A{tot_row + 2}")

    master.save(output_path)
    print(f"Compiled Master Excel Report: {output_path} ({grand_passed}/{grand_total} passed)")
    return output_path


def main() -> None:
    parser = argparse.ArgumentParser(description="Compile 8 suite Excel reports into Master Excel Report.")
    parser.add_argument("--input-dir", required=True, help="Directory containing downloaded suite reports")
    parser.add_argument("--output", required=True, help="Output Master .xlsx path")
    args = parser.parse_args()
    compile_master(Path(args.input_dir), Path(args.output))


if __name__ == "__main__":
    main()
