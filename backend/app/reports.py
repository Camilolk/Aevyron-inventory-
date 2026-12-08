from io import BytesIO
from decimal import Decimal
from xml.sax.saxutils import escape
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, LongTable, TableStyle
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape

def build_report(rows, extension):
    total = sum((Decimal(r["price"])*r["stock"] for r in rows), Decimal(0))
    low = sum(r["stock"] <= r["min_stock"] for r in rows)
    headers = ["SKU", "Product", "Category", "Supplier", "Unit price", "Stock", "Value", "Status"]
    data = [[r["sku"], r["name"], r["category"] or "", r["supplier"] or "", Decimal(r["price"]), r["stock"], Decimal(r["price"])*r["stock"], "LOW" if r["stock"]<=r["min_stock"] else "OK"] for r in rows]
    out = BytesIO()
    if extension == "xlsx":
        wb = Workbook()
        ws = wb.active
        ws.title = "Inventory"
        ws.append(headers)
        for row in data:
            ws.append(row)
            for cell in ws[ws.max_row]:
                if isinstance(cell.value, str):
                    cell.data_type = "s"
        for cell in ws[1]:
            cell.font = Font(color="FFFFFF", bold=True)
            cell.fill = PatternFill("solid", fgColor="183153")
        for col, width in zip("ABCDEFGH", [20,40,25,25,16,12,18,12]):
            ws.column_dimensions[col].width = width
        for row in ws.iter_rows(min_row=2):
            for i in (4,6):
                row[i].number_format = "#,##0.00"
        ws.freeze_panes = "A2"
        ws.auto_filter.ref = ws.dimensions
        summary = wb.create_sheet("Summary")
        for row in [["Products",len(rows)],["Total value",total],["Low stock products",low]]:
            summary.append(row)
        wb.save(out)
        return out.getvalue(), "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    styles = getSampleStyleSheet()
    cell_style = styles["BodyText"]
    cell_style.fontSize = 8
    cell_style.leading = 10
    table_data = [headers] + [[Paragraph(escape(str(v)),cell_style) for v in row] for row in data]
    table = LongTable(table_data, repeatRows=1, colWidths=[80,150,100,100,70,45,80,45])
    table.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),colors.HexColor("#183153")),("TEXTCOLOR",(0,0),(-1,0),colors.white),("FONTNAME",(0,0),(-1,0),"Helvetica-Bold"),("VALIGN",(0,0),(-1,-1),"TOP"),("ROWBACKGROUNDS",(0,1),(-1,-1),[colors.white,colors.HexColor("#edf2f7")])]))
    SimpleDocTemplate(out,pagesize=landscape(A4)).build([Paragraph("AEVYRON | Inventory report",styles["Title"]),Paragraph(f"Products: {len(rows)} | Total value: {total:,.2f} | Low stock: {low}",styles["Normal"]),Spacer(1,16),table])
    return out.getvalue(), "application/pdf"
