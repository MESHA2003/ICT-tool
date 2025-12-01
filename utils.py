from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Image, Paragraph, Spacer
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.enums import TA_CENTER
from datetime import datetime
import os
import pandas as pd


def export_tools_to_pdf(tools_data, file_path):
    """Export tools data to a compact, well-fitted PDF with a small top logo and numbering column."""
    doc = SimpleDocTemplate(
        file_path,
        pagesize=A4,
        rightMargin=25,
        leftMargin=25,
        topMargin=30,
        bottomMargin=25,
    )
    elements = []
    styles = getSampleStyleSheet()

    # --- Small centered logo ---
    logo_path = "assets/logo.png" if os.path.exists("assets/logo.png") else "logo.png"
    if os.path.exists(logo_path):
        logo = Image(logo_path)
        logo_size = 40  # equal width & height for compact look
        logo.drawHeight = logo_size
        logo.drawWidth = logo_size
        logo.hAlign = "CENTER"
        elements.append(logo)
        elements.append(Spacer(1, 6))

    # --- Title ---
    title_style = ParagraphStyle(
        name="Title",
        fontSize=13,
        alignment=TA_CENTER,
        spaceAfter=4,
        leading=14,
    )
    elements.append(Paragraph("<b>ICT Tools Inventory Report</b>", title_style))

    # --- Timestamp ---
    date_style = ParagraphStyle(
        name="Date",
        fontSize=8,
        alignment=TA_CENTER,
        spaceAfter=10,
    )
    date_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    elements.append(Paragraph(f"Report generated: {date_str}", date_style))

    # --- Table headers and data (exclude ID, add numbering) ---
    headers = [
        "No", "Name", "Model", "Type", "Item code", "Assigned To", "Department",
        "Assigned Dt", "Status", "Antivirus Inst", "Condition"
    ]
    data = [headers]

    for i, row in enumerate(tools_data, start=1):
        filtered_row = [
            str(i)  # numbering column
        ] + [
            str(col) if len(str(col)) <= 25 else str(col)[:22] + "..."
            for col in row[1:]
        ]
        data.append(filtered_row)

    # --- Fit columns to A4 width ---
    total_width = 595 - 50  # usable width after margins
    # Very small width for "No" column
    no_col_width = 25
    remaining_width = total_width - no_col_width
    col_width = remaining_width / (len(headers) - 1)
    col_widths = [no_col_width] + [col_width] * (len(headers) - 1)

    # --- Table ---
    table = Table(data, colWidths=col_widths, repeatRows=1)
    style = TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#2e86de")),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTSIZE', (0, 0), (-1, 0), 8),
        ('FONTSIZE', (0, 1), (-1, -1), 7),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 5),
        ('TOPPADDING', (0, 1), (-1, -1), 3),
        ('GRID', (0, 0), (-1, -1), 0.3, colors.grey),
        ('BACKGROUND', (0, 1), (-1, -1), colors.whitesmoke),
    ])

    # Alternate row shading
    for i in range(1, len(data)):
        if i % 2 == 0:
            style.add('BACKGROUND', (0, i), (-1, i), colors.HexColor("#edf3fc"))

    table.setStyle(style)
    elements.append(table)
    doc.build(elements)


def export_tools_to_excel(tools_data, file_path):
    """Export tools data to an Excel file with numbering column and without the ID column."""
    columns = [
        "No", "Name", "Model", "Type", "Item", "Assigned To", "Department",
        "Assigned Date", "Status", "Antivirus Installation", "Condition"
    ]
    cleaned_data = [
        [i] + row[1:] for i, row in enumerate(tools_data, start=1)
    ]
    df = pd.DataFrame(cleaned_data, columns=columns)
    df.to_excel(file_path, index=False)
