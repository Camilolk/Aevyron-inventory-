from io import BytesIO
from openpyxl import load_workbook
from app.reports import build_report

def test_reports():
    rows = [{"sku":"=1+1","name":"Box","category":"Tools","supplier":"Supplier","price":"12.50","stock":2,"min_stock":3}]
    content, media = build_report(rows,"xlsx")
    wb = load_workbook(BytesIO(content))
    assert wb["Inventory"]["A2"].data_type == "s"
    assert wb["Inventory"]["G2"].value == 25
    assert wb["Summary"]["B3"].value == 1
    content, media = build_report(rows,"pdf")
    assert media == "application/pdf"
    assert content.startswith(b"%PDF-")

def test_empty_reports():
    for extension in ("xlsx","pdf"):
        content, _ = build_report([],extension)
        assert len(content)>100
