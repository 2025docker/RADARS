import io
from datetime import datetime
from typing import List
import logging
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter, landscape
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle

logger = logging.getLogger(__name__)


def export_to_excel(data: List[dict], start_date: str = None, end_date: str = None) -> bytes:
    """Export detection history to Excel file."""
    wb = Workbook()
    ws = wb.active
    ws.title = "Detection History"
    
    headers = ["Date/Time", "Plate Number", "Owner Name", "Confidence"]
    header_fill = PatternFill(start_color="3B82F6", end_color="3B82F6", fill_type="solid")
    header_font = Font(bold=True, color="FFFFFF")
    
    for col, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col, value=header)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center", vertical="center")
    
    for row_idx, item in enumerate(data, 2):
        ws.cell(row=row_idx, column=1, value=item.get("timestamp", ""))
        ws.cell(row=row_idx, column=2, value=item.get("plate_number", ""))
        ws.cell(row=row_idx, column=3, value=item.get("owner_name", "Unknown"))
        ws.cell(row=row_idx, column=4, value=f"{item.get('confidence', 0):.2f}" if item.get("confidence") else "N/A")
    
    for col in range(1, len(headers) + 1):
        ws.column_dimensions[chr(64 + col)].width = 25
    
    buffer = io.BytesIO()
    wb.save(buffer)
    buffer.seek(0)
    
    return buffer.getvalue()


def export_to_pdf(data: List[dict], start_date: str = None, end_date: str = None) -> bytes:
    """Export detection history to PDF file."""
    buffer = io.BytesIO()
    
    doc = SimpleDocTemplate(buffer, pagesize=landscape(letter), topMargin=30, bottomMargin=30)
    
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "CustomTitle",
        parent=styles["Heading1"],
        fontSize=18,
        spaceAfter=20,
        alignment=1
    )
    
    elements = []
    
    title = "RADARS - Detection History Report"
    elements.append(Paragraph(title, title_style))
    
    date_range = "All Records"
    if start_date and end_date:
        date_range = f"From: {start_date} To: {end_date}"
    elif start_date:
        date_range = f"From: {start_date}"
    elif end_date:
        date_range = f"To: {end_date}"
    
    elements.append(Paragraph(f"Date Range: {date_range}", styles["Normal"]))
    elements.append(Paragraph(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", styles["Normal"]))
    elements.append(Spacer(1, 20))
    
    table_data = [["Date/Time", "Plate Number", "Owner Name", "Confidence"]]
    
    for item in data:
        table_data.append([
            item.get("timestamp", ""),
            item.get("plate_number", ""),
            item.get("owner_name", "Unknown"),
            f"{item.get('confidence', 0):.2f}" if item.get("confidence") else "N/A"
        ])
    
    table = Table(table_data, colWidths=[120, 120, 150, 80])
    
    table_style = TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#3B82F6")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.whitesmoke),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, 0), 12),
        ("BOTTOMPADDING", (0, 0), (-1, 0), 12),
        ("BACKGROUND", (0, 1), (-1, -1), colors.white),
        ("GRID", (0, 0), (-1, -1), 1, colors.grey),
        ("FONTSIZE", (0, 1), (-1, -1), 10),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F3F4F6")]),
    ])
    
    table.setStyle(table_style)
    elements.append(table)
    
    doc.build(elements)
    buffer.seek(0)
    
    return buffer.getvalue()