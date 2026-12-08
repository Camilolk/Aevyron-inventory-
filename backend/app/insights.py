from decimal import Decimal
import unicodedata

def analyze(db, question, language="es"):
    q = "".join(c for c in unicodedata.normalize("NFD", question.lower()) if unicodedata.category(c)!="Mn")
    en = language == "en"
    def t(es, english): return english if en else es
    if any(w in q for w in ("movimiento","movement","rotacion","turnover")):
        rows = db.execute("SELECT p.sku,p.name,SUM(m.quantity) AS units FROM movements m JOIN products p ON p.id=m.product_id WHERE m.kind='out' GROUP BY p.id ORDER BY units DESC LIMIT 10").fetchall()
        return {"answer":t("Productos con más unidades retiradas históricamente.","Products with most historical outbound units."),"items":[dict(r) for r in rows]}
    if any(w in q for w in ("valor","value","worth","cuanto vale")):
        rows = db.execute("SELECT price,stock FROM products").fetchall()
        total = sum((Decimal(r["price"])*r["stock"] for r in rows),Decimal(0))
        return {"answer":t("Valor del inventario según precios registrados: ","Inventory value at recorded prices: ")+format(total,",.2f"),"items":[]}
    if any(w in q for w in ("proveedor","supplier")):
        rows = db.execute("SELECT p.sku,p.name,s.name AS supplier FROM products p LEFT JOIN suppliers s ON p.supplier_id=s.id ORDER BY p.name LIMIT 100").fetchall()
        return {"answer":t("Primeros 100 productos y sus proveedores registrados.","First 100 products and their recorded suppliers."),"items":[dict(r) for r in rows]}
    if any(w in q for w in ("stock","reabaste","replenish","recomend","agotad","low")):
        rows = db.execute("SELECT sku,name,stock,min_stock,MAX(0,min_stock+1-stock) AS suggested_units FROM products WHERE stock<=min_stock ORDER BY stock LIMIT 100").fetchall()
        return {"answer":t("Productos en alerta. Cantidad sugerida para superar el mínimo; no es un pronóstico de demanda.","Products below or at threshold. Suggested units exceed minimum; not a demand forecast."),"items":[dict(r) for r in rows]}
    return {"answer":t("Puedo consultar stock bajo, valor, movimientos y proveedores. Reformula tu pregunta.","I can analyze low stock, value, movements and suppliers. Please rephrase."),"items":[]}
