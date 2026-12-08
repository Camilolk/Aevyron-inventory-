import sqlite3
from app.insights import analyze

def test_insights():
    db = sqlite3.connect(":memory:")
    db.row_factory = sqlite3.Row
    db.executescript("CREATE TABLE products(id INTEGER,sku TEXT,name TEXT,price TEXT,stock INTEGER,min_stock INTEGER,supplier_id INTEGER); INSERT INTO products VALUES(1,'A','Box','12.50',2,5,NULL);")
    assert analyze(db,"stock bajo")["items"][0]["suggested_units"] == 4
    assert "25.00" in analyze(db,"valor")["answer"]
    assert analyze(db,"unknown","en")["items"] == []
    db.close()
