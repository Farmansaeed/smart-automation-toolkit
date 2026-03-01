"""
report_generator.py
===================
Generate professional, formatted Excel reports from any DataFrame.

Usage:
    from modules.report_generator import ReportGenerator

    rg = ReportGenerator(title="Monthly Sales Report")
    rg.add_data_sheet(df, sheet_name="Sales Data")
    rg.add_summary_sheet(summary_dict)
    rg.save("outputs/monthly_report.xlsx")
"""

import pandas as pd
import os
from datetime import datetime
from openpyxl import Workbook
from openpyxl.styles import (Font, PatternFill, Alignment, Border, Side,
                              GradientFill)
from openpyxl.utils import get_column_letter
from openpyxl.utils.dataframe import dataframe_to_rows
from openpyxl.chart import BarChart, Reference


# ── Color palette ─────────────────────────────────────────────
COLORS = {
    "header_bg":   "1F4E79",  # Dark blue header
    "header_text": "FFFFFF",  # White text
    "alt_row":     "D6E4F0",  # Light blue alternate rows
    "accent":      "2E75B6",  # Medium blue accents
    "success":     "70AD47",  # Green
    "warning":     "FFC000",  # Amber
    "title_text":  "1F4E79",  # Dark blue title
    "border":      "BFBFBF",  # Gray border
}


def _thin_border():
    side = Side(style="thin", color=COLORS["border"])
    return Border(left=side, right=side, top=side, bottom=side)


class ReportGenerator:
    def __init__(self, title="Business Report", author="Smart Automation Toolkit"):
        """
        Initialize the report generator.
        
        Args:
            title (str): Report title shown in the summary sheet
            author (str): Author name for the report
        """
        self.title = title
        self.author = author
        self.wb = Workbook()
        self.wb.remove(self.wb.active)  # Remove default blank sheet
        self._sheet_count = 0

    def add_data_sheet(self, df, sheet_name="Data", freeze_header=True):
        """
        Add a formatted data sheet with colored headers and alternating rows.
        
        Args:
            df (pd.DataFrame): Data to display
            sheet_name (str): Tab name in Excel
            freeze_header (bool): Freeze the top row
            
        Returns:
            self (for chaining)
        """
        ws = self.wb.create_sheet(title=sheet_name)
        self._sheet_count += 1

        # Write headers
        headers = list(df.columns)
        for col_idx, header in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col_idx, value=str(header).replace("_", " ").title())
            cell.font = Font(bold=True, color=COLORS["header_text"], size=11)
            cell.fill = PatternFill(start_color=COLORS["header_bg"], end_color=COLORS["header_bg"], fill_type="solid")
            cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
            cell.border = _thin_border()
        
        ws.row_dimensions[1].height = 30

        # Write data rows
        for row_idx, (_, row) in enumerate(df.iterrows(), 2):
            is_alt = row_idx % 2 == 0
            fill_color = COLORS["alt_row"] if is_alt else "FFFFFF"
            
            for col_idx, value in enumerate(row, 1):
                cell = ws.cell(row=row_idx, column=col_idx, value=value)
                cell.fill = PatternFill(start_color=fill_color, end_color=fill_color, fill_type="solid")
                cell.border = _thin_border()
                cell.alignment = Alignment(vertical="center")
                
                # Auto-format numbers
                if isinstance(value, float):
                    cell.number_format = "#,##0.00"
                elif isinstance(value, int):
                    cell.number_format = "#,##0"

        # Auto-adjust column widths
        for col_idx, col in enumerate(ws.columns, 1):
            max_width = max(
                (len(str(cell.value or "")) for cell in col), default=10
            )
            ws.column_dimensions[get_column_letter(col_idx)].width = min(max_width + 4, 45)

        # Freeze header row
        if freeze_header:
            ws.freeze_panes = "A2"

        print(f"  ✓ Sheet '{sheet_name}' added: {len(df)} rows × {len(df.columns)} columns")
        return self

    def add_summary_sheet(self, summary_dict, sheet_name="Summary"):
        """
        Add a formatted summary sheet with key metrics.
        
        Args:
            summary_dict (dict): {metric_name: value} pairs
            sheet_name (str): Tab name
            
        Returns:
            self (for chaining)
        """
        ws = self.wb.create_sheet(title=sheet_name, index=0)  # First tab

        # Title
        ws.merge_cells("A1:C1")
        title_cell = ws["A1"]
        title_cell.value = self.title
        title_cell.font = Font(bold=True, size=18, color=COLORS["title_text"])
        title_cell.alignment = Alignment(horizontal="left", vertical="center")
        ws.row_dimensions[1].height = 40

        # Subtitle
        ws.merge_cells("A2:C2")
        sub = ws["A2"]
        sub.value = f"Generated by: {self.author}  |  {datetime.now().strftime('%B %d, %Y at %H:%M')}"
        sub.font = Font(italic=True, size=10, color="666666")
        ws.row_dimensions[2].height = 20

        ws.append([])  # blank row

        # Column headers
        for col, label in enumerate(["Metric", "Value"], 1):
            cell = ws.cell(row=4, column=col, value=label)
            cell.font = Font(bold=True, color=COLORS["header_text"], size=11)
            cell.fill = PatternFill(start_color=COLORS["header_bg"], end_color=COLORS["header_bg"], fill_type="solid")
            cell.alignment = Alignment(horizontal="center")
            cell.border = _thin_border()
        ws.row_dimensions[4].height = 25

        # Metrics rows
        for row_offset, (key, value) in enumerate(summary_dict.items()):
            row = 5 + row_offset
            is_alt = row_offset % 2 == 0
            fill_color = COLORS["alt_row"] if is_alt else "FFFFFF"
            
            for col, val in enumerate([key, value], 1):
                cell = ws.cell(row=row, column=col, value=val)
                cell.fill = PatternFill(start_color=fill_color, end_color=fill_color, fill_type="solid")
                cell.border = _thin_border()
                cell.font = Font(bold=(col == 1))
                if col == 2 and isinstance(val, (int, float)):
                    cell.number_format = "#,##0.00"

        ws.column_dimensions["A"].width = 38
        ws.column_dimensions["B"].width = 22

        print(f"  ✓ Summary sheet added: {len(summary_dict)} metrics")
        return self

    def save(self, filepath):
        """
        Save the report to an Excel file.
        
        Args:
            filepath (str): Output file path (should end in .xlsx)
            
        Returns:
            str: Absolute path to saved file
        """
        os.makedirs(os.path.dirname(filepath) if os.path.dirname(filepath) else ".", exist_ok=True)
        self.wb.save(filepath)
        abs_path = os.path.abspath(filepath)
        print(f"  ✓ Report saved: {abs_path}")
        return abs_path


# ─── Quick demo ───────────────────────────────────────────────────────────────
if __name__ == "__main__":
    import requests
    
    print("Demo: Generating Excel report from API data...")
    
    data = requests.get("https://jsonplaceholder.typicode.com/posts").json()
    df = pd.json_normalize(data)[["userId", "id", "title"]].head(20)
    
    summary = {
        "Total Posts": len(df),
        "Unique Users": df["userId"].nunique(),
        "Generated At": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "Data Source": "JSONPlaceholder API",
    }
    
    rg = ReportGenerator(title="Posts Analysis Report")
    rg.add_summary_sheet(summary)
    rg.add_data_sheet(df, sheet_name="Posts Data")
    rg.save("outputs/demo_report.xlsx")
    
    print("\nDone! Open outputs/demo_report.xlsx to see your report.")
