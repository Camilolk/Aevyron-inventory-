"""Populate an empty inventory with fictional demonstration data."""
from .main import database

def seed():
    with database() as db:
        if any(db.execute(f"SELECT 1 FROM {table} LIMIT 1").fetchone() for table in ("products","categories","suppliers")):
            raise ValueError("Demo seed requires an empty inventory and catalog")
        for name in ("Construction","Tools","Electrical","Paint"):
            db.execute("INSERT INTO categories(name) VALUES(?)",(name,))
        for name in ("Demo Materials","Demo Tools","Demo Electrical"):
            db.execute("INSERT INTO suppliers(name,contact) VALUES(?,?)",(name,"demo@example.invalid"))
        products = [
            ("CON-001","Cement 50 kg","32500",150,20,1,1),
            ("CON-002","Mortar 25 kg","22000",3,15,1,1),
            ("TLS-001","Electric drill","245000",12,5,2,2),
            ("TLS-002","Hammer","28000",1,8,2,2),
            ("ELE-001","Electrical cable","4500",80,20,3,3),
            ("ELE-002","LED bulb","12500",45,10,3,3),
            ("PNT-001","White paint","89000",0,10,4,1),
            ("PNT-002","Paint roller","18000",25,5,4,2),
        ]
        for sku,name,price,stock,minimum,category,supplier in products:
            cur = db.execute("INSERT INTO products(sku,name,price,stock,min_stock,category_id,supplier_id) VALUES(?,?,?,?,?,?,?)",(sku,name,price,stock,minimum,category,supplier))
            pid = cur.lastrowid
            db.execute("INSERT INTO movements(product_id,kind,quantity,stock_after) VALUES(?,?,?,?)",(pid,"in",stock+10,stock+10))
            db.execute("INSERT INTO movements(product_id,kind,quantity,stock_after) VALUES(?,?,?,?)",(pid,"out",10,stock))
    return len(products)

if __name__ == "__main__":
    print(f"Created {seed()} fictional demo products")
